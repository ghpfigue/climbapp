# Backups y restauración de PostgreSQL

ClimbApp genera copias de seguridad de la base de datos PostgreSQL de forma programada, las cifra cuando corresponde, descarta las que superan la ventana de retención y ofrece un procedimiento de restauración verificado por pruebas automatizadas.

Los scripts viven en `infra/backup/`:

| Archivo | Función |
| --- | --- |
| `backup.sh` | Genera una copia comprimida, calcula su checksum, aplica el cifrado y ejecuta la retención. |
| `restore.sh` | Restaura una copia en una base de datos vacía, previa verificación del checksum. |
| `scheduler.sh` | Repite el backup cada `BACKUP_INTERVAL`. |
| `lib.sh` | Configuración por entorno, logs JSON y utilidades compartidas. |
| `Dockerfile` | Imagen con `pg_dump`, `gzip` y `age` para ejecutar los scripts en un contenedor. |
| `systemd/` | Unidad de servicio y temporizador para un host Linux. |
| `tests/` | Pruebas automatizadas del ciclo completo. |

## Programación

El backup se dispara de dos maneras equivalentes. Elegí una según cómo se despliegue PostgreSQL.

**En un host Linux, con systemd.** Copiá `backup.sh`, `restore.sh`, `scheduler.sh` y `lib.sh` a `/opt/climbapp-backup/` y activá las unidades de `systemd/`:

```sh
sudo cp infra/backup/{backup.sh,restore.sh,scheduler.sh,lib.sh} /opt/climbapp-backup/
sudo cp infra/backup/systemd/climbapp-backup.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now climbapp-backup.timer
```

El temporizador dispara el backup todos los días a las 02:00, hora local del servidor, con un desfasaje aleatorio de hasta 15 minutos y `Persistent=true`, de modo que una copia perdida por una máquina apagada se genera al volver a encenderla. El servicio corre como el usuario `postgres`, lee `/etc/climbapp/backup.env` si existe y usa `/var/backups/climbapp` como directorio predeterminado.

**Como contenedor.** La imagen ejecuta `backup.sh` por defecto y `scheduler.sh` si se sobreescribe el entrypoint:

```sh
docker build -t climbapp-backup:latest infra/backup

docker run --detach --name climbapp-backup \
  --env-file /etc/climbapp/backup.env \
  --volume /var/backups/climbapp:/backups \
  --entrypoint /opt/climbapp-backup/scheduler.sh \
  climbapp-backup:latest
```

El planificador espera el intervalo completo antes de la primera copia y continúa en ese ciclo. `BACKUP_INTERVAL` acepta segundos, minutos, horas y días, por ejemplo `90s`, `30m`, `6h` o `1d`, y admite valores compuestos como `1h30m`.

**Con Docker Compose.** El servicio `backup` del `compose.yaml` está bajo el perfil `backups`, así que no arranca junto con el resto del entorno. Para habilitarlo:

```sh
docker compose --profile backups up -d --build backup
```

Las copias quedan en el volumen `backups` y la configuración sale de las variables `BACKUP_*` del archivo `.env` de la raíz. Para generar una copia en el momento, sin esperar el intervalo:

```sh
docker compose --profile backups run --rm --entrypoint /opt/climbapp-backup/backup.sh backup
```

En todos los casos conviene vigilar la salida: cada ejecución emite un evento JSON por línea con `backup.started`, `backup.completed`, `backup.pruned` o `backup.failed`. Los eventos de progreso van a la salida estándar y los errores a la salida de error.

## Retención

Cada copia se descarta cuando supera cualquiera de los dos límites configurados:

| Variable | Predeterminado | Efecto |
| --- | --- | --- |
| `BACKUP_RETENTION_COUNT` | `14` | Conserva como máximo esta cantidad de copias y elimina las más antiguas. |
| `BACKUP_RETENTION_DAYS` | `30` | Elimina las copias con más de esta cantidad de días de antigüedad. |

El valor `0` desactiva el límite correspondiente. Los dos se aplican en cada backup, así que la ventana real es la más restrictiva de las dos. La eliminación del artefacto arrastra su archivo `.sha256`, y los checksums que quedan sin artefacto también se limpian.

Para reaplicar la retención sin generar una copia nueva:

```sh
BACKUP_DIR=/var/backups/climbapp ./backup.sh --prune-only
```

El borrado de cuenta se aplica a la base activa al confirmar la contraseña. Los datos pueden seguir en las copias tomadas antes de completar el borrado hasta que se elimine la última copia que los contiene. Con la configuración predeterminada y una copia diaria exitosa, esa copia se elimina a más tardar al completarse la decimocuarta copia posterior al borrado, normalmente dentro de 14 días.

La política de privacidad propuesta fija un máximo de 35 días desde la creación de cada copia. El límite técnico predeterminado por edad (`30`) se aplica en cada limpieza y cuenta días completos, por lo que una copia pasa a ser elegible al cumplir 31 días. Si se interrumpe la ejecución programada o cambian los límites, verificá el vencimiento de las copias y ejecutá la limpieza antes de alcanzar los 35 días. Aplicá el mismo plazo a cualquier copia trasladada a otro almacenamiento.

Al restaurar una copia pueden reaparecer registros de cuentas borradas. La [política de seguridad y privacidad](../security-privacy.md#borrado) exige conservar un registro mínimo de bajas y reaplicarlas antes de volver a habilitar el acceso. El registro y la reaplicación siguen pendientes de implementación y prueba. Mantené la base restaurada fuera de servicio hasta poder identificar y reaplicar las bajas que afecten a esa copia.

## Cifrado

`BACKUP_ENCRYPTION` admite tres valores:

| Valor | Uso | Variables |
| --- | --- | --- |
| `none` | Copia en claro, solo comprimida. Es el predeterminado. | — |
| `age` | Cifrado con una clave pública de `age`. | `BACKUP_AGE_RECIPIENT` al respaldar, `BACKUP_AGE_IDENTITY_FILE` al restaurar. |
| `gpg` | Cifrado simétrico con GPG y AES256. | `BACKUP_PASSPHRASE_FILE` o `BACKUP_PASSPHRASE`. |

La contraseña de PostgreSQL, la frase de paso y la clave privada de `age` no van en el repositorio. Guardalas en un archivo de entorno legible solo por el usuario del servicio:

```sh
sudo install -m 0600 -o postgres -g postgres /dev/null /etc/climbapp/backup.env
sudo tee /etc/climbapp/backup.env >/dev/null <<'EOF'
PGHOST=127.0.0.1
PGPORT=5432
PGUSER=climbapp
PGPASSWORD=...
BACKUP_DATABASE=climbapp
BACKUP_DIR=/var/backups/climbapp
BACKUP_RETENTION_COUNT=14
BACKUP_RETENTION_DAYS=30
BACKUP_ENCRYPTION=age
BACKUP_AGE_RECIPIENT=age1...
EOF
```

Para `age`, generá el par de claves fuera del servidor y guardá la clave privada en un lugar seguro:

```sh
age-keygen -o /ruta/segura/clave.txt
```

La clave pública es la que se usa para cifrar y la privada la que descifra, de modo que una copia robada sin la clave privada no sirve para recuperar los datos.

## Restauración

Las copias se nombran `climbapp-<sello UTC>-<base de datos>.dump.gz`, con los sufijos `.age` o `.gpg` cuando van cifradas. Cada una tiene un checksum `.sha256` que permite detectar corrupción.

Para ver las copias disponibles:

```sh
BACKUP_DIR=/var/backups/climbapp ./restore.sh --list
```

El procedimiento de restauración es el siguiente:

1. Crear una base de datos vacía para la restauración. `restore.sh` no crea la base: es una decisión deliberada para no tocar por error la base en producción.

   ```sql
   CREATE DATABASE climbapp_restaurada;
   ```

2. Ejecutar la restauración sobre esa base.

   ```sh
   BACKUP_DIR=/var/backups/climbapp \
   BACKUP_AGE_IDENTITY_FILE=/ruta/segura/clave.txt \
   ./restore.sh --database climbapp_restaurada /var/backups/climbapp/climbapp-20261209T020000Z-climbapp.dump.gz.age
   ```

3. Verificar el resultado.

   ```sql
   SELECT count(*) FROM demo;
   ```

El script verifica el checksum antes de tocar nada y aborta con `checksum_mismatch` si el archivo está alterado. Después descifra la copia según el sufijo, la descomprime y la aplica con `psql --set ON_ERROR_STOP=1`. Si la base de datos destino tiene tablas, vistas, secuencias, tablas foráneas o esquemas distintos de `public`, se niega a restaurar y termina con `target_database_not_empty`. La opción `--force` omite esa protección y solo debe usarse de forma deliberada.

Con Docker Compose, el mismo script corre contra el volumen de copias del entorno:

```sh
docker compose --profile backups run --rm \
  --entrypoint /opt/climbapp-backup/restore.sh \
  backup --database climbapp_restaurada /backups/climbapp-20261209T020000Z-climbapp.dump.gz
```

Antes de devolver el servicio a producción, aplicá las bajas pendientes según la sección de retención. Luego detené el backend, cambiá la base de datos destino a la restaurada, reiniciá el backend y repetí la verificación.

## Verificación automatizada

Las pruebas del ciclo completo están en `infra/backup/tests/` y necesitan Docker para levantar PostgreSQL y la imagen de backup. Desde `infra/backup/`:

```sh
pytest
```

Cubren la generación de la copia comprimida con su checksum, la restauración de los datos en una base vacía, el rechazo de la restauración en una base con datos, el cifrado con `age` y su restauración, la programación con aplicación de la retención, el rechazo de un archivo corrupto y la comprobación de que la compresión reduce el tamaño del volcado.
