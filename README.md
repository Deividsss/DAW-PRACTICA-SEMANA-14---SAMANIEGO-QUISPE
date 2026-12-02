# product_service

Microservicio de productos con **Django 5 + Django REST Framework + PostgreSQL 15**, contenerizado con **Docker** y **Docker Compose**.
Asignatura: Desarrollo de Aplicaciones Web (IS093A) · Semana 14.

## Requisitos
- Docker Desktop + Docker Compose v2
- (Opcional, para el Paso 1) Python 3.11+

## Instalación y despliegue
```bash
git clone <URL_DEL_REPO>
cd product_service
cp .env.example .env          # edita los valores (no subir .env a Git)
docker compose up --build -d
docker compose ps
docker compose exec web python manage.py seed_products   # datos de ejemplo
```
La aplicación queda disponible en `http://localhost:8000/`. Prueba `/health/` y `/api/products/`.

Para escalar horizontalmente, cambia temporalmente en `docker-compose.yml` el mapeo fijo `8000:8000` por un puerto publicado dinámico para que cada réplica reciba uno distinto:
```yaml
ports:
  - target: 8000
    protocol: tcp
```
Luego ejecuta:
```bash
docker compose up -d --scale web=2
docker compose ps
```
Compose muestra los puertos asignados en `docker compose ps`. Para volver al puerto fijo 8000, restaura `8000:8000` y ejecuta `docker compose up -d --scale web=1`.
Utilidades:
```bash
docker compose logs web
docker stats --no-stream
docker compose down            # detener (conserva datos)
docker compose down -v         # detener y borrar volumen de la DB
```

### Ejecución local sin Docker (Paso 1)
Para usar el servidor local en el puerto 8000, detén primero los servicios de Docker con `docker compose stop`. No se pueden ejecutar ambos servidores a la vez en el mismo puerto.

En PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Remove-Item Env:DB_HOST, Env:DJANGO_DEBUG -ErrorAction SilentlyContinue
python manage.py migrate
python manage.py seed_products
python manage.py runserver 127.0.0.1:8000
```
Sin `DB_HOST` el proyecto usa SQLite y activa `DEBUG` para desarrollo local. Para volver a Docker, detén `runserver` con Ctrl+C y ejecuta `docker compose up -d`.

## Arquitectura
```
 Host (Postman / navegador)
        │  puertos 8000-8010
        ▼
 ┌───────────────────────────────────────────┐
 │ red "backend" (bridge, interna)           │
 │  ┌──────────────┐   5432   ┌────────────┐ │
 │  │ web (Django  │ ───────► │ db         │ │
 │  │ + gunicorn)  │          │ PostgreSQL │ │
 │  └──────────────┘          │ 15         │ │
 │                            └─────┬──────┘ │
 └──────────────────────────────────┼────────┘
                                    ▼
                         volumen postgres_data
```
`db` **no** publica puertos al host: solo `web` puede alcanzarla por la red interna.

## Endpoints
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Panel visual para listar y administrar productos |
| GET | `/health/` | 200 `{"status":"healthy","database":"up"}` si la DB responde; 503 si no |
| GET | `/api/products/` | Lista paginada de productos |
| POST | `/api/products/` | Crea un producto |
| GET | `/api/products/{id}/` | Detalle |
| PUT/PATCH | `/api/products/{id}/` | Actualiza |
| DELETE | `/api/products/{id}/` | Elimina |
| — | `/admin/` | Panel de administración de Django |

Modelo `Product`: `nombre`, `precio` (> 0), `stock`, `categoria`.

## Decisiones técnicas
- **Multi-stage build**: el *builder* instala dependencias; el *runtime* solo copia lo instalado → imagen más pequeña y sin herramientas de compilación.
- **Usuario no-root** (`app`) en la imagen final.
- **Cache de capas**: se copia `requirements.txt` antes que el código; `pip --no-cache-dir`.
- **`.dockerignore`**: excluye `.git`, `venv/`, `__pycache__/`, `.env`, `db.sqlite3`.
- **Variables de entorno** (`.env`): ninguna credencial en el YAML ni en el Dockerfile. `.env.example` sirve de plantilla.
- **PostgreSQL en contenedor separado** con volumen persistente y healthcheck (`pg_isready`); `web` espera a que esté `healthy` (`depends_on: condition: service_healthy`).
- **gunicorn** en lugar de `runserver`; logs a stdout/stderr (`docker compose logs`).
- **Health check real**: ejecuta `SELECT 1`; devuelve 503 si la DB falla. `HEALTHCHECK` del Dockerfile lo consulta.
- **WhiteNoise** sirve estáticos (admin / API navegable) sin necesitar nginx.
- **Escalado**: `ports: "8000-8010:8000"` permite varias réplicas sin choque de puertos.

## Problemas encontrados
_(Completa aquí los problemas reales que tuviste y cómo los resolviste.)_

## Git
No se versionan: `.env`, `db.sqlite3`, `__pycache__/`, `venv/` (ver `.gitignore`).
