# MetroMed Django

## Descripción
Proyecto desarrollado en Django para la gestión del Metro de Medellín. Cumple estrictamente con el paradigma de Programación Orientada a Objetos (POO).

## Tecnologías y Características
1. **Login con Roles**: Sistema de autenticación utilizando el modelo AbstractBaseUser y decoradores personalizados por roles (Administrador).
2. **CRUD Completo**: Sistema de gestión de usuarios implementado (creación, lectura, actualización y eliminación).
3. **Menú SPA**: Desarrollado con Vanilla JS (Fetch API) para recargar dinámicamente el contenido sin refresh total.
4. **Alertas**: Notificaciones gestionadas usando el framework "messages" de Django y presentadas mediante Toasts de Bootstrap.
5. **Bootstrap Local**: Archivos CSS y JS instalados en la carpeta `static`, evitando CDNs. Temática basada en color Aguamarina (`#7fffd4`).
6. **Seguridad**: 4 capas implementadas, incluyendo expresiones regulares (Regex) para saneamiento de caracteres en Frontend y Backend.

## Base de Datos
- **Supabase (PostgreSQL)** con mapeo de campos críticos: `id_usuario`, `id_rol`, `nombre`, `correo`, `contrasena`, `fecha_registro`, `saldo_metrocoins`, `verificado`.

## Instalación

1. Clona este repositorio.
2. Crea el entorno virtual e instala las dependencias:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Ejecuta las migraciones y lanza el servidor local:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py runserver
   ```