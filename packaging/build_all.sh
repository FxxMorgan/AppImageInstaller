#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Iniciando compilación de paquetes de distribución..."
"$SCRIPT_DIR/build_rpm.sh"
python3 "$SCRIPT_DIR/build_deb.py"

echo ""
echo "=================================================="
echo " Resumen de paquetes construidos en dist/:"
echo "=================================================="
ls -lh "$SCRIPT_DIR/../dist/"
