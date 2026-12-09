#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
. "${SCRIPT_DIR}/lib.sh"

usage() {
  cat <<'USAGE'
Uso: scheduler.sh

Genera backups de PostgreSQL de forma periódica según BACKUP_INTERVAL.
El primer backup ocurre cuando termina el primer intervalo.

Variable de entorno relevante:
  BACKUP_INTERVAL  Espera entre backups (por ejemplo 30m, 6h, 1d o 90s).
USAGE
}

main() {
  [ "$#" -eq 0 ] || {
    usage >&2
    die "unknown_argument:${1}"
  }

  trap 'log_event "scheduler.stopped"; exit 0' TERM INT

  local seconds
  while true; do
    seconds="$(interval_seconds "${BACKUP_INTERVAL}")"
    log_event "scheduler.waiting" "interval=${BACKUP_INTERVAL}" "seconds=${seconds}"
    sleep "${seconds}" || exit 0
    log_event "scheduler.started" "interval=${BACKUP_INTERVAL}"
    if ! "${SCRIPT_DIR}/backup.sh"; then
      log_event "backup.failed" "interval=${BACKUP_INTERVAL}"
    fi
  done
}

main "$@"
