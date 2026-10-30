#!/usr/bin/env python3
"""Build a standard Debian/Ubuntu .deb package for AppImage Installer."""

import io
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

VERSION = "1.0.0"
PACKAGE_NAME = "appimage-installer"
ARCH = "all"

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
DIST_DIR = ROOT_DIR / "dist"
DIST_DIR.mkdir(parents=True, exist_ok=True)
DEB_FILE = DIST_DIR / f"{PACKAGE_NAME}_{VERSION}_{ARCH}.deb"

print("==================================================")
print(" Construyendo paquete DEB para Ubuntu / Debian")
print("==================================================")

with tempfile.TemporaryDirectory(prefix="build_deb_") as tmp_dir:
    tmp_path = Path(tmp_dir)
    data_dir = tmp_path / "data"
    control_dir = tmp_path / "control"
    data_dir.mkdir()
    control_dir.mkdir()

    # 1. Structure data_dir
    usr_bin = data_dir / "usr" / "bin"
    usr_share_app = data_dir / "usr" / "share" / "appimage-installer" / "appimage_installer"
    usr_apps = data_dir / "usr" / "share" / "applications"
    usr_icons = data_dir / "usr" / "share" / "icons" / "hicolor" / "scalable" / "apps"

    usr_bin.mkdir(parents=True)
    usr_share_app.mkdir(parents=True)
    usr_apps.mkdir(parents=True)
    usr_icons.mkdir(parents=True)

    # Copy files
    for item in (ROOT_DIR / "appimage_installer").iterdir():
        if item.name != "__pycache__":
            if item.is_dir():
                shutil.copytree(item, usr_share_app / item.name)
            else:
                shutil.copy2(item, usr_share_app / item.name)

    # Executables
    shutil.copy2(ROOT_DIR / "bin" / "appimage-installer", usr_bin / "appimage-installer")
    os.chmod(usr_bin / "appimage-installer", 0o755)
    os.symlink("appimage-installer", usr_bin / "appimage-install")

    # Assets
    shutil.copy2(ROOT_DIR / "assets" / "appimage-installer.desktop", usr_apps / "appimage-installer.desktop")
    shutil.copy2(ROOT_DIR / "assets" / "appimage-installer.svg", usr_icons / "appimage-installer.svg")

    # 2. Control files
    control_content = f"""Package: {PACKAGE_NAME}
Version: {VERSION}
Section: utils
Priority: optional
Architecture: {ARCH}
Maintainer: Fernando Solis Morgan <feer@fxxmorgan.qzz.io>
Depends: python3, python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1, libfuse2 | libfuse3-3
Description: Modern AppImage installer and manager with GTK4/Libadwaita GUI and CLI
 AppImage Installer integrates AppImage applications into GNOME, terminal (~/.local/bin),
 and desktop with automatic trust attributes and dependency checks.
"""
    (control_dir / "control").write_text(control_content, encoding="utf-8")

    # postinst script
    postinst_content = """#!/bin/sh
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
fi
exit 0
"""
    postinst_file = control_dir / "postinst"
    postinst_file.write_text(postinst_content, encoding="utf-8")
    os.chmod(postinst_file, 0o755)

    # postrm script
    postrm_content = """#!/bin/sh
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
fi
exit 0
"""
    postrm_file = control_dir / "postrm"
    postrm_file.write_text(postrm_content, encoding="utf-8")
    os.chmod(postrm_file, 0o755)

    # 3. Create tar.gz archives
    control_tar = tmp_path / "control.tar.gz"
    with tarfile.open(control_tar, "w:gz") as tar:
        for f in control_dir.iterdir():
            tar.add(f, arcname=f"./{f.name}")

    data_tar = tmp_path / "data.tar.gz"
    with tarfile.open(data_tar, "w:gz") as tar:
        for root, dirs, files in os.walk(data_dir):
            for name in dirs:
                full_path = Path(root) / name
                rel_path = full_path.relative_to(data_dir)
                tar.add(full_path, arcname=f"./{rel_path}", recursive=False)
            for name in files:
                full_path = Path(root) / name
                rel_path = full_path.relative_to(data_dir)
                tar.add(full_path, arcname=f"./{rel_path}")

    # debian-binary
    deb_binary = tmp_path / "debian-binary"
    deb_binary.write_text("2.0\n", encoding="utf-8")

    # 4. Pack into .deb using ar
    if DEB_FILE.exists():
        DEB_FILE.unlink()

    cmd = ["ar", "rc", str(DEB_FILE), "debian-binary", "control.tar.gz", "data.tar.gz"]
    subprocess.run(cmd, cwd=tmp_path, check=True)

    print(" [✓] DEB generado exitosamente en:")
    file_size = DEB_FILE.stat().st_size
    print(f" {DEB_FILE} ({file_size / 1024:.1f} KB)")
