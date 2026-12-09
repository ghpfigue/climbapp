#!/usr/bin/env bash

set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/backups}"
BACKUP_PREFIX="${BACKUP_PREFIX:-climbapp}"
BACKUP_RETENTION_COUNT="${BACKUP_RETENTION_COUNT:-14}"
BACKUP_RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"
BACKUP_COMPRESSION_LEVEL="${BACKUP_COMPRESSION_LEVEL:-6}"
BACKUP_INTERVAL="${BACKUP_INTERVAL:-24h}"
BACKUP_ENCRYPTION="${BACKUP_ENCRYPTION:-none}"
BACKUP_AGE_RECIPIENT="${BACKUP_AGE_RECIPIENT:-}"
BACKUP_AGE_IDENTITY_FILE="${BACKUP_AGE_IDENTITY_FILE:-}"
BACKUP_PASSPHRASE_FILE="${BACKUP_PASSPHRASE_FILE:-}"
BACKUP_PASSPHRASE="${BACKUP_PASSPHRASE:-}"
BACKUP_DATABASE="${BACKUP_DATABASE:-${PGDATABASE:-postgres}}"

SUFFIX_PLAIN=".dump.gz"
SUFFIX_AGE=".dump.gz.age"
SUFFIX_GPG=".dump.gz.gpg"

utc_iso8601() {
  date -u +%Y-%m-%dT%H:%M:%SZ
}

utc_stamp() {
  date -u +%Y%m%dT%H%M%SZ
}

json_escape() {
  printf '%s' "${1:-}" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'
}

event_json() {
  local event="${1:-event}"
  shift || true
  local fields="" pair key value
  for pair in "$@"; do
    key="${pair%%=*}"
    value="${pair#*=}"
    fields="${fields},\"$(json_escape "${key}")\":\"$(json_escape "${value}")\""
  done
  printf '{"timestamp":"%s","service":"climbapp-backup","event":"%s"%s}\n' \
    "$(utc_iso8601)" "$(json_escape "${event}")" "${fields}"
}

log_event() {
  event_json "$@"
}

log_error() {
  event_json "$@" >&2
}

die() {
  log_error "operation.failed" "message=$(json_escape "${1:-unknown_error}")"
  exit "${2:-1}"
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || die "missing_command:${1}"
}

interval_seconds() {
  local value="${1:-}" total=0 number rest unit multiplier
  [ -n "${value}" ] || die "invalid_interval:${value}"
  while [ -n "${value}" ]; do
    case "${value}" in
      [0-9]*) ;;
      *) die "invalid_interval:${value}" ;;
    esac
    number="$(printf '%s' "${value}" | sed 's/[^0-9].*//')"
    rest="$(printf '%s' "${value}" | sed 's/^[0-9]*//')"
    unit="$(printf '%s' "${rest}" | sed 's/[^a-zA-Z].*//')"
    case "${unit}" in
      "" | s) multiplier=1 ;;
      m) multiplier=60 ;;
      h) multiplier=3600 ;;
      d) multiplier=86400 ;;
      *) die "invalid_interval:${value}" ;;
    esac
    total=$((total + number * multiplier))
    value="$(printf '%s' "${rest}" | sed 's/^[a-zA-Z]*//')"
  done
  [ "${total}" -gt 0 ] || die "invalid_interval:${1}"
  printf '%s' "${total}"
}

artifact_files() {
  find "${BACKUP_DIR}" -maxdepth 1 -type f \
    \( -name "${BACKUP_PREFIX}-*${SUFFIX_PLAIN}" \
    -o -name "${BACKUP_PREFIX}-*${SUFFIX_AGE}" \
    -o -name "${BACKUP_PREFIX}-*${SUFFIX_GPG}" \) -print | sort
}

checksum_files() {
  find "${BACKUP_DIR}" -maxdepth 1 -type f -name "${BACKUP_PREFIX}-*.sha256" -print | sort
}

remove_artifact() {
  rm -f -- "${1}"
  rm -f -- "${1}.sha256"
}

prune_artifacts() {
  local artifacts total remove artifact checksum
  artifacts="$(artifact_files)"
  total="$(printf '%s\n' "${artifacts}" | sed '/^$/d' | wc -l | tr -d ' ')"
  if [ "${BACKUP_RETENTION_COUNT}" -gt 0 ] && [ "${total}" -gt "${BACKUP_RETENTION_COUNT}" ]; then
    remove="$(printf '%s\n' "${artifacts}" | sed '/^$/d' | head -n "$((total - BACKUP_RETENTION_COUNT))")"
    while IFS= read -r artifact; do
      [ -n "${artifact}" ] || continue
      remove_artifact "${artifact}"
      log_event "backup.pruned" "artifact=$(basename "${artifact}")" "reason=retention_count"
    done <<<"${remove}"
  fi
  if [ "${BACKUP_RETENTION_DAYS}" -gt 0 ]; then
    remove="$(find "${BACKUP_DIR}" -maxdepth 1 -type f \
      \( -name "${BACKUP_PREFIX}-*${SUFFIX_PLAIN}" \
      -o -name "${BACKUP_PREFIX}-*${SUFFIX_AGE}" \
      -o -name "${BACKUP_PREFIX}-*${SUFFIX_GPG}" \) \
      -mtime "+${BACKUP_RETENTION_DAYS}" -print | sort)"
    while IFS= read -r artifact; do
      [ -n "${artifact}" ] || continue
      remove_artifact "${artifact}"
      log_event "backup.pruned" "artifact=$(basename "${artifact}")" "reason=retention_days"
    done <<<"${remove}"
  fi
  remove="$(checksum_files)"
  while IFS= read -r checksum; do
    [ -n "${checksum}" ] || continue
    [ -f "${checksum%.sha256}" ] || rm -f -- "${checksum}"
  done <<<"${remove}"
}

prepare_passphrase_file() {
  if [ -n "${BACKUP_PASSPHRASE_FILE}" ]; then
    [ -r "${BACKUP_PASSPHRASE_FILE}" ] || die "passphrase_file_unreadable:${BACKUP_PASSPHRASE_FILE}"
    printf '%s' "${BACKUP_PASSPHRASE_FILE}"
    return 0
  fi
  if [ -n "${BACKUP_PASSPHRASE}" ]; then
    local temporary
    temporary="$(mktemp)"
    chmod 600 "${temporary}"
    printf '%s' "${BACKUP_PASSPHRASE}" >"${temporary}"
    printf '%s' "${temporary}"
    return 0
  fi
  die "missing_passphrase"
}

encrypt_with_gpg() {
  local source="$1" target="$2" passphrase_file
  require_command gpg
  passphrase_file="$(prepare_passphrase_file)"
  gpg --batch --yes --quiet --pinentry-mode loopback --passphrase-file "${passphrase_file}" \
    --symmetric --cipher-algo AES256 --output "${target}" "${source}"
}

decrypt_with_gpg() {
  local source="$1" target="$2" passphrase_file
  require_command gpg
  passphrase_file="$(prepare_passphrase_file)"
  gpg --batch --yes --quiet --pinentry-mode loopback --passphrase-file "${passphrase_file}" \
    --decrypt --output "${target}" "${source}"
}
