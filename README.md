# ClimbApp

## Entorno local

Necesitás Docker con Compose v2 o posterior y el motor de Docker en ejecución. La primera vez, Docker descarga las imágenes de PostgreSQL con pgvector y de Redis y construye la imagen del servicio de IA.

Ejecutá este comando desde la raíz del repositorio.

```sh
docker compose up
```

En otra terminal, verificá el estado de los servicios, la instalación de pgvector y las respuestas de Redis y FastAPI.

```sh
docker compose ps
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dx vector"'
docker compose exec redis redis-cli ping
curl -fsS http://127.0.0.1:8000/health
```

La consulta devuelve la versión instalada de `vector`, Redis responde `PONG` y el servicio de IA devuelve HTTP 200 con `{"status":"ok"}`. Si todavía figura `health: starting`, esperá unos segundos y volvé a ejecutar `docker compose ps`. Para arrancar en segundo plano y esperar a que los servicios estén saludables, usá `docker compose up -d --wait`.

| Servicio | Dirección desde tu equipo | Configuración predeterminada |
| --- | --- | --- |
| PostgreSQL | `127.0.0.1:15432` | Base `climbapp`, usuario `climbapp`, contraseña de desarrollo `climbapp_dev` |
| Redis | `127.0.0.1:6379` | Sin autenticación en el entorno local |
| Servicio de IA | `127.0.0.1:8000` | Red de Compose separada de PostgreSQL |

### Configuración por entorno

Compose usa los valores de desarrollo de forma predeterminada. Si necesitás personalizarlos, copiá `.env.example` a `.env` y editá la copia. Por ejemplo, si el puerto `15432` está ocupado, cambiá `POSTGRES_PORT` a `25432`. Para Redis, usá `REDIS_PORT`. Git ignora `.env`.

`docker compose down` detiene el entorno y conserva los volúmenes. PostgreSQL aplica `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD` y habilita `vector` al inicializar un volumen vacío. Si cambiás esos valores en un entorno que podés reiniciar desde cero, `docker compose down --volumes` borra los datos locales de ambos servicios y `docker compose up` los inicializa de nuevo.

### Servicio de IA

Ejecutá `docker compose up -d --build --wait ai-service` para levantar el servicio de IA por separado. Podés definir `AI_SERVICE_PORT` para cambiar el puerto publicado y `AI_SERVICE_NAME` para cambiar el título de la API.

Para ejecutar las pruebas con Python 3.12, corré estos comandos desde la raíz del repositorio.

```sh
cd ai-service
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/pytest
```

## Estructura

| Carpeta | Propósito |
| --- | --- |
| `backend/` | Código del núcleo Django |
| `frontend/` | Código de la PWA Vue |
| `ai-service/` | Código del servicio FastAPI |
| `docs/` | Documentación de producto y arquitectura |
| `infra/` | Infraestructura local, incluida la inicialización de pgvector |

`backend/` y `frontend/` quedan preparados para incorporar las aplicaciones. Compose arranca PostgreSQL, Redis y el servicio de IA.
