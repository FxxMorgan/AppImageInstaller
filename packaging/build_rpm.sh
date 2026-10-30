#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
DIST_DIR="$ROOT_DIR/dist"
RPMBUILD_DIR="/tmp/rpmbuild_appimage_installer"

echo "=================================================="
echo " Construyendo paquete RPM para Fedora / RHEL"
echo "=================================================="

rm -rf "$RPMBUILD_DIR"
mkdir -p "$RPMBUILD_DIR"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
mkdir -p "$DIST_DIR"

# Copy source files to SOURCES
cp -r "$ROOT_DIR"/appimage_installer "$RPMBUILD_DIR/SOURCES/"
mkdir -p "$RPMBUILD_DIR/SOURCES/bin"
cp "$ROOT_DIR/bin/appimage-installer" "$RPMBUILD_DIR/SOURCES/bin/"
cp -r "$ROOT_DIR/assets" "$RPMBUILD_DIR/SOURCES/"
cp "$SCRIPT_DIR/appimage-installer.spec" "$RPMBUILD_DIR/SPECS/"

# Build RPM
rpmbuild --define "_topdir $RPMBUILD_DIR" -bb "$RPMBUILD_DIR/SPECS/appimage-installer.spec"

# Copy generated RPM to dist/
cp "$RPMBUILD_DIR"/RPMS/noarch/*.rpm "$DIST_DIR/"
echo " [✓] RPM generado exitosamente en:"
ls -lh "$DIST_DIR"/*.rpm

rm -rf "$RPMBUILD_DIR"
