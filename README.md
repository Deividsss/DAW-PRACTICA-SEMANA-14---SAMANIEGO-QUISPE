# Deivid Inventario

Microservicio para consultar y administrar productos. El proyecto usa Django 5, Django REST Framework, PostgreSQL 15, Docker y Docker Compose.

Esta guía está escrita paso a paso para Windows y PowerShell. Sigue los pasos en orden y guarda las capturas indicadas como `C01.png` hasta `C19.png`.

## 1. Requisitos y preparación

Necesitas:

- Windows 10 u 11.
- Visual Studio Code.
- Python 3.11 o superior para ejecutar Django localmente.
- Docker Desktop con el motor iniciado para construir y ejecutar contenedores.
- Git, si vas a clonar el repositorio.

Si todavía no tienes el proyecto en tu equipo, clónalo:

```powershell
git clone https://github.com/Deividsss/DAW-PRACTICA-SEMANA-14---SAMANIEGO-QUISPE.git
cd DAW-PRACTICA-SEMANA-14---SAMANIEGO-QUISPE
```

Si ya tienes el proyecto abierto en VS Code, entra a esa carpeta desde PowerShell:

```powershell
cd C:\Users\DEIVID\Desktop\product_service
```

Comprueba Docker antes de los pasos de contenedores:

```powershell
docker --version
docker compose version
docker info
```

Si `docker` no se reconoce, instala Docker Desktop, reinicia Windows y abre una terminal nueva. Si `docker info` no puede conectar con el servidor, espera a que Docker Desktop indique que el motor está iniciado.

> **Importante:** no muestres ni subas el archivo `.env` con sus valores reales. Usa bloques opacos para ocultar contraseñas y claves en cualquier captura.

## Paso 1: ejecutar Django con `runserver`

La aplicación tiene un panel visual en `/`, una API en `/api/products/`, un chequeo de salud en `/health/` y el panel administrativo de Django en `/admin/`.

### C01 — Estructura del proyecto

1. Abre en VS Code la carpeta del proyecto.
2. Deja visible el panel **Explorer** con las carpetas `api` y `product_service`, y archivos como `manage.py`, `Dockerfile` y `docker-compose.yml`.
3. Toma la captura y guárdala como `C01.png`.

### C02 — Modelo, serializador y vistas

Abre estas tres pestañas en VS Code:

- `api/models.py`: define los campos del producto.
- `api/serializers.py`: convierte productos a JSON y valida sus datos.
- `api/views.py`: contiene la API y el panel web.

Toma la captura como `C02.png`.

### Preparar el entorno local

El proyecto tiene un entorno virtual para no mezclar sus paquetes con los de otros proyectos. Estos comandos lo crean si todavía no existe e instalan las dependencias:

```powershell
if (-not (Test-Path .\venv\Scripts\python.exe)) {
    python -m venv venv
}
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para desarrollo local se usa SQLite. Limpia de la terminal las variables que podrían hacer que Django intente conectarse a PostgreSQL por Docker:

```powershell
Remove-Item Env:DB_HOST, Env:DJANGO_DEBUG -ErrorAction SilentlyContinue
```

Comprueba Django y prepara la base local:

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_products
.\venv\Scripts\python.exe manage.py test api
```

`seed_products` agrega cuatro productos de ejemplo si la tabla está vacía. Si dice que ya existen productos, puedes continuar.

### C03 — Servidor local

El puerto 8000 solo puede ser usado por un servidor a la vez. Si Docker está ejecutándose, detenlo antes de iniciar `runserver`:

```powershell
docker compose stop
```

Inicia Django:

```powershell
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Deja esta terminal abierta. Debe mostrar que el servidor está activo en `http://127.0.0.1:8000/`. Toma la captura de la terminal como `C03.png`.

### C04 — API en el navegador

Abre esta dirección para ver la lista de productos de la API:

```text
http://127.0.0.1:8000/api/products/
```

Toma la captura como `C04.png`. El panel visual está en `http://127.0.0.1:8000/`.

## Paso 2: imagen con Dockerfile

El `Dockerfile` tiene dos etapas: `builder` instala dependencias y `runtime` crea la imagen final. El contenedor final usa el usuario sin privilegios `app`.

### C05 — Dockerfile

Abre `Dockerfile` en VS Code. Acomoda el editor para mostrar las dos etapas (`builder` y `runtime`), `USER app`, `HEALTHCHECK` y `CMD`. Toma la captura como `C05.png`.

### C06 — Archivos excluidos del contexto Docker

Abre `.dockerignore` y captura su contenido como `C06.png`. Incluye exclusiones como `.env`, `venv`, `.git` y `db.sqlite3` para no copiar archivos locales o secretos a la imagen.

### C07 — Construir la imagen

Desde la carpeta del proyecto ejecuta:

```powershell
docker build -t product_service:1.0 .
```

El punto final indica que Docker usa la carpeta actual como contexto de construcción. Espera a que termine sin errores y captura el comando y las últimas líneas como `C07.png`.

### C08 — Consultar tamaño de imagen

```powershell
docker images product_service
```

La tabla muestra el repositorio, la etiqueta `1.0`, el ID y el tamaño. Tómala como `C08.png`.

### C09 — Comprobar el usuario del contenedor

```powershell
docker run --rm product_service:1.0 whoami
```

Debe imprimir `app`, no `root`. `--rm` elimina el contenedor de prueba al terminar. Toma la captura como `C09.png`.

## Paso 3: Docker Compose

Compose levanta dos servicios:

- `web`: Django y Gunicorn, publicado normalmente en el puerto 8000.
- `db`: PostgreSQL 15; no publica puertos al host. Solo `web` lo alcanza por la red interna.

La base de datos persiste en el volumen `postgres_data`.

### Preparar `.env`

Si todavía no existe `.env`, cópialo desde la plantilla:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
notepad .env
```

`.env.example` contiene los nombres y valores de ejemplo. En `.env`, configura una clave secreta y una contraseña propias. Para Docker, `DB_HOST` debe ser `db`. No publiques `.env` ni incluyas sus valores reales en capturas.

### C10 — Configuración de Compose

Abre `docker-compose.yml` y captura donde se vean:

- Los servicios `web` y `db`.
- El volumen `postgres_data`.
- La red `backend`.
- Que `db` no tiene una sección `ports`.

Guarda como `C10.png`.

### C11 — Variables de entorno

Abre `.env.example` y `.env`. Toma la captura como `C11.png`, tapando con rectángulos opacos los valores reales de `DJANGO_SECRET_KEY` y `DB_PASSWORD` en `.env`. Deben verse los nombres de las variables, no las credenciales.

### C12 — Iniciar los servicios

Inicia Docker Compose en segundo plano:

```powershell
docker compose up --build -d
docker compose ps
```

Espera hasta que `db` aparezca como `healthy` y `web` esté iniciado. La tabla debe mostrar `8000->8000` para `web` y ningún puerto publicado para `db`. Captura la terminal como `C12.png`.

Carga los productos de ejemplo en PostgreSQL:

```powershell
docker compose exec web python manage.py seed_products
```

Comprueba el panel en `http://localhost:8000/` y la API en `http://localhost:8000/api/products/`.

## Paso 4: health check

El endpoint consulta la base de datos ejecutando `SELECT 1`. Devuelve estado `200` si responde y `503` si no.

### C13 — Código del endpoint

Abre `api/health.py` y muestra la función `health_check`. Captura como `C13.png`.

### C14 — Health check de Docker

Abre `Dockerfile` y muestra las instrucciones `HEALTHCHECK` y `CMD ["gunicorn", ...]`. Captura como `C14.png`.

### C15 — Base de datos saludable

Con los servicios iniciados, ejecuta:

```powershell
curl.exe -i http://localhost:8000/health/
```

Debe mostrar `HTTP/1.1 200 OK` y un cuerpo parecido a:

```json
{"status": "healthy", "database": "up"}
```

Guarda la captura como `C15.png`.

### C16 — Prueba opcional con la base detenida

Esto detiene PostgreSQL temporalmente, pero **no borra sus datos**. Mientras `web` sigue activo, ejecuta:

```powershell
docker compose stop db
curl.exe -i http://localhost:8000/health/
```

Debe responder `503 Service Unavailable` con:

```json
{"status": "unhealthy", "database": "down"}
```

Captura como `C16.png` y vuelve a iniciar la base inmediatamente:

```powershell
docker compose start db
docker compose ps
```

Espera a que `db` figure como `healthy`. No uses `docker compose down -v`: ese comando elimina el volumen con los datos.

## Paso 5: despliegue y escalado

### C17 — Construir y desplegar en primer plano

Detén `runserver` local si aún está abierto; Docker también necesita el puerto 8000. Ejecuta:

```powershell
docker compose up --build
```

Este comando queda mostrando los registros y no vuelve al prompt mientras los contenedores estén activos. Espera a que PostgreSQL esté saludable y Gunicorn inicie. Toma la captura como `C17.png`.

Puedes usar otra terminal para ejecutar el siguiente comando sin cerrar la terminal de Compose:

```powershell
docker compose exec web python manage.py seed_products
```

### C18 — Productos desde la API

Abre `http://localhost:8000/api/products/`. Debe mostrar los datos de productos. Captura como `C18.png`.

### C19 — Escalar a dos instancias

Con el mapeo fijo `8000:8000`, dos contenedores no pueden publicar el mismo puerto del host. Para escalar:

1. Detén el Compose en primer plano con **Ctrl+C**.
2. En `docker-compose.yml`, reemplaza temporalmente:

   ```yaml
   ports:
     - "8000:8000"
   ```

   por:

   ```yaml
   ports:
     - target: 8000
       protocol: tcp
   ```

   Al omitir el puerto del host, Docker asigna uno distinto a cada instancia.
3. Ejecuta:

   ```powershell
   docker compose up -d --scale web=2
   docker compose ps
   ```

La salida debe mostrar dos contenedores `web` y un `db`. Los puertos de `web` serán asignados dinámicamente; consúltalos en la columna `PORTS`. Captura como `C19.png`.

### Volver al puerto normal 8000

Después de la captura, restaura en `docker-compose.yml`:

```yaml
ports:
  - "8000:8000"
```

Deja una sola réplica y reconstruye/inicia:

```powershell
docker compose up -d --build --scale web=1
docker compose ps
```

La aplicación vuelve a estar disponible en `http://localhost:8000/`.

## Direcciones y operaciones útiles

| Dirección o comando | Uso |
|---|---|
| `http://localhost:8000/` | Panel visual Deivid Inventario |
| `http://localhost:8000/api/products/` | API navegable de productos |
| `http://localhost:8000/health/` | Estado de la aplicación y la base de datos |
| `http://localhost:8000/admin/` | Administración de Django |
| `docker compose logs web` | Ver registros de Django/Gunicorn |
| `docker compose ps` | Ver estado, réplicas y puertos |
| `docker stats --no-stream` | Consultar uso de recursos |
| `docker compose down` | Detener y quitar contenedores; conserva datos |
| `docker compose down -v` | También borra el volumen de PostgreSQL; úsalo solo si quieres eliminar los datos |

## Solución de problemas frecuentes

### `docker` no se reconoce

Instala Docker Desktop, reinicia Windows, abre Docker Desktop y usa una terminal nueva.

### El puerto 8000 ya está ocupado

No ejecutes `runserver` y el servicio `web` de Docker al mismo tiempo en el mismo puerto. Detén el servidor que no estés usando. Para dos réplicas, sigue el paso C19: el puerto del host debe ser dinámico o necesitarías un proxy inverso.

### Django local intenta conectarse al host `db`

`db` solo existe dentro de la red de Docker. En la terminal local, elimina esas variables antes de iniciar Django:

```powershell
Remove-Item Env:DB_HOST, Env:DJANGO_DEBUG -ErrorAction SilentlyContinue
```

En `.env`, conserva `DB_HOST=db` para Docker Compose.

### La API navegable se ve sin estilos

En modo local, Django necesita `DEBUG=True` para servir los estáticos durante el desarrollo. Cierra y abre una terminal nueva, elimina `DJANGO_DEBUG` como se indica arriba y reinicia `runserver`. En Docker, WhiteNoise sirve los archivos estáticos recopilados durante la construcción de la imagen.

### `web` no inicia o la base no está saludable

Consulta:

```powershell
docker compose ps
docker compose logs db
docker compose logs web
```

Revisa que `.env` exista y que sus nombres coincidan con `.env.example`.

## Modelo de datos

`Product` contiene:

- `nombre`: nombre del producto.
- `precio`: precio mayor que cero.
- `stock`: unidades disponibles.
- `categoria`: categoría del producto.
- `creado`: fecha de creación.

## Archivos locales y seguridad

No se deben versionar `.env`, `db.sqlite3`, `venv/`, `staticfiles/` ni archivos `.pyc`. `.gitignore` los excluye. `.env.example` sí se puede compartir porque solo es una plantilla; no pongas credenciales reales allí.
