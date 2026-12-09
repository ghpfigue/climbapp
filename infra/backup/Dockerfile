FROM pgvector/pgvector:pg17

RUN apt-get update \
    && apt-get install -y --no-install-recommends age \
    && rm -rf /var/lib/apt/lists/*

ENV BACKUP_DIR=/backups \
    BACKUP_PREFIX=climbapp \
    BACKUP_INTERVAL=24h \
    BACKUP_RETENTION_COUNT=14 \
    BACKUP_RETENTION_DAYS=30 \
    BACKUP_COMPRESSION_LEVEL=6 \
    BACKUP_ENCRYPTION=none

WORKDIR /opt/climbapp-backup
COPY backup.sh restore.sh scheduler.sh lib.sh ./
RUN chmod 0755 backup.sh restore.sh scheduler.sh lib.sh \
    && mkdir -p /backups

VOLUME ["/backups"]

ENTRYPOINT ["/opt/climbapp-backup/backup.sh"]
