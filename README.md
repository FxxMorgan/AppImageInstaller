# AppImage Installer & Manager 🚀

[![CI](https://github.com/FxxMorgan/AppImageInstaller/actions/workflows/ci.yml/badge.svg)](https://github.com/FxxMorgan/AppImageInstaller/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Fedora](https://img.shields.io/badge/Fedora-Workstation-294172?logo=fedora&logoColor=white)](https://fedoraproject.org/)
[![GNOME](https://img.shields.io/badge/GNOME-50%20%7C%20Wayland-4a86cf?logo=gnome&logoColor=white)](https://www.gnome.org/)
[![GTK4 & Libadwaita](https://img.shields.io/badge/UI-GTK4%20%2F%20Libadwaita-4A6FA5)](https://gnome.pages.gitlab.gnome.org/libadwaita/)

Un instalador y gestor integral para aplicaciones **AppImage** en Fedora Linux y entornos GNOME. Diseñado para ofrecer una integración perfecta y transparente en el sistema, la terminal y el escritorio.

---

## 📸 Capturas de Pantalla

| Panel Principal (Dashboard y Aplicaciones) | Asistente de Instalación e Integración |
| :---: | :---: |
| ![Panel Principal](assets/screenshots/dashboard.png) | ![Asistente de Instalación](assets/screenshots/install_dialog.png) |
| *Zona Drag & Drop y listado de aplicaciones instaladas* | *Detección de iconos, comando en terminal y accesos directos* |

---

## 💡 ¿Por qué esta herramienta?

Aunque existen herramientas genéricas para AppImages, la mayoría presentan problemas en distribuciones modernas como **Fedora 40/41/42/43/44**:

| Característica | **AppImage Installer** (Este proyecto) | **Gear Lever** | **AppImageLauncher** |
| :--- | :---: | :---: | :---: |
| **Detección y resolución de FUSE 2** (`fuse-libs` en Fedora) | ✅ Automática con Polkit | ❌ Requiere manual | ❌ Incompatible con distros recientes |
| **Iconos confiables en Escritorio** (`metadata::trusted` para DING) | ✅ Automático (sin marcas 'x') | ❌ Quedan como 'untrusted' | ❌ No soporta extensiones DING |
| **Comando directo en terminal** (`~/.local/bin/<app>`) | ✅ Generación automática | ⚠️ Opcional/manual | ❌ Solo lanzador GUI |
| **Extracción sin FUSE montado** | ✅ Lee metadatos directamente | ⚠️ Parcial | ❌ Falla si no hay FUSE |
| **Interfaz Nativa GTK4 / Libadwaita (Light Mode)** | ✅ Estilo Swiss / Clean | ✅ GTK4 | ❌ Qt / C++ antiguo |
| **Desinstalación 100% limpia** (binarios, iconos, accesos) | ✅ Registro JSON central | ✅ Sí | ⚠️ Deja restos en caché |

---

## ✨ Características Principales

1. **Detección Inteligente de Dependencias**:
   - Detecta si `libfuse.so.2` está presente. Si falta, solicita permisos con `pkexec` e instala `fuse-libs` automáticamente.
2. **Iconos Nítidos y Accesos Confiables**:
   - Extrae el icono original en máxima resolución (`.svg` o `.png` de 512x512) y actualiza la caché del tema del sistema (`hicolor`).
   - Configura el atributo `metadata::trusted: true` en `~/Escritorio` para que GNOME y DING no muestren emblemas de archivo no confiable.
3. **Comando de Terminal Inmediato**:
   - Cada AppImage instalado genera un comando ejecutable en `~/.local/bin/` (ej. `dofus`, `cursor`, `obsidian`), permitiendo abrirlo escribiendo su nombre en cualquier consola.
4. **Integración con Nautilus (Archivos)**:
   - Soporte de arrastrar y soltar (*Drag & Drop*) en la ventana principal.
   - Menú contextual: Clic derecho sobre un `.AppImage` → **"Abrir con Instalador de AppImage"** o **Scripts → "Instalar con AppImage Installer"**.
5. **Gestor y Desinstalador Limpio**:
   - Lista visual de aplicaciones instaladas con su tamaño y comandos.
   - Desinstalación con un solo clic que remueve el ejecutable, accesos directos, enlaces de terminal e iconos sin dejar basura en el sistema.

---

## 📦 Instalación

Clona el repositorio y ejecuta el instalador del sistema:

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

## 🚀 Guía de Uso

### Interfaz Gráfica (GUI)

Abre el programa desde la cuadrícula de aplicaciones de GNOME buscando **"Instalador de AppImage"**, o ejecuta:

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

## 🛠️ Tecnologías

- **Lenguaje**: Python 3 (3.10+)
- **Toolkit Gráfico**: GTK 4, Libadwaita, GObject Introspection (`PyGObject`)
- **Estándares**: FreeDesktop.org (Desktop Entry Specification, Icon Theme Specification)
- **Compatibilidad**: Fedora Workstation 40/41/42/43/44+, Ubuntu, Arch Linux, openSUSE

---

## 📄 Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE). Desarrollado por [Fernando Solis Morgan (FxxMorgan)](https://github.com/FxxMorgan).
