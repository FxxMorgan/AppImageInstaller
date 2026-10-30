# AppImage Installer & Manager

Un instalador y gestor visual y de línea de comandos para paquetes **AppImage** en Fedora Workstation y entornos Linux GNOME.

Desarrollado en **Python 3**, **GTK 4** y **Libadwaita**, siguiendo estrictas directrices de diseño **Modo Claro (Swiss / Enterprise Clean)**.

---

## Características Principales

1. **Detección y Resolución de Dependencias**:
   - Detecta automáticamente si la biblioteca **FUSE 2** (`fuse-libs` / `libfuse.so.2`) está instalada en el sistema.
   - Si no está presente, permite instalarla automáticamente mediante un clic o comando seguro con `pkexec`.

2. **Integración Completa en el Sistema**:
   - **Almacenamiento ordenado**: Copia el ejecutable en `~/.local/share/appimages/<slug>/`.
   - **Comando en Terminal**: Crea un ejecutable en `~/.local/bin/<slug>` para poder abrir la aplicación escribiendo su nombre directamente desde la terminal.
   - **Menú de Aplicaciones**: Registra el archivo `.desktop` en `~/.local/share/applications/` con metadatos extraídos y categorías válidas.
   - **Iconos en Alta Resolución**: Extrae el icono original (`.png` o `.svg`) del AppImage e instala las resoluciones en el tema Hicolor (`~/.local/share/icons/hicolor/`).
   - **Acceso Directo en el Escritorio**: Crea el acceso directo en `~/Escritorio` y establece automáticamente el atributo `metadata::trusted: true` (`gio set`) para que GNOME y la extensión DING muestren el icono oficial sin advertencias ni marcas de archivo no confiable.

3. **Gestión y Desinstalación Limpia**:
   - Mantiene un registro centralizado en `~/.local/share/appimages/installed.json`.
   - Permite desinstalar cualquier aplicación por completo (binario, comando de terminal, accesos directos e iconos) con un solo clic o comando.

4. **Integración con Nautilus (Archivos)**:
   - Menú contextual al hacer clic derecho sobre cualquier `.AppImage`:
     - **Abrir con Instalador de AppImage**
     - **Scripts → Instalar con AppImage Installer**
   - Arrastrar y soltar (*Drag & Drop*) directo en la ventana de la aplicación.

---

## Uso

### Modo Gráfico (GUI)
Puedes abrirlo desde el menú de aplicaciones de GNOME buscando **"Instalador de AppImage"**, o desde la terminal:
```bash
appimage-installer
```
- Para pre-cargar un archivo AppImage en la interfaz gráfica:
```bash
appimage-installer /ruta/al/archivo.AppImage
```

### Modo Terminal (CLI)
- **Instalar un AppImage**:
```bash
appimage-installer install /ruta/a/mi-app.AppImage
```
Opciones:
- `--name "Mi Aplicación"`: Personalizar el nombre visible.
- `--slug "mi-app"`: Personalizar el comando para la terminal.
- `--flags="--no-sandbox"`: Pasar banderas de ejecución al binario.
- `--no-desktop`: No crear acceso directo en el escritorio.
- `--no-terminal`: No crear comando en `~/.local/bin/`.

- **Listar aplicaciones instaladas**:
```bash
appimage-installer list
```

- **Desinstalar una aplicación**:
```bash
appimage-installer uninstall <slug>
```

- **Verificar dependencias (FUSE)**:
```bash
appimage-installer check-deps
appimage-installer check-deps --fix
```

---

## Estructura del Proyecto

```
AppImageInstaller/
├── appimage_installer/
│   ├── __init__.py
│   ├── core.py       # Lógica de extracción, permisos, gio metadata, registro y FUSE
│   ├── gui.py        # Interfaz moderna en GTK 4 + Libadwaita (Light Mode)
│   └── cli.py        # Parser de línea de comandos y subcomandos
├── bin/
│   └── appimage-installer
├── assets/
│   ├── appimage-installer.svg
│   └── appimage-installer.desktop
├── install.sh        # Script instalador global en el entorno del usuario
└── README.md
```
