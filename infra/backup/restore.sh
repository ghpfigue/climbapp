#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
. "${SCRIPT_DIR}/lib.sh"

RESTORE_WORKDIR=""

cleanup() {
  if [ -n "${RESTORE_WORKDIR}" ] && [ -d "${RESTORE_WORKDIR}" ]; then
    rm -rf "${RESTORE_WORKDIR}"
  fi
}

trap cleanup EXIT

usage() {
  cat <<'USAGE'
Uso: restore.sh [--database NOMBRE] [--force] [--list] [ARCHIVO]

Restaura un backup de ClimbApp en una base de datos vacía.

Opciones:
  --database NOMBRE  Base de datos destino (por defecto, BACKUP_DATABASE).
  --force            Restaura aunque la base de datos destino no esté vacía.
  --list             Lista los backups disponibles en BACKUP_DIR.
  -h, --help         Muestra esta ayuda.

Variables de entorno relevantes (ver config.env.example):
  BACKUP_DIR, BACKUP_DATABASE, BACKUP_AGE_IDENTITY_FILE, BACKUP_PASSPHRASE_FILE,
  BACKUP_PASSPHRASE y las variables estándar de libpq (PGHOST, PGPORT, PGUSER,
  PGPASSWORD, PGDATABASE).
USAGE
}

list_artifacts() {
  local artifact size modified
  while IFS= read -r artifact; do
    [ -n "${artifact}" ] || continue
    size="$(wc -c <"${artifact}" | tr -d ' ')"
    modified="$(date -u -r "${artifact}" +%Y-%m-%dT%H:%M:%SZ)"
    printf '%s\t%s\t%s\n' "$(basename "${artifact}")" "${size}" "${modified}"
  done <<<"$(artifact_files)"
}

database_is_empty() {
  local objects
  objects="$(psql --no-psqlrc --tuples-only --no-align --dbname="$1" --command="
    SELECT
      (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
          AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%'
          AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f'))
    + (SELECT count(*) FROM pg_namespace n
        WHERE n.nspname NOT IN ('public', 'pg_catalog', 'information_schema')
          AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%');")"
  [ "${objects}" = "0" ]
}

main() {
  local database="${BACKUP_DATABASE}" force=false list=false artifact=""
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --database)
        [ "$#" -ge 2 ] || die "missing_value:--database"
        database="$2"
        shift
        ;;
      --force) force=true ;;
      --list) list=true ;;
      -h | --help)
        usage
        exit 0
        ;;
      -*) usage >&2; die "unknown_argument:${1}" ;;
      *) artifact="$1" ;;
    esac
    shift
  done

  if [ "${list}" = true ]; then
    list_artifacts
    exit 0
  fi

  [ -n "${artifact}" ] || {
    usage >&2
    die "missing_artifact"
  }
  [ -f "${artifact}" ] || die "artifact_not_found:${artifact}"

  require_command psql
  require_command gzip
  require_command sha256sum

  if [ -f "${artifact}.sha256" ]; then
    (
      cd "$(dirname "${artifact}")"
      sha256sum --check --status "$(basename "${artifact}").sha256"
    ) || die "checksum_mismatch:${artifact}"
    log_event "restore.checksum_verified" "artifact=$(basename "${artifact}")"
  else
    log_event "restore.checksum_missing" "artifact=$(basename "${artifact}")"
  fi

  local plain
  RESTORE_WORKDIR="$(mktemp -d)"
  plain="${RESTORE_WORKDIR}/dump.sql"

  case "${artifact}" in
    *.age)
      require_command age
      [ -n "${BACKUP_AGE_IDENTITY_FILE}" ] || die "missing_age_identity"
      [ -r "${BACKUP_AGE_IDENTITY_FILE}" ] || die "age_identity_unreadable:${BACKUP_AGE_IDENTITY_FILE}"
      age --decrypt --identity "${BACKUP_AGE_IDENTITY_FILE}" --output "${RESTORE_WORKDIR}/dump.gz" "${artifact}"
      ;;
    *.gpg)
      decrypt_with_gpg "${artifact}" "${RESTORE_WORKDIR}/dump.gz"
      ;;
    *.gz)
      cp "${artifact}" "${RESTORE_WORKDIR}/dump.gz"
      ;;
    *) die "unsupported_artifact:${artifact}" ;;
  esac

  gzip --decompress --stdout "${RESTORE_WORKDIR}/dump.gz" >"${plain}"
  [ -s "${plain}" ] || die "empty_dump:${artifact}"

  if [ "${force}" != true ] && ! database_is_empty "${database}"; then
    die "target_database_not_empty:${database}"
  fi

  log_event "restore.started" "artifact=$(basename "${artifact}")" "database=${database}"
  psql --no-psqlrc --dbname="${database}" --set ON_ERROR_STOP=1 --file="${plain}" >/dev/null \
    || die "restore_failed:${database}"
  log_event "restore.completed" "artifact=$(basename "${artifact}")" "database=${database}"
}

main "$@"
