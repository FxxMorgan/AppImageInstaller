#!/usr/bin/env bash
set -e

BIN_TARGET="/home/feer/.local/bin/appimage-installer"
ALIAS_TARGET="/home/feer/.local/bin/appimage-install"
DESKTOP_ENTRY="/home/feer/.local/share/applications/appimage-installer.desktop"
ICON_SVG="/home/feer/.local/share/icons/hicolor/scalable/apps/appimage-installer.svg"
ICON_PNG="/home/feer/.local/share/icons/hicolor/512x512/apps/appimage-installer.png"
NAUTILUS_SCRIPT="/home/feer/.local/share/nautilus/scripts/Instalar con AppImage Installer"

echo "=================================================="
echo " Desinstalando AppImage Installer del sistema"
echo "=================================================="

rm -f "$BIN_TARGET" "$ALIAS_TARGET"
echo " [✓] Binarios eliminados de ~/.local/bin/"

rm -f "$DESKTOP_ENTRY"
update-desktop-database /home/feer/.local/share/applications >/dev/null 2>&1 || true
echo " [✓] Acceso de aplicaciones eliminado"

rm -f "$ICON_SVG" "$ICON_PNG"
gtk-update-icon-cache -f /home/feer/.local/share/icons/hicolor >/dev/null 2>&1 || true
echo " [✓] Iconos eliminados y caché actualizada"

rm -f "$NAUTILUS_SCRIPT"
echo " [✓] Script de Nautilus eliminado"

echo "=================================================="
echo " Desinstalación del instalador completada."
echo " Las aplicaciones que hayas instalado con él se conservan."
echo "=================================================="
