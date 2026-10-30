# AppImage Installer & Manager

[![Release](https://img.shields.io/badge/Release-v1.0.0-4A6FA5.svg)](https://github.com/FxxMorgan/AppImageInstaller/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Fedora](https://img.shields.io/badge/Fedora-Workstation-294172.svg?logo=fedora&logoColor=white)](https://fedoraproject.org/)
[![GNOME](https://img.shields.io/badge/GNOME-50-4a86cf.svg?logo=gnome&logoColor=white)](https://www.gnome.org/)
[![GTK4](https://img.shields.io/badge/GTK-4.0-4A6FA5.svg)](https://www.gtk.org/)
[![Libadwaita](https://img.shields.io/badge/Libadwaita-1.0-4A6FA5.svg)](https://gnome.pages.gitlab.gnome.org/libadwaita/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)

Un instalador y gestor integral para aplicaciones **AppImage** en Fedora Linux y entornos GNOME. Diseñado para ofrecer una integración perfecta y transparente en el sistema, la terminal y el escritorio.

---

## Capturas de Pantalla

### Interfaz de Usuario (GTK4 / Libadwaita)

| Panel Principal (Dashboard y Aplicaciones) | Asistente de Instalación e Integración |
| :---: | :---: |
| ![Panel Principal](assets/screenshots/dashboard.png) | ![Asistente de Instalación](assets/screenshots/install_dialog.png) |
| *Zona Drag & Drop y listado de aplicaciones instaladas* | *Detección de iconos, comando en terminal y accesos directos* |

### Integración en el Administrador de Archivos (Nautilus)

| Menú Contextual de Archivos | Acceso Rápido en Scripts |
| :---: | :---: |
| ![Menu Contextual Nautilus](assets/screenshots/nautilus_menu.png) | ![Submenu Scripts](assets/screenshots/nautilus_scripts.png) |
| *Clic derecho sobre cualquier .AppImage* | *Instalación directa con un solo clic* |

---

## Por qué esta herramienta

Aunque existen herramientas genéricas para AppImages, la mayoría presentan problemas en distribuciones modernas como **Fedora 40/41/42/43/44**:

| Característica | AppImage Installer (Este proyecto) | Gear Lever | AppImageLauncher |
| :--- | :---: | :---: | :---: |
| **Detección y resolución de FUSE 2** (`fuse-libs` en Fedora) | Soportado (Automático con Polkit) | No disponible (Manual) | Incompatible con distros recientes |
| **Iconos confiables en Escritorio** (`metadata::trusted` para DING) | Soportado (Sin marcas de bloqueo) | No disponible (Quedan como no confiables) | No soporta extensiones DING |
| **Comando directo en terminal** (`~/.local/bin/<app>`) | Soportado (Automático) | Manual | No disponible |
| **Extracción sin FUSE montado** | Soportado (Directo) | Parcial | No disponible (Falla sin FUSE) |
| **Interfaz Nativa GTK4 / Libadwaita (Modo Claro)** | Soportado (Enterprise Clean) | Soportado | No disponible (Qt antiguo) |
| **Desinstalación limpia** (binarios, iconos, accesos) | Soportado (Registro JSON) | Soportado | Deja archivos residuales |

---

## Características Principales

1. **Detección Inteligente de Dependencias**:
   - Detecta si `libfuse.so.2` está presente. Si falta, solicita permisos con `pkexec` e instala `fuse-libs` automáticamente.
2. **Iconos Nítidos y Accesos Confiables**:
   - Extrae el icono original en máxima resolución (`.svg` o `.png` de 512x512) y actualiza la caché del tema del sistema (`hicolor`).
   - Configura el atributo `metadata::trusted: true` en `~/Escritorio` para que GNOME y DING no muestren emblemas de archivo no confiable.
3. **Comando de Terminal Inmediato**:
   - Cada AppImage instalado genera un comando ejecutable en `~/.local/bin/` (ej. `dofus`, `cursor`, `obsidian`), permitiendo abrirlo escribiendo su nombre en cualquier consola.
4. **Integración con Nautilus (Archivos)**:
   - Soporte de arrastrar y soltar (*Drag & Drop*) en la ventana principal.
   - Menú contextual: Clic derecho sobre un `.AppImage` -> **Abrir con Instalador de AppImage** o **Scripts -> Instalar con AppImage Installer**.
5. **Gestor y Desinstalador Limpio**:
   - Lista visual de aplicaciones instaladas con su tamaño y comandos.
   - Desinstalación con un solo clic que remueve el ejecutable, accesos directos, enlaces de terminal e iconos sin dejar residuos en el sistema.

---

## Instalación

### Opción 1: Paquetes Nativos (.rpm y .deb)

Descarga el paquete listo para instalar desde la sección de [Releases de GitHub](https://github.com/FxxMorgan/AppImageInstaller/releases):

- **Fedora / RHEL / openSUSE (.rpm)**:
  ```bash
  sudo dnf install ./appimage-installer-1.0.0-1.fc44.noarch.rpm
  ```
- **Ubuntu / Debian / Linux Mint (.deb)**:
  ```bash
  sudo apt install ./appimage-installer_1.0.0_all.deb
  ```

### Opción 2: Instalación directa desde el repositorio

```bash
git clone https://github.com/FxxMorgan/AppImageInstaller.git
cd AppImageInstaller
./install.sh
```

El script configurará:
- Los binarios `appimage-installer` y `appimage-install` en `~/.local/bin/`.
- El icono del programa en `~/.local/share/icons/hicolor/`.
- La entrada del menú de aplicaciones en `~/.local/share/applications/`.
- El script de acción rápida para el menú contextual de Nautilus.

---

## Guía de Uso

### Interfaz Gráfica (GUI)

Abre el programa desde la cuadrícula de aplicaciones de GNOME buscando **Instalador de AppImage**, o ejecuta:

```bash
appimage-installer
```

Para pre-cargar un archivo AppImage directamente en la ventana de configuración:

```bash
appimage-installer /ruta/a/mi-programa.AppImage
```

---

### Terminal (CLI)

El instalador incluye una interfaz de línea de comandos completa:

#### Instalar una aplicación
```bash
appimage-installer install /ruta/a/mi-aplicacion.AppImage
```
*Opciones opcionales:*
- `--name "Mi Nombre Personalizado"`: Define el nombre visible en el menú.
- `--slug "comando-cli"`: Define el comando para la terminal.
- `--flags="--no-sandbox"`: Pasa parámetros adicionales al ejecutar.
- `--no-desktop`: Omite el acceso directo en el Escritorio.
- `--no-terminal`: Omite el comando en `~/.local/bin/`.

#### Listar aplicaciones instaladas
```bash
appimage-installer list
```

#### Desinstalar una aplicación
```bash
appimage-installer uninstall <slug>
```

#### Comprobar dependencias (FUSE 2)
```bash
appimage-installer check-deps
appimage-installer check-deps --fix
```

---

## Tecnologías

- **Lenguaje**: Python 3 (3.10+)
- **Toolkit Gráfico**: GTK 4, Libadwaita, GObject Introspection (`PyGObject`)
- **Estándares**: FreeDesktop.org (Desktop Entry Specification, Icon Theme Specification)
- **Compatibilidad**: Fedora Workstation 40/41/42/43/44+, Ubuntu, Arch Linux, openSUSE

---

## Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE). Desarrollado por [Fernando Solis Morgan (FxxMorgan)](https://github.com/FxxMorgan).
