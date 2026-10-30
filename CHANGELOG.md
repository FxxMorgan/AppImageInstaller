# Changelog

Todos los cambios notables en este proyecto serán documentados en este archivo.
El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).

## [1.0.0] - 2026-10-29

### Añadido
- Interfaz gráfica moderna en **GTK 4** y **Libadwaita** con soporte de arrastrar y soltar (*Drag & Drop*).
- CLI completo con subcomandos `install`, `list`, `uninstall`, `check-deps` y `gui`.
- Detección automática y resolución de dependencia **FUSE 2** (`fuse-libs`) mediante `pkexec`.
- Extracción de iconos de alta resolución (`.png` / `.svg`) y metadatos sin necesidad de montar FUSE.
- Integración automática en la terminal (`~/.local/bin/<slug>`).
- Integración en el menú de aplicaciones de GNOME (`~/.local/share/applications/`).
- Creación de accesos directos en `~/Escritorio` con asignación automática de `metadata::trusted: true` para evitar advertencias de archivo no confiable en extensiones como DING.
- Scripts de contexto para el administrador de archivos Nautilus.
- Registro centralizado en `~/.local/share/appimages/installed.json` con desinstalación limpia en un solo clic.
