# ClimbApp

## Entorno local

Necesitás Docker con Compose v2 o posterior y el motor de Docker en ejecución. La primera vez, Docker descarga las imágenes de PostgreSQL con pgvector y Redis, y construye la imagen del backend.

Ejecutá este comando desde la raíz del repositorio.

```sh
docker compose up --build
```

El backend espera a PostgreSQL y Redis y aplica las migraciones pendientes antes de iniciar Django. En otra terminal podés verificar los servicios y consultar el estado del backend.

```sh
docker compose ps
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dx vector"'
docker compose exec redis redis-cli ping
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/schema
```

La consulta devuelve la versión instalada de `vector` y Redis responde `PONG`. `/api/health` devuelve HTTP 200 si PostgreSQL y Redis responden, o HTTP 503 con el estado de cada dependencia si alguna falla. `/api/schema` devuelve el documento OpenAPI 3. Para arrancar en segundo plano y esperar a que los servicios estén saludables, usá `docker compose up -d --build --wait`.

| Servicio | Dirección desde tu equipo | Configuración predeterminada |
| --- | --- | --- |
| Django | `127.0.0.1:8000` | Settings de desarrollo |
| PostgreSQL | `127.0.0.1:15432` | Base `climbapp`, usuario `climbapp`, contraseña de desarrollo `climbapp_dev` |
| Redis | `127.0.0.1:6379` | Sin autenticación en el entorno local |

### Configuración por entorno

Compose usa los valores de desarrollo de forma predeterminada. Si necesitás personalizarlos, copiá `.env.example` a `.env` y editá la copia. `BACKEND_PORT`, `POSTGRES_PORT` y `REDIS_PORT` controlan los puertos publicados en tu equipo. Git ignora `.env`.

`docker compose down` detiene el entorno y conserva los volúmenes. PostgreSQL aplica `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD` y habilita `vector` al inicializar un volumen vacío. Si cambiás esos valores en un entorno que podés reiniciar desde cero, `docker compose down --volumes` borra los datos locales de ambos servicios y `docker compose up` los inicializa de nuevo.

### Pruebas del backend

Con Compose en ejecución, corré los tests de integración y validá el esquema.

```sh
docker compose exec backend pytest
docker compose exec backend python manage.py spectacular --validate --fail-on-warn --file /tmp/openapi.yaml
```

Pytest carga `config.settings.test` y crea una base de pruebas en PostgreSQL con el prefijo `test_`. Las pruebas de salud usan el Redis de Compose.

### Imagen de producción

Construí la imagen con `docker build -t climbapp-backend ./backend`. El target final usa `config.settings.prod` y Gunicorn. Suministrá `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` (hosts separados por comas), `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` y `REDIS_URL` al iniciar el contenedor. Si PostgreSQL escucha en otro puerto, configurá `POSTGRES_PORT`; el valor predeterminado es `5432`. El usuario de PostgreSQL debe poder aplicar las migraciones al arrancar.

## Estructura

| Carpeta | Propósito |
| --- | --- |
| `backend/` | Código del núcleo Django |
| `frontend/` | Código de la PWA Vue |
| `ai-service/` | Código del servicio FastAPI |
| `docs/` | Documentación de producto y arquitectura |
| `infra/` | Infraestructura local, incluida la inicialización de pgvector |

`backend/apps/` contiene una app Django por contexto del [modelo de dominio](docs/domain-model.md#contextos-y-dependencias-permitidas).
