"""Native Libadwaita / GTK4 Graphical User Interface for AppImage Installer.

Strictly follows the Swiss / Enterprise Clean Light Mode guidelines.
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")

from gi.repository import Adw, Gdk, Gio, GLib, GObject, Gtk

from appimage_installer import core


CSS_STYLING = """
/* Swiss / Enterprise Clean Aesthetic (Strict Light Mode) */
window {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: 'Inter', 'Outfit', 'Cantarell', 'Segoe UI', system-ui, sans-serif;
}

headerbar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}

.drop-card {
    background-color: #FFFFFF;
    border: 2px dashed #CBD5E1;
    border-radius: 12px;
    padding: 32px 20px;
    margin: 12px 0;
    transition: all 200ms ease;
}

.drop-card:hover, .drop-card.drag-hover {
    border-color: #4A6FA5;
    background-color: #F1F5F9;
}

.primary-action-btn {
    background-color: #4A6FA5;
    color: #FFFFFF;
    font-weight: 600;
    border-radius: 8px;
    padding: 10px 20px;
    border: none;
}

.primary-action-btn:hover {
    background-color: #3B5B88;
}

.success-badge {
    background-color: #EBF7EE;
    color: #386C45;
    border-radius: 9999px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
}

.app-card-row {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 8px;
}

.app-title {
    font-size: 15px;
    font-weight: 600;
    color: #0F172A;
}

.app-subtitle {
    font-size: 12px;
    color: #64748B;
}

.destructive-action-btn {
    color: #D97D7D;
    background: transparent;
    border-radius: 6px;
}

.destructive-action-btn:hover {
    background-color: #FEE2E2;
    color: #B91C1C;
}
"""


def format_size(bytes_val: int) -> str:
    """Format bytes into readable string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} TB"


class AppImageInstallerWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, initial_appimage: Optional[str] = None):
        super().__init__(application=app)
        self.set_title("Instalador de AppImage")
        self.set_default_size(780, 680)

        # Enforce Light Mode strictly
        style_manager = Adw.StyleManager.get_default()
        style_manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)

        # Apply CSS
        css_provider = Gtk.CssProvider.new()
        css_provider.load_from_data(CSS_STYLING.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        # Main Layout: ToolbarView
        self.toolbar_view = Adw.ToolbarView.new()
        self.set_content(self.toolbar_view)

        # HeaderBar
        self.header_bar = Adw.HeaderBar.new()
        self.header_bar.set_title_widget(Adw.WindowTitle.new("Instalador de AppImage", "Fedora / Linux GNOME"))
        self.toolbar_view.add_top_bar(self.header_bar)

        # Toast overlay for in-app notifications
        self.toast_overlay = Adw.ToastOverlay.new()
        self.toolbar_view.set_content(self.toast_overlay)

        # FUSE Warning Banner
        self.fuse_banner = Adw.Banner.new("FUSE 2 (fuse-libs) no está instalado. Los AppImages requieren libfuse.so.2.")
        self.fuse_banner.set_button_label("Instalar FUSE")
        self.fuse_banner.connect("button-clicked", self._on_install_fuse_clicked)
        self.toolbar_view.add_top_bar(self.fuse_banner)

        # View Stack: Dashboard vs Install Screen
        self.stack = Gtk.Stack.new()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.toast_overlay.set_child(self.stack)

        # Build Views
        self._build_dashboard_view()
        self._build_install_view()

        # Check FUSE status
        self._refresh_fuse_status()

        # If an AppImage path was provided, open directly in install view
        if initial_appimage and os.path.exists(initial_appimage):
            GLib.idle_add(self._load_appimage_for_install, Path(initial_appimage))
        else:
            self.stack.set_visible_child_name("dashboard")

    def _refresh_fuse_status(self):
        fuse_ok, _ = core.check_fuse_installed()
        self.fuse_banner.set_revealed(not fuse_ok)

    def _on_install_fuse_clicked(self, banner):
        self.show_toast("Solicitando permisos para instalar fuse-libs...")
        ok, msg = core.install_fuse_dependency()
        if ok:
            self.show_toast("✓ FUSE 2 instalado exitosamente.")
            self._refresh_fuse_status()
        else:
            self.show_toast(f"Error instalando FUSE: {msg}")

    def show_toast(self, message: str):
        toast = Adw.Toast.new(message)
        toast.set_timeout(4)
        self.toast_overlay.add_toast(toast)

    # =========================================================================
    # VIEW 1: DASHBOARD / MANAGER
    # =========================================================================
    def _build_dashboard_view(self):
        scroll = Gtk.ScrolledWindow.new()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        content_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 16)
        content_box.set_margin_top(24)
        content_box.set_margin_bottom(32)
        content_box.set_margin_start(32)
        content_box.set_margin_end(32)
        scroll.set_child(content_box)

        # 1. Drop Zone / File Picker Box
        drop_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 12)
        drop_box.add_css_class("drop-card")
        drop_box.set_halign(Gtk.Align.FILL)

        drop_icon = Gtk.Image.new_from_icon_name("package-x-generic-symbolic")
        drop_icon.set_pixel_size(48)
        drop_box.append(drop_icon)

        drop_title = Gtk.Label.new("Arrastra un archivo .AppImage aquí")
        drop_title.add_css_class("app-title")
        drop_box.append(drop_title)

        drop_subtitle = Gtk.Label.new("o haz clic en el botón para examinar tus archivos")
        drop_subtitle.add_css_class("app-subtitle")
        drop_box.append(drop_subtitle)

        choose_btn = Gtk.Button.new_with_label("Seleccionar archivo .AppImage...")
        choose_btn.add_css_class("primary-action-btn")
        choose_btn.set_halign(Gtk.Align.CENTER)
        choose_btn.connect("clicked", self._on_choose_file_clicked)
        drop_box.append(choose_btn)

        # Setup Drag and Drop on drop_box
        drop_target = Gtk.DropTarget.new(Gdk.FileList, Gdk.DragAction.COPY)
        drop_target.connect("drop", self._on_file_dropped)
        drop_box.add_controller(drop_target)

        content_box.append(drop_box)

        # 2. Section: Installed AppImages
        section_header_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 8)
        section_title = Gtk.Label.new("Aplicaciones Instaladas")
        section_title.add_css_class("heading")
        section_title.set_halign(Gtk.Align.START)
        section_title.set_hexpand(True)
        section_header_box.append(section_title)

        refresh_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        refresh_btn.set_tooltip_text("Actualizar lista")
        refresh_btn.connect("clicked", lambda b: self._refresh_installed_list())
        section_header_box.append(refresh_btn)

        content_box.append(section_header_box)

        # Installed List Container
        self.installed_list_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 8)
        content_box.append(self.installed_list_box)

        self.stack.add_named(scroll, "dashboard")
        self._refresh_installed_list()

    def _refresh_installed_list(self):
        # Clear previous children
        child = self.installed_list_box.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.installed_list_box.remove(child)
            child = next_child

        apps = core.list_installed()
        if not apps:
            empty_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 8)
            empty_box.set_margin_top(20)
            empty_box.set_margin_bottom(20)
            empty_box.set_halign(Gtk.Align.CENTER)

            empty_icon = Gtk.Image.new_from_icon_name("emblem-default-symbolic")
            empty_icon.set_pixel_size(32)
            empty_box.append(empty_icon)

            empty_lbl = Gtk.Label.new("Aún no tienes aplicaciones instaladas con este asistente.")
            empty_lbl.add_css_class("app-subtitle")
            empty_box.append(empty_lbl)

            self.installed_list_box.append(empty_box)
            return

        for app in apps:
            row = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 14)
            row.add_css_class("app-card-row")
            row.set_valign(Gtk.Align.CENTER)

            # Icon
            icon_widget = None
            if app.icon_path and Path(app.icon_path).exists():
                icon_widget = Gtk.Image.new_from_file(app.icon_path)
            else:
                icon_widget = Gtk.Image.new_from_icon_name(app.icon_path or "application-x-executable")
            icon_widget.set_pixel_size(44)
            row.append(icon_widget)

            # Text Info
            text_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 2)
            text_box.set_hexpand(True)

            name_lbl = Gtk.Label.new(app.name)
            name_lbl.add_css_class("app-title")
            name_lbl.set_halign(Gtk.Align.START)
            text_box.append(name_lbl)

            detail_text = f"Comando: {app.slug} • {format_size(app.size_bytes)}"
            if app.desktop_shortcut_path and Path(app.desktop_shortcut_path).exists():
                detail_text += " • En Escritorio"
            detail_lbl = Gtk.Label.new(detail_text)
            detail_lbl.add_css_class("app-subtitle")
            detail_lbl.set_halign(Gtk.Align.START)
            text_box.append(detail_lbl)

            row.append(text_box)

            # Action: Open
            open_btn = Gtk.Button.new_with_label("Abrir")
            open_btn.set_valign(Gtk.Align.CENTER)
            open_btn.connect("clicked", lambda b, path=app.appimage_path: self._launch_app(path))
            row.append(open_btn)

            # Action: Uninstall
            del_btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            del_btn.add_css_class("destructive-action-btn")
            del_btn.set_tooltip_text(f"Desinstalar {app.name}")
            del_btn.set_valign(Gtk.Align.CENTER)
            del_btn.connect("clicked", lambda b, slug=app.slug, name=app.name: self._confirm_uninstall(slug, name))
            row.append(del_btn)

            self.installed_list_box.append(row)

    def _launch_app(self, app_path: str):
        try:
            subprocess.Popen([app_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            self.show_toast("Iniciando aplicación...")
        except Exception as e:
            self.show_toast(f"Error al iniciar: {e}")

    def _confirm_uninstall(self, slug: str, name: str):
        dialog = Adw.AlertDialog.new(
            f"¿Desinstalar {name}?",
            f"Se eliminará el archivo AppImage, el comando '{slug}' en terminal, los iconos y los accesos directos del escritorio y aplicaciones.",
        )
        dialog.add_response("cancel", "Cancelar")
        dialog.add_response("uninstall", "Desinstalar")
        dialog.set_response_appearance("uninstall", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")

        def on_response(d, response):
            if response == "uninstall":
                ok, msg = core.uninstall_appimage(slug)
                if ok:
                    self.show_toast(f"✓ {name} ha sido desinstalada.")
                    self._refresh_installed_list()
                else:
                    self.show_toast(f"Error: {msg}")

        dialog.connect("response", on_response)
        dialog.present(self)

    def _on_choose_file_clicked(self, button):
        dialog = Gtk.FileDialog.new()
        dialog.set_title("Seleccionar archivo AppImage")

        filter_ai = Gtk.FileFilter.new()
        filter_ai.set_name("Archivos AppImage (*.AppImage, *.appimage)")
        filter_ai.add_pattern("*.AppImage")
        filter_ai.add_pattern("*.appimage")

        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(filter_ai)
        dialog.set_filters(filters)
        dialog.set_default_filter(filter_ai)

        def on_file_selected(d, res):
            try:
                gfile = d.open_finish(res)
                if gfile:
                    file_path = Path(gfile.get_path())
                    self._load_appimage_for_install(file_path)
            except Exception as e:
                # User cancelled or error
                pass

        dialog.open(self, None, on_file_selected)

    def _on_file_dropped(self, drop_target, value, x, y):
        if isinstance(value, Gdk.FileList):
            files = value.get_files()
            if files:
                first_file = Path(files[0].get_path())
                if first_file.suffix.lower() in [".appimage", ""]:
                    self._load_appimage_for_install(first_file)
                    return True
        return False

    # =========================================================================
    # VIEW 2: INSTALLATION CONFIGURATION
    # =========================================================================
    def _build_install_view(self):
        scroll = Gtk.ScrolledWindow.new()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        container = Gtk.Box.new(Gtk.Orientation.VERTICAL, 20)
        container.set_margin_top(24)
        container.set_margin_bottom(32)
        container.set_margin_start(36)
        container.set_margin_end(36)
        scroll.set_child(container)

        # Header preview card
        preview_card = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 20)
        preview_card.add_css_class("app-card-row")
        preview_card.set_margin_bottom(8)

        self.install_icon = Gtk.Image.new_from_icon_name("package-x-generic")
        self.install_icon.set_pixel_size(72)
        preview_card.append(self.install_icon)

        meta_info_box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 4)
        meta_info_box.set_valign(Gtk.Align.CENTER)
        meta_info_box.set_hexpand(True)

        self.install_title_lbl = Gtk.Label.new("Nombre de la Aplicación")
        self.install_title_lbl.add_css_class("heading")
        self.install_title_lbl.set_halign(Gtk.Align.START)
        meta_info_box.append(self.install_title_lbl)

        self.install_meta_lbl = Gtk.Label.new("Versión 1.0 • Tamaño: 0 MB")
        self.install_meta_lbl.add_css_class("app-subtitle")
        self.install_meta_lbl.set_halign(Gtk.Align.START)
        meta_info_box.append(self.install_meta_lbl)

        preview_card.append(meta_info_box)
        container.append(preview_card)

        # Configuration Preferences Group
        config_group = Adw.PreferencesGroup.new()
        config_group.set_title("Configuración de Instalación")
        config_group.set_description("Personaliza cómo se integrará el AppImage en tu sistema Fedora.")

        # App Name Entry
        self.name_entry_row = Adw.EntryRow.new()
        self.name_entry_row.set_title("Nombre visible")
        config_group.add(self.name_entry_row)

        # Slug / Command Entry
        self.slug_entry_row = Adw.EntryRow.new()
        self.slug_entry_row.set_title("Comando en terminal")
        config_group.add(self.slug_entry_row)

        # Desktop Shortcut Switch
        self.desktop_switch_row = Adw.SwitchRow.new()
        self.desktop_switch_row.set_title("Acceso directo en el Escritorio")
        self.desktop_switch_row.set_subtitle("Crea un acceso directo en ~/Escritorio marcado como de confianza.")
        self.desktop_switch_row.set_active(True)
        config_group.add(self.desktop_switch_row)

        # Terminal Command Switch
        self.terminal_switch_row = Adw.SwitchRow.new()
        self.terminal_switch_row.set_title("Comando en terminal (~/.local/bin)")
        self.terminal_switch_row.set_subtitle("Permite ejecutar la aplicación directamente escribiendo su nombre.")
        self.terminal_switch_row.set_active(True)
        config_group.add(self.terminal_switch_row)

        # Menu Launcher Switch
        self.menu_switch_row = Adw.SwitchRow.new()
        self.menu_switch_row.set_title("Acceso en el Menú de Aplicaciones")
        self.menu_switch_row.set_subtitle("Integra la aplicación en la búsqueda y cuadrícula de GNOME.")
        self.menu_switch_row.set_active(True)
        config_group.add(self.menu_switch_row)

        container.append(config_group)

        # Action Buttons
        btn_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 12)
        btn_box.set_halign(Gtk.Align.END)
        btn_box.set_margin_top(12)

        cancel_btn = Gtk.Button.new_with_label("Cancelar")
        cancel_btn.connect("clicked", lambda b: self.stack.set_visible_child_name("dashboard"))
        btn_box.append(cancel_btn)

        self.install_confirm_btn = Gtk.Button.new_with_label("Instalar Aplicación")
        self.install_confirm_btn.add_css_class("primary-action-btn")
        self.install_confirm_btn.connect("clicked", self._on_confirm_install_clicked)
        btn_box.append(self.install_confirm_btn)

        container.append(btn_box)

        self.stack.add_named(scroll, "install")

    def _load_appimage_for_install(self, path: Path):
        self.current_appimage_path = path
        try:
            meta = core.extract_metadata(path)
            self.current_meta = meta

            self.install_title_lbl.set_label(meta.name)
            self.install_meta_lbl.set_label(f"Versión: {meta.version} • Tamaño: {format_size(meta.size_bytes)}")
            self.name_entry_row.set_text(meta.name)
            self.slug_entry_row.set_text(meta.slug)

            if meta.extracted_icon_path and Path(meta.extracted_icon_path).exists():
                self.install_icon.set_from_file(meta.extracted_icon_path)
            else:
                self.install_icon.set_from_icon_name("package-x-generic")

            self.stack.set_visible_child_name("install")
        except Exception as e:
            self.show_toast(f"Error analizando AppImage: {e}")
            self.stack.set_visible_child_name("dashboard")

    def _on_confirm_install_clicked(self, button):
        if not hasattr(self, "current_appimage_path") or not self.current_appimage_path.exists():
            self.show_toast("No hay ningún AppImage cargado.")
            return

        final_name = self.name_entry_row.get_text().strip() or self.current_meta.name
        final_slug = core.slugify(self.slug_entry_row.get_text().strip() or self.current_meta.slug)
        do_desktop = self.desktop_switch_row.get_active()
        do_terminal = self.terminal_switch_row.get_active()
        do_menu = self.menu_switch_row.get_active()

        # Check FUSE requirement before continuing
        fuse_ok, _ = core.check_fuse_installed()
        if not fuse_ok:
            ok, msg = core.install_fuse_dependency()
            if not ok:
                self.show_toast(f"No se pudo instalar FUSE 2: {msg}")

        button.set_sensitive(False)
        button.set_label("Instalando...")

        def do_install():
            try:
                installed = core.install_appimage(
                    source_appimage=self.current_appimage_path,
                    slug=final_slug,
                    name=final_name,
                    create_desktop_shortcut=do_desktop,
                    create_terminal_command=do_terminal,
                    create_menu_launcher=do_menu,
                )
                GLib.idle_add(self._on_install_success, installed)
            except Exception as e:
                GLib.idle_add(self._on_install_error, str(e))
            finally:
                GLib.idle_add(lambda: (button.set_sensitive(True), button.set_label("Instalar Aplicación")))

        import threading

        threading.Thread(target=do_install, daemon=True).start()

    def _on_install_success(self, installed: core.InstalledApp):
        self.show_toast(f"✓ ¡{installed.name} instalada exitosamente!")
        self._refresh_installed_list()
        self.stack.set_visible_child_name("dashboard")

        # Present a clean success alert
        dialog = Adw.AlertDialog.new(
            "¡Instalación Completada!",
            f"'{installed.name}' está lista para usar.\n\n"
            f"• Terminal: Escribe '{installed.slug}'\n"
            f"• Menú de aplicaciones y búsqueda de GNOME\n"
            + ("• Acceso directo en el Escritorio\n" if installed.desktop_shortcut_path else ""),
        )
        dialog.add_response("close", "Cerrar")
        dialog.add_response("launch", "Iniciar Ahora")
        dialog.set_response_appearance("launch", Adw.ResponseAppearance.SUGGESTED)
        dialog.set_default_response("launch")

        def on_resp(d, resp):
            if resp == "launch":
                self._launch_app(installed.appimage_path)

        dialog.connect("response", on_resp)
        dialog.present(self)

    def _on_install_error(self, err_msg: str):
        self.show_toast(f"Error de instalación: {err_msg}")


class AppImageInstallerApp(Adw.Application):
    def __init__(self, initial_appimage: Optional[str] = None):
        super().__init__(
            application_id="cl.cypher.AppImageInstaller",
            flags=Gio.ApplicationFlags.HANDLES_OPEN | Gio.ApplicationFlags.NON_UNIQUE,
        )
        self.initial_appimage = initial_appimage
        self.window = None

    def do_activate(self):
        if not self.window:
            self.window = AppImageInstallerWindow(self, self.initial_appimage)
        self.window.present()

    def do_open(self, files, n_files, hint):
        if n_files > 0:
            file_path = files[0].get_path()
            if self.window:
                self.window._load_appimage_for_install(Path(file_path))
            else:
                self.window = AppImageInstallerWindow(self, file_path)
            self.window.present()


def run_gui(initial_appimage: Optional[str] = None) -> int:
    """Launch the GUI application."""
    app = AppImageInstallerApp(initial_appimage)
    return app.run(sys.argv[:1])
