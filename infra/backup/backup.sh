#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
. "${SCRIPT_DIR}/lib.sh"

usage() {
  cat <<'USAGE'
Uso: backup.sh [--prune-only]

Genera un backup comprimido de PostgreSQL, opcionalmente cifrado, con checksum
y aplica la retención configurada.

Opciones:
  --prune-only  Solo aplica la retención, sin generar un backup nuevo.
  -h, --help    Muestra esta ayuda.

Variables de entorno relevantes (ver config.env.example):
  BACKUP_DIR, BACKUP_PREFIX, BACKUP_DATABASE, BACKUP_COMPRESSION_LEVEL,
  BACKUP_RETENTION_COUNT, BACKUP_RETENTION_DAYS, BACKUP_ENCRYPTION,
  BACKUP_AGE_RECIPIENT, BACKUP_AGE_IDENTITY_FILE, BACKUP_PASSPHRASE_FILE,
  BACKUP_PASSPHRASE y las variables estándar de libpq (PGHOST, PGPORT,
  PGUSER, PGPASSWORD, PGDATABASE).
USAGE
}

main() {
  local prune_only=false
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --prune-only) prune_only=true ;;
      -h | --help)
        usage
        exit 0
        ;;
      *) usage >&2; die "unknown_argument:${1}" ;;
    esac
    shift
  done

  require_command pg_dump
  require_command gzip
  require_command sha256sum

  mkdir -p "${BACKUP_DIR}"
  [ -w "${BACKUP_DIR}" ] || die "backup_dir_not_writable:${BACKUP_DIR}"

  if [ "${prune_only}" = true ]; then
    prune_artifacts
    log_event "backup.pruned" "reason=manual" "retention_count=${BACKUP_RETENTION_COUNT}" \
      "retention_days=${BACKUP_RETENTION_DAYS}"
    exit 0
  fi

  local started finished duration stamp base plain artifact bytes
  started="$(date +%s)"
  stamp="$(utc_stamp)"
  base="${BACKUP_PREFIX}-${stamp}-${BACKUP_DATABASE}"
  plain="${BACKUP_DIR}/${base}${SUFFIX_PLAIN}"
  artifact="${plain}"

  log_event "backup.started" "database=${BACKUP_DATABASE}" "encryption=${BACKUP_ENCRYPTION}" \
    "compression_level=${BACKUP_COMPRESSION_LEVEL}"

  pg_dump --format=plain --no-owner --no-privileges --dbname="${BACKUP_DATABASE}" \
    | gzip "-${BACKUP_COMPRESSION_LEVEL}" >"${plain}"
  [ -s "${plain}" ] || die "empty_dump:${BACKUP_DATABASE}"

  case "${BACKUP_ENCRYPTION}" in
    none) ;;
    age)
      [ -n "${BACKUP_AGE_RECIPIENT}" ] || die "missing_age_recipient"
      require_command age
      artifact="${BACKUP_DIR}/${base}${SUFFIX_AGE}"
      age --encrypt --recipient "${BACKUP_AGE_RECIPIENT}" --output "${artifact}" "${plain}"
      rm -f -- "${plain}"
      ;;
    gpg)
      require_command gpg
      artifact="${BACKUP_DIR}/${base}${SUFFIX_GPG}"
      encrypt_with_gpg "${plain}" "${artifact}"
      rm -f -- "${plain}"
      ;;
    *) die "unknown_encryption:${BACKUP_ENCRYPTION}" ;;
  esac

  [ -s "${artifact}" ] || die "empty_artifact:${artifact}"
  (
    cd "${BACKUP_DIR}"
    sha256sum "$(basename "${artifact}")" >"$(basename "${artifact}").sha256"
  )

  prune_artifacts

  bytes="$(wc -c <"${artifact}" | tr -d ' ')"
  finished="$(date +%s)"
  duration=$((finished - started))
  log_event "backup.completed" "artifact=$(basename "${artifact}")" "bytes=${bytes}" \
    "duration_seconds=${duration}" "retention_count=${BACKUP_RETENTION_COUNT}" \
    "retention_days=${BACKUP_RETENTION_DAYS}"
}

main "$@"
