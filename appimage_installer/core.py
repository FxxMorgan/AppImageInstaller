"""Core business logic for inspecting, installing and managing AppImages."""

import configparser
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


HOME = Path.home()
APPIMAGES_DIR = HOME / ".local" / "share" / "appimages"
BIN_DIR = HOME / ".local" / "bin"
APPLICATIONS_DIR = HOME / ".local" / "share" / "applications"
ICONS_HICOLOR_DIR = HOME / ".local" / "share" / "icons" / "hicolor"
DESKTOP_DIR = HOME / "Escritorio" if (HOME / "Escritorio").exists() else HOME / "Desktop"
REGISTRY_FILE = APPIMAGES_DIR / "installed.json"


@dataclass
class AppImageMetadata:
    name: str
    slug: str
    comment: str
    exec_args: str
    icon_name: str
    categories: str
    wm_class: str
    terminal: bool
    version: str
    size_bytes: int
    source_path: str
    extracted_icon_path: Optional[str] = None
    extracted_desktop_raw: Optional[str] = None


@dataclass
class InstalledApp:
    slug: str
    name: str
    version: str
    appimage_path: str
    terminal_bin_path: str
    desktop_entry_path: str
    desktop_shortcut_path: Optional[str]
    icon_path: str
    size_bytes: int
    installed_at: str
    installed_icons: List[str] = field(default_factory=list)


def slugify(text: str) -> str:
    """Generate a clean slug for commands and filenames."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text.strip("-") or "appimage-app"


def check_fuse_installed() -> Tuple[bool, str]:
    """Check whether FUSE 2 (libfuse.so.2) is installed."""
    # Check via ldconfig
    try:
        res = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True, timeout=3)
        if "libfuse.so.2" in res.stdout:
            return True, "FUSE 2 está instalado y activo en el sistema."
    except Exception:
        pass

    # Check common library file paths
    common_paths = [
        "/usr/lib64/libfuse.so.2",
        "/usr/lib/libfuse.so.2",
        "/lib64/libfuse.so.2",
        "/lib/x86_64-linux-gnu/libfuse.so.2",
    ]
    for p in common_paths:
        if os.path.exists(p):
            return True, f"FUSE 2 encontrado en {p}."

    # Check RPM package on Fedora
    try:
        res = subprocess.run(["rpm", "-q", "fuse-libs"], capture_output=True, text=True, timeout=3)
        if res.returncode == 0:
            return True, "Paquete fuse-libs instalado."
    except Exception:
        pass

    return False, "FUSE 2 (fuse-libs) no está instalado. Los AppImages requieren libfuse.so.2 para ejecutarse."


def install_fuse_dependency() -> Tuple[bool, str]:
    """Install fuse-libs using pkexec/dnf with graphical authorization."""
    try:
        cmd = ["pkexec", "dnf", "install", "-y", "fuse-libs"]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode == 0:
            return True, "FUSE 2 (fuse-libs) instalado exitosamente."
        return False, f"Error instalando fuse-libs: {proc.stderr or proc.stdout}"
    except Exception as e:
        return False, f"Excepción al ejecutar pkexec dnf: {e}"


def ensure_executable(path: Path) -> None:
    """Ensure a file has executable permissions (+x)."""
    current_mode = os.stat(path).st_mode
    os.chmod(path, current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _find_best_icon(root_dir: Path, target_icon_name: str) -> Optional[Path]:
    """Find the best matching icon in an extracted AppImage directory."""
    all_icons: List[Path] = []
    for ext in ("*.png", "*.svg"):
        all_icons.extend(root_dir.rglob(ext))

    if not all_icons:
        dir_icon = root_dir / ".DirIcon"
        if dir_icon.exists() and not dir_icon.is_symlink():
            return dir_icon
        return None

    # Priority 1: Exact match with icon_name
    target_clean = Path(target_icon_name).stem.lower()
    matches = [i for i in all_icons if i.stem.lower() == target_clean]
    if not matches:
        matches = all_icons

    # Prefer SVGs or highest resolution PNG
    svgs = [i for i in matches if i.suffix.lower() == ".svg"]
    if svgs:
        return svgs[0]

    def get_resolution_score(path: Path) -> int:
        name_str = str(path).lower()
        for size in [512, 256, 128, 64, 48, 32, 16]:
            if f"{size}x{size}" in name_str or f"_{size}" in name_str:
                return size
        try:
            return path.stat().st_size
        except Exception:
            return 0

    matches.sort(key=get_resolution_score, reverse=True)
    return matches[0] if matches else None


def extract_metadata(appimage_path: Path) -> AppImageMetadata:
    """Inspect an AppImage and extract its metadata and best icon."""
    appimage_path = appimage_path.resolve()
    if not appimage_path.exists():
        raise FileNotFoundError(f"El archivo AppImage no existe: {appimage_path}")

    ensure_executable(appimage_path)
    file_size = appimage_path.stat().st_size

    with tempfile.TemporaryDirectory(prefix="appimage_inspect_") as tmp_dir:
        tmp_path = Path(tmp_dir)

        # Extract only metadata files to be super fast
        patterns = ["*.desktop", "usr/share/icons/*", "*.png", "*.svg", ".DirIcon"]
        for pat in patterns:
            try:
                subprocess.run(
                    [str(appimage_path), "--appimage-extract", pat],
                    cwd=tmp_path,
                    capture_output=True,
                    timeout=15,
                )
            except Exception:
                pass

        squash_root = tmp_path / "squashfs-root"
        desktop_file: Optional[Path] = None
        if squash_root.exists():
            desktop_files = list(squash_root.rglob("*.desktop"))
            if desktop_files:
                # Pick the desktop file closest to root
                desktop_files.sort(key=lambda p: len(p.parts))
                desktop_file = desktop_files[0]

        # Defaults
        raw_stem = appimage_path.stem
        # Clean common suffixes like -x86_64, .AppImage, etc.
        clean_stem = re.sub(r"[-_](x86_64|x86|i386|amd64|arm64|aarch64|setup)$", "", raw_stem, flags=re.IGNORECASE)
        app_name = clean_stem.replace("-", " ").replace("_", " ").title()
        app_slug = slugify(clean_stem)
        comment = f"Aplicación {app_name}"
        exec_args = "%U"
        icon_name = app_slug
        categories = "Utility;"
        wm_class = app_name
        terminal = False
        version = "1.0.0"
        extracted_desktop_content = ""

        if desktop_file and desktop_file.exists():
            try:
                content = desktop_file.read_text(encoding="utf-8", errors="ignore")
                extracted_desktop_content = content
                config = configparser.RawConfigParser()
                config.read_string(content)
                if "Desktop Entry" in config:
                    sec = config["Desktop Entry"]
                    app_name = sec.get("Name", app_name)
                    comment = sec.get("Comment", comment)
                    icon_name = sec.get("Icon", icon_name)
                    categories = sec.get("Categories", categories)
                    wm_class = sec.get("StartupWMClass", wm_class)
                    terminal = sec.get("Terminal", "false").lower() == "true"
                    raw_exec = sec.get("Exec", "")
                    if "%" in raw_exec:
                        parts = raw_exec.split()
                        flags = [p for p in parts if p.startswith("%")]
                        if flags:
                            exec_args = " ".join(flags)
                    if "X-AppImage-Version" in sec:
                        version = sec["X-AppImage-Version"]
            except Exception as e:
                print(f"Error parsing desktop file: {e}")

        # Find best icon and copy to a stable temp file to return
        best_icon = _find_best_icon(squash_root, icon_name) if squash_root.exists() else None
        extracted_icon_file = None
        if best_icon and best_icon.exists():
            suffix = best_icon.suffix
            icon_temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix, prefix="app_icon_")
            shutil.copy2(best_icon, icon_temp.name)
            extracted_icon_file = icon_temp.name

        return AppImageMetadata(
            name=app_name,
            slug=app_slug,
            comment=comment,
            exec_args=exec_args,
            icon_name=icon_name,
            categories=categories,
            wm_class=wm_class,
            terminal=terminal,
            version=version,
            size_bytes=file_size,
            source_path=str(appimage_path),
            extracted_icon_path=extracted_icon_file,
            extracted_desktop_raw=extracted_desktop_content,
        )


def _load_registry() -> Dict[str, dict]:
    """Load the installed apps registry."""
    if not REGISTRY_FILE.exists():
        return {}
    try:
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_registry(registry: Dict[str, dict]) -> None:
    """Save the registry to disk."""
    REGISTRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)


def list_installed() -> List[InstalledApp]:
    """List all installed AppImages."""
    registry = _load_registry()
    apps: List[InstalledApp] = []
    for slug, data in registry.items():
        # Validate that the installed AppImage still exists
        app_path = Path(data.get("appimage_path", ""))
        if app_path.exists():
            apps.append(InstalledApp(**data))
    return sorted(apps, key=lambda a: a.name.lower())


def set_desktop_file_trusted(desktop_file_path: Path) -> None:
    """Set the metadata::trusted attribute so GNOME and DING display the icon cleanly."""
    ensure_executable(desktop_file_path)
    try:
        subprocess.run(
            ["gio", "set", "-t", "string", str(desktop_file_path), "metadata::trusted", "true"],
            check=False,
            timeout=5,
        )
    except Exception as e:
        print(f"Advertencia: no se pudo establecer metadata::trusted: {e}")


def install_appimage(
    source_appimage: Path,
    slug: Optional[str] = None,
    name: Optional[str] = None,
    create_desktop_shortcut: bool = True,
    create_terminal_command: bool = True,
    create_menu_launcher: bool = True,
    custom_flags: str = "",
) -> InstalledApp:
    """Install an AppImage into the system with full desktop and terminal integration."""
    source_appimage = source_appimage.resolve()
    meta = extract_metadata(source_appimage)

    final_name = name.strip() if name and name.strip() else meta.name
    final_slug = slugify(slug) if slug and slug.strip() else meta.slug

    # 1. Prepare target directories
    app_install_dir = APPIMAGES_DIR / final_slug
    app_install_dir.mkdir(parents=True, exist_ok=True)
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_HICOLOR_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Copy the AppImage
    target_appimage_file = app_install_dir / f"{final_slug}.AppImage"
    shutil.copy2(source_appimage, target_appimage_file)
    ensure_executable(target_appimage_file)

    # 3. Handle icon installation
    installed_icons: List[str] = []
    final_icon_ref = final_slug
    icon_src = meta.extracted_icon_path

    if icon_src and os.path.exists(icon_src):
        icon_ext = Path(icon_src).suffix.lower()
        local_icon_path = app_install_dir / f"icon{icon_ext}"
        shutil.copy2(icon_src, local_icon_path)

        if icon_ext == ".svg":
            hicolor_svg_dir = ICONS_HICOLOR_DIR / "scalable" / "apps"
            hicolor_svg_dir.mkdir(parents=True, exist_ok=True)
            target_hicolor_icon = hicolor_svg_dir / f"{final_slug}.svg"
            shutil.copy2(icon_src, target_hicolor_icon)
            installed_icons.append(str(target_hicolor_icon))
        else:
            # Install in 512x512 and standard folders
            for s in ["512x512", "256x256", "128x128", "64x64", "48x48"]:
                size_dir = ICONS_HICOLOR_DIR / s / "apps"
                size_dir.mkdir(parents=True, exist_ok=True)
                target_hicolor_icon = size_dir / f"{final_slug}.png"
                shutil.copy2(icon_src, target_hicolor_icon)
                installed_icons.append(str(target_hicolor_icon))

        # Ensure index.theme exists in hicolor and update cache
        index_theme = ICONS_HICOLOR_DIR / "index.theme"
        if not index_theme.exists() and os.path.exists("/usr/share/icons/hicolor/index.theme"):
            shutil.copy2("/usr/share/icons/hicolor/index.theme", index_theme)

        try:
            subprocess.run(["gtk-update-icon-cache", "-f", str(ICONS_HICOLOR_DIR)], capture_output=True, timeout=5)
        except Exception:
            pass

        # Cleanup temp file
        try:
            os.unlink(icon_src)
        except Exception:
            pass
    else:
        # Fallback to generic or existing icon name
        final_icon_ref = meta.icon_name or "application-x-executable"

    # 4. Create Terminal Command
    terminal_bin_path = BIN_DIR / final_slug
    if create_terminal_command:
        # Create a shell launcher script instead of raw symlink to allow passing args smoothly
        launcher_content = f"""#!/usr/bin/env bash
# Terminal launcher for {final_name}
exec "{target_appimage_file}" {custom_flags} "$@"
"""
        terminal_bin_path.write_text(launcher_content, encoding="utf-8")
        ensure_executable(terminal_bin_path)

    # 5. Create Desktop Entry in Applications Menu
    menu_desktop_path = APPLICATIONS_DIR / f"{final_slug}.desktop"
    exec_line = f'"{target_appimage_file}"'
    if custom_flags:
        exec_line += f" {custom_flags}"
    if meta.exec_args:
        exec_line += f" {meta.exec_args}"

    desktop_content = f"""[Desktop Entry]
Name={final_name}
Comment={meta.comment}
Exec={exec_line}
Icon={final_icon_ref}
Terminal={'true' if meta.terminal else 'false'}
Type=Application
Categories={meta.categories}
StartupWMClass={meta.wm_class}
X-AppImage-Version={meta.version}
"""
    if create_menu_launcher:
        menu_desktop_path.write_text(desktop_content, encoding="utf-8")
        ensure_executable(menu_desktop_path)
        try:
            subprocess.run(["update-desktop-database", str(APPLICATIONS_DIR)], capture_output=True, timeout=5)
        except Exception:
            pass

    # 6. Create Desktop Shortcut on ~/Escritorio
    desktop_shortcut_path = None
    if create_desktop_shortcut and DESKTOP_DIR.exists():
        shortcut_file = DESKTOP_DIR / f"{final_slug}.desktop"
        shortcut_file.write_text(desktop_content, encoding="utf-8")
        set_desktop_file_trusted(shortcut_file)
        desktop_shortcut_path = str(shortcut_file)

    # 7. Update Registry
    installed_app = InstalledApp(
        slug=final_slug,
        name=final_name,
        version=meta.version,
        appimage_path=str(target_appimage_file),
        terminal_bin_path=str(terminal_bin_path) if create_terminal_command else "",
        desktop_entry_path=str(menu_desktop_path) if create_menu_launcher else "",
        desktop_shortcut_path=desktop_shortcut_path,
        icon_path=final_icon_ref,
        size_bytes=meta.size_bytes,
        installed_at=datetime.now().isoformat(),
        installed_icons=installed_icons,
    )

    registry = _load_registry()
    registry[final_slug] = asdict(installed_app)
    _save_registry(registry)

    return installed_app


def uninstall_appimage(slug: str) -> Tuple[bool, str]:
    """Completely remove an installed AppImage and all its links and icons."""
    registry = _load_registry()
    if slug not in registry:
        # Check if folder exists anyway
        app_dir = APPIMAGES_DIR / slug
        if not app_dir.exists():
            return False, f"No se encontró ninguna aplicación instalada con el identificador '{slug}'."

    data = registry.get(slug, {})

    # 1. Remove AppImage directory
    app_dir = APPIMAGES_DIR / slug
    if app_dir.exists():
        shutil.rmtree(app_dir, ignore_errors=True)

    # 2. Remove Terminal command
    term_bin = Path(data.get("terminal_bin_path", BIN_DIR / slug))
    if term_bin.exists():
        try:
            term_bin.unlink()
        except Exception:
            pass

    # 3. Remove Desktop Launcher in applications menu
    menu_entry = Path(data.get("desktop_entry_path", APPLICATIONS_DIR / f"{slug}.desktop"))
    if menu_entry.exists():
        try:
            menu_entry.unlink()
        except Exception:
            pass

    # 4. Remove Desktop Shortcut
    desktop_shortcut = data.get("desktop_shortcut_path")
    if desktop_shortcut and Path(desktop_shortcut).exists():
        try:
            Path(desktop_shortcut).unlink()
        except Exception:
            pass
    elif (DESKTOP_DIR / f"{slug}.desktop").exists():
        try:
            (DESKTOP_DIR / f"{slug}.desktop").unlink()
        except Exception:
            pass

    # 5. Remove installed icons
    for icon_path in data.get("installed_icons", []):
        p = Path(icon_path)
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass

    # 6. Update caches
    try:
        subprocess.run(["gtk-update-icon-cache", "-f", str(ICONS_HICOLOR_DIR)], capture_output=True, timeout=5)
        subprocess.run(["update-desktop-database", str(APPLICATIONS_DIR)], capture_output=True, timeout=5)
    except Exception:
        pass

    # 7. Remove from registry
    if slug in registry:
        del registry[slug]
        _save_registry(registry)

    return True, f"Aplicación '{slug}' desinstalada correctamente del sistema."
