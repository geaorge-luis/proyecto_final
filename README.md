# Sistema Web Institucional

Aplicación web desarrollada con Flask para gestión académica.

## 🚀 Despliegue en Render.com

1. Subir este repositorio a GitHub.
2. Crear un servicio tipo Web en [Render.com](https://render.com).
3. Conectar el repositorio y Render detectará `render.yaml`.
4. Asegúrate de configurar variables de entorno si usas `.env`.

## 🧱 Estructura del proyecto

- `app.py`: archivo principal
- `templates/`: HTML
- `static/`: CSS, JS, imágenes
- `instance/`: base de datos local (no se sube)
- `requirements.txt`: dependencias
- `render.yaml`: configuración para Render

## 🔐 Variables de entorno

Configura en Render:
- `FLASK_ENV=production`
- `SECRET_KEY=tu_clave`
