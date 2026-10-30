# Guía de Contribución

¡Gracias por tu interés en contribuir a **AppImage Installer**!

## Cómo contribuir

1. Haz un Fork del repositorio.
2. Crea una rama descriptiva para tu cambio:
   ```bash
   git checkout -b feature/mi-nueva-mejora
   ```
3. Realiza tus cambios asegurándote de:
   - Mantener el estándar estético **Modo Claro / Swiss Enterprise Clean** en la interfaz GTK4/Libadwaita.
   - Preservar la compatibilidad con Fedora y el ecosistema GNOME.
   - Comprobar que los archivos `.desktop` sigan pasando la validación con `desktop-file-validate`.
4. Envía un Pull Request describiendo claramente los cambios.

## Estilo de Código
- Código Python formateado limpiamente, compatible con Python 3.10+.
- Comentarios y documentación concisa y clara.
