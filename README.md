# Eventool — Plataforma de gestión de eventos para ONGs

Aplicación web en Flask para administrar eventos, actividades y voluntarios, con inscripción, registro de asistencia, emisión de certificados PDF y reportes. Incluye control de acceso por roles (administrador, coordinador, voluntario) y una interfaz simple y responsiva.

## Características

- Gestión de usuarios y autenticación.
- Creación y administración de eventos y actividades.
- Inscripción y cancelación por parte de voluntarios.
- Registro de asistencia por evento.
- Emisión de certificados PDF por evento/voluntario.
- Reportes y métricas de eventos y voluntarios.

## Tecnologías

- Backend: `Flask`, `Flask-Login`, `Flask-SQLAlchemy`
- Base de datos: `SQLite` (desarrollo) y `MySQL` (producción)
- Templating: `Jinja2`
- PDF: `reportlab`

## Requisitos

- Python 3.10+
- Dependencias del proyecto en `requirements.txt`

## Puesta en marcha

1. Crear y activar un entorno virtual.

   - Windows (PowerShell):
     ```powershell
     py -3 -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - Linux/macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

2. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Configurar variables de entorno:

- Windows (PowerShell):

  ```powershell
  # Clave de sesión (requerida en producción)
  $env:SECRET_KEY = "cambia-esta-clave"

  # Desarrollo (SQLite por defecto)
  $env:DB_ENGINE = "sqlite"

  # Producción (MySQL)
  # Opción A: variables separadas
  $env:DB_ENGINE = "mysql"
  $env:MYSQL_HOST = "localhost"
  $env:MYSQL_PORT = "3306"
  $env:MYSQL_DB = "ong"
  $env:MYSQL_USER = "root"
  $env:MYSQL_PASSWORD = "tu_password"

  # Opción B: URL completa
  $env:DATABASE_URL = "mysql+pymysql://user:pass@localhost:3306/ong?charset=utf8mb4"
  ```

4. Iniciar la aplicación:
   ```bash
   python app.py
   ```

La base de datos `sqlite:///ong.db` se crea automáticamente en el primer arranque (modo desarrollo).

## Estructura del proyecto

```
proyecto_kalel/
├─ app.py                 # Configuración Flask y registro de blueprints
├─ models.py              # Modelos SQLAlchemy (usuarios, eventos, actividades, etc.)
├─ auth.py                # Registro / login / logout
├─ users.py               # Gestión de usuarios y perfil de voluntario
├─ events.py              # CRUD y listado de eventos, inscripciones
├─ activities.py          # CRUD y listado de actividades
├─ attendance.py          # Registro y consulta de asistencias
├─ certificates.py        # Emisión y descarga de certificados PDF
├─ reports.py             # Reportes de eventos y voluntarios
├─ requirements.txt       # Dependencias del proyecto
├─ templates/             # Vistas Jinja2
└─ static/                # Estilos CSS y recursos
```

## Roles y permisos

- Administrador: gestiona usuarios, eventos, reportes.
- Coordinador: crea y edita eventos/actividades, registra asistencias, emite certificados.
- Voluntario: se inscribe a eventos, marca asistencia y descarga certificados.

## Flujo básico

1. Registro de un voluntario desde `Auth`.
2. Un administrador crea y gestiona usuarios y eventos.
3. Voluntarios se inscriben y, el día del evento, registran asistencia.
4. Coordinadores/administradores emiten certificados.
5. Reportes disponibles para analizar participación y resultados.

## Configuración

- `SECRET_KEY`: clave para sesiones. Debe definirse en producción.
- Base de datos:
  - Desarrollo: `SQLite` por defecto (`sqlite:///ong.db`). No requiere configuración adicional.
  - Producción: `MySQL` usando alguna de estas opciones de entorno:
    - `DB_ENGINE=mysql` + `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DB`, `MYSQL_USER`, `MYSQL_PASSWORD`
    - `DATABASE_URL` con el formato `mysql+pymysql://user:pass@host:port/db?charset=utf8mb4`
  - Si no se define nada, se usa SQLite.
  - Ver `.env.example` para una plantilla de variables.

## Generación de certificados

- Se generan con `reportlab` y se almacenan en disco (directorio `certificados/`).
- Descarga disponible desde la sección de certificados.

## Reportes

- Vista HTML con métricas por evento y voluntario.
- Exportación CSV de eventos en `reports/events.csv`.

## Desarrollo

- Estilos en `static/style.css`.
- Vistas en `templates/` con condicionales por rol.
- Para pruebas unitarias se incluye `pytest` en `requirements.txt` (no hay suites predefinidas).

## Seguridad

- Contraseñas almacenadas con `Werkzeug` (hashing).
- Control de acceso por roles en cada blueprint.

## Licencia

MIT.
