# ClimbApp

## Entorno local

Necesitás Docker con Compose v2 o posterior y el motor de Docker en ejecución. La primera vez, Docker descarga las imágenes de PostgreSQL con pgvector y Redis, y construye las imágenes del backend y del servicio de IA.

Ejecutá este comando desde la raíz del repositorio. Django y FastAPI publican el puerto `8000` de forma predeterminada. Para levantar ambos, asignale al servicio de IA un puerto libre, como `8001`.

```sh
AI_SERVICE_PORT=8001 docker compose up --build
```

El backend espera a PostgreSQL y Redis y aplica las migraciones pendientes antes de iniciar Django. En otra terminal podés verificar los servicios y consultar el estado de Django y FastAPI.

```sh
docker compose ps
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dx vector"'
docker compose exec redis redis-cli ping
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/schema
curl -fsS http://127.0.0.1:8001/health
```

La consulta devuelve la versión instalada de `vector` y Redis responde `PONG`. `/api/health` devuelve HTTP 200 si PostgreSQL y Redis responden, o HTTP 503 con el estado de cada dependencia si alguna falla. `/api/schema` devuelve el documento OpenAPI 3. El servicio de IA devuelve HTTP 200 con `{"status":"ok"}`.

Si todavía figura `health: starting`, esperá unos segundos y volvé a ejecutar `docker compose ps`. Para arrancar en segundo plano y esperar a que los servicios estén saludables, usá `AI_SERVICE_PORT=8001 docker compose up -d --build --wait`.

| Servicio | Dirección desde tu equipo | Configuración predeterminada |
| --- | --- | --- |
| Django | `127.0.0.1:8000` | Settings de desarrollo |
| PostgreSQL | `127.0.0.1:15432` | Base `climbapp`, usuario `climbapp`, contraseña de desarrollo `climbapp_dev` |
| Redis | `127.0.0.1:6379` | Sin autenticación en el entorno local |
| Servicio de IA | `127.0.0.1:8001` con el comando anterior | Red de Compose separada de PostgreSQL |

### Configuración por entorno

Compose usa los valores de desarrollo de forma predeterminada. Si necesitás personalizarlos, definí las variables en un archivo `.env` en la raíz. `BACKEND_PORT`, `POSTGRES_PORT`, `REDIS_PORT` y `AI_SERVICE_PORT` controlan los puertos publicados en tu equipo. Git ignora `.env`.

`docker compose down` detiene el entorno y conserva los volúmenes. PostgreSQL aplica `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD` y habilita `vector` al inicializar un volumen vacío. Si cambiás esos valores en un entorno que podés reiniciar desde cero, `docker compose down --volumes` borra los datos locales de ambos servicios y `AI_SERVICE_PORT=8001 docker compose up --build` los inicializa de nuevo.

### Servicio de IA

Ejecutá `AI_SERVICE_PORT=8001 docker compose up -d --build --wait ai-service` para levantar el servicio de IA por separado. Podés configurar `AI_SERVICE_NAME` para cambiar el título de la API.

Para ejecutar las pruebas con Python 3.12, corré estos comandos desde la raíz del repositorio.

```sh
cd ai-service
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/pytest
```

## Aplicación frontend

La PWA vive en `frontend/` y se trabaja con Node 20.19 o posterior.

```sh
cd frontend
npm install
npm run dev
```

El servidor de desarrollo queda en `http://127.0.0.1:5173` y muestra el layout responsive con la navegación móvil en español.

| Comando | Qué hace |
| --- | --- |
| `npm run dev` | Levanta el servidor de desarrollo con recarga en caliente |
| `npm run build` | Compila el bundle de producción con el manifest PWA en `dist/` |
| `npm run preview` | Sirve el build de producción |
| `npm run generate:api` | Exporta el esquema OpenAPI de Django a `backend/openapi.json` y genera `src/api/schema.ts` |
| `npm run check:api` | Verifica que `src/api/schema.ts` esté sincronizado con `backend/openapi.json` |
| `npm run typecheck` | Verifica los tipos de TypeScript |
| `npm test` | Corre las pruebas unitarias con Vitest |
| `npm run test:e2e` | Corre las pruebas de humo con Playwright, en móvil y escritorio |

La primera vez que corrés las pruebas de Playwright hay que instalar el navegador:

```sh
npm run test:e2e:install
```

## Backups

Los scripts de backup y restauración de PostgreSQL están en `infra/backup/`. Para correr las pruebas del ciclo completo, que levantan PostgreSQL y la imagen de backup con Docker, ejecutá este comando desde `infra/backup/`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python -m pytest
```

La programación, la retención, el cifrado y el procedimiento de restauración están en [docs/operations/backup.md](docs/operations/backup.md).

## Estructura

| Carpeta | Propósito |
| --- | --- |
| `backend/` | Código del núcleo Django |
| `frontend/` | Código de la PWA Vue |
| `ai-service/` | Código del servicio FastAPI |
| `docs/` | Documentación de producto y arquitectura |
| `infra/` | Infraestructura local, incluida la inicialización de pgvector y los backups |

`backend/apps/` contiene una app Django por contexto del [modelo de dominio](docs/domain-model.md#contextos-y-dependencias-permitidas).
