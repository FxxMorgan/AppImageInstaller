#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_TARGET="/home/feer/.local/bin/appimage-installer"
ALIAS_TARGET="/home/feer/.local/bin/appimage-install"
DESKTOP_DIR="/home/feer/.local/share/applications"
ICONS_DIR="/home/feer/.local/share/icons/hicolor"
NAUTILUS_SCRIPTS="/home/feer/.local/share/nautilus/scripts"

echo "=================================================="
echo " Instalando AppImage Installer en el sistema"
echo "=================================================="

# 1. Crear directorios necesarios
mkdir -p /home/feer/.local/bin
mkdir -p "$DESKTOP_DIR"
mkdir -p "$ICONS_DIR/scalable/apps"
mkdir -p "$ICONS_DIR/512x512/apps"
mkdir -p "$NAUTILUS_SCRIPTS"

# 2. Permisos ejecutables al script principal
chmod +x "$SCRIPT_DIR/bin/appimage-installer"

# 3. Enlaces simbólicos en ~/.local/bin
ln -sf "$SCRIPT_DIR/bin/appimage-installer" "$BIN_TARGET"
ln -sf "$SCRIPT_DIR/bin/appimage-installer" "$ALIAS_TARGET"
echo " [✓] Binarios enlazados en ~/.local/bin/"

# 4. Instalar Icono
cp "$SCRIPT_DIR/assets/appimage-installer.svg" "$ICONS_DIR/scalable/apps/appimage-installer.svg"
# Generar versión PNG de 512 si es posible
if command -v rsvg-convert >/dev/null 2>&1; then
    rsvg-convert -w 512 -h 512 "$SCRIPT_DIR/assets/appimage-installer.svg" -o "$ICONS_DIR/512x512/apps/appimage-installer.png"
fi

# Asegurar index.theme en ~/.local/share/icons/hicolor
if [ ! -f "$ICONS_DIR/index.theme" ] && [ -f "/usr/share/icons/hicolor/index.theme" ]; then
    cp "/usr/share/icons/hicolor/index.theme" "$ICONS_DIR/index.theme"
fi
gtk-update-icon-cache -f "$ICONS_DIR" >/dev/null 2>&1 || true
echo " [✓] Iconos instalados y caché de iconos actualizada"

# 5. Instalar archivo .desktop en aplicaciones del usuario
cp "$SCRIPT_DIR/assets/appimage-installer.desktop" "$DESKTOP_DIR/appimage-installer.desktop"
chmod +x "$DESKTOP_DIR/appimage-installer.desktop"
update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
echo " [✓] Entrada .desktop registrada en el sistema"

# 6. Registrar en Nautilus Scripts para menú contextual
cat << 'EOF' > "$NAUTILUS_SCRIPTS/Instalar con AppImage Installer"
#!/usr/bin/env bash
for file in "$@"; do
    /home/feer/.local/bin/appimage-installer "$file" &
done
EOF
chmod +x "$NAUTILUS_SCRIPTS/Instalar con AppImage Installer"
echo " [✓] Script de Nautilus instalado (clic derecho -> Scripts)"

# 7. Asociar tipo MIME con AppImage
if command -v xdg-mime >/dev/null 2>&1; then
    xdg-mime default appimage-installer.desktop application/vnd.appimage 2>/dev/null || true
    xdg-mime default appimage-installer.desktop application/x-iso9660-appimage 2>/dev/null || true
fi

echo "=================================================="
echo " ¡Instalación completada exitosamente!"
echo "=================================================="
