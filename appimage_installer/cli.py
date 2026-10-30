"""Command Line Interface (CLI) for AppImage Installer."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from appimage_installer import __version__, core


def format_size(bytes_val: int) -> str:
    """Format bytes into human-readable string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} TB"


def cmd_check_deps(args: argparse.Namespace) -> int:
    """Check system dependencies."""
    print("==================================================")
    print("   Comprobación de Dependencias del Sistema")
    print("==================================================")
    fuse_ok, fuse_msg = core.check_fuse_installed()
    if fuse_ok:
        print(f" [✓] FUSE 2: {fuse_msg}")
    else:
        print(f" [✗] FUSE 2: {fuse_msg}")
        if getattr(args, "fix", False):
            print("\nIntentando instalar fuse-libs con pkexec...")
            ok, msg = core.install_fuse_dependency()
            if ok:
                print(f" [✓] {msg}")
            else:
                print(f" [✗] {msg}")
                return 1
        else:
            print("\nPara instalarlo automáticamente, ejecuta:")
            print("  appimage-installer check-deps --fix")
            return 1
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """List installed AppImages."""
    apps = core.list_installed()
    if not apps:
        print("No hay aplicaciones AppImage registradas en el sistema.")
        return 0

    print(f"\nAplicaciones AppImage instaladas ({len(apps)}):\n")
    print(f"{'SLUG / COMANDO':<20} {'NOMBRE':<25} {'VERSIÓN':<10} {'TAMAÑO':<10} {'ACCESO ESCRITORIO':<18}")
    print("-" * 88)
    for app in apps:
        desktop_status = "Sí" if app.desktop_shortcut_path and Path(app.desktop_shortcut_path).exists() else "No"
        print(
            f"{app.slug:<20} {app.name[:24]:<25} {app.version[:9]:<10} {format_size(app.size_bytes):<10} {desktop_status:<18}"
        )
    print(f"\nUbicación de almacenamiento: {core.APPIMAGES_DIR}")
    print(f"Comandos en terminal:      {core.BIN_DIR}\n")
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    """Install an AppImage from the CLI."""
    source_file = Path(args.appimage).expanduser()
    if not source_file.exists():
        print(f"Error: El archivo no existe: {source_file}", file=sys.stderr)
        return 1

    # Check FUSE
    fuse_ok, fuse_msg = core.check_fuse_installed()
    if not fuse_ok:
        print(f"Advertencia: {fuse_msg}", file=sys.stderr)
        print("Instalando dependencia necesaria (fuse-libs)...")
        ok, msg = core.install_fuse_dependency()
        if not ok:
            print(f"Error de dependencia: {msg}", file=sys.stderr)
            return 1

    print(f"Analizando AppImage: {source_file.name}...")
    try:
        installed = core.install_appimage(
            source_appimage=source_file,
            slug=args.slug,
            name=args.name,
            create_desktop_shortcut=not args.no_desktop,
            create_terminal_command=not args.no_terminal,
            custom_flags=args.flags or "",
        )
    except Exception as e:
        print(f"Error durante la instalación: {e}", file=sys.stderr)
        return 1

    print("\n✓ ¡Instalación completada con éxito!")
    print(f" - Nombre:              {installed.name}")
    print(f" - Comando en terminal: {installed.slug}  (ejecutable desde cualquier terminal)")
    print(f" - Archivo binario:     {installed.appimage_path}")
    print(f" - Menú de apps:        {installed.desktop_entry_path}")
    if installed.desktop_shortcut_path:
        print(f" - Escritorio:          {installed.desktop_shortcut_path} (Marcado como de confianza)")
    print()
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:
    """Uninstall an AppImage from the CLI."""
    slug = args.slug.strip()
    if not slug:
        print("Error: Debes especificar el identificador (slug) de la aplicación.", file=sys.stderr)
        return 1

    ok, msg = core.uninstall_appimage(slug)
    if ok:
        print(f"✓ {msg}")
        return 0
    else:
        print(f"✗ {msg}", file=sys.stderr)
        return 1


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint."""
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(
        prog="appimage-installer",
        description="Instalador y gestor integral de AppImages para Fedora / Linux GNOME.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="subcommand", help="Comandos disponibles")

    # install command
    p_install = subparsers.add_parser("install", help="Instala un archivo .AppImage en el sistema")
    p_install.add_argument("appimage", help="Ruta al archivo .AppImage a instalar")
    p_install.add_argument("--name", help="Nombre a mostrar para la aplicación")
    p_install.add_argument("--slug", help="Nombre del comando para la terminal")
    p_install.add_argument("--flags", help="Parámetros adicionales al ejecutar (ej. --no-sandbox)")
    p_install.add_argument("--no-desktop", action="store_true", help="No crear acceso directo en el Escritorio")
    p_install.add_argument("--no-terminal", action="store_true", help="No crear enlace en ~/.local/bin")
    p_install.set_defaults(func=cmd_install)

    # list command
    p_list = subparsers.add_parser("list", help="Lista todas las aplicaciones AppImage instaladas")
    p_list.set_defaults(func=cmd_list)

    # uninstall command
    p_uninstall = subparsers.add_parser("uninstall", help="Desinstala completamente un AppImage")
    p_uninstall.add_argument("slug", help="Identificador o comando de la aplicación a desinstalar")
    p_uninstall.set_defaults(func=cmd_uninstall)

    # check-deps command
    p_deps = subparsers.add_parser("check-deps", help="Verifica dependencias del sistema (FUSE 2)")
    p_deps.add_argument("--fix", action="store_true", help="Instalar automáticamente dependencias faltantes")
    p_deps.set_defaults(func=cmd_check_deps)

    # gui command
    p_gui = subparsers.add_parser("gui", help="Abre la interfaz gráfica GTK4/Libadwaita")
    p_gui.add_argument("appimage", nargs="?", help="Archivo AppImage opcional a pre-cargar")

    # If first argument looks like a .AppImage file directly or no args, launch GUI
    if len(argv) == 0:
        from appimage_installer.gui import run_gui
        return run_gui(None)
    elif len(argv) == 1 and (argv[0].endswith(".AppImage") or argv[0].endswith(".appimage")):
        from appimage_installer.gui import run_gui
        return run_gui(argv[0])
    elif argv[0] == "gui":
        file_arg = argv[1] if len(argv) > 1 else None
        from appimage_installer.gui import run_gui
        return run_gui(file_arg)

    args = parser.parse_args(argv)
    if hasattr(args, "func"):
        return args.func(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
