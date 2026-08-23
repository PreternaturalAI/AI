#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DRILL_DIR="${ROOT_DIR}/artifacts/backup-drill"
BACKUP_FILE="${DRILL_DIR}/repo-backup.tgz"
RESTORE_DIR="${DRILL_DIR}/restore"
CHECKSUM_FILE="${DRILL_DIR}/repo-backup.sha256"

mkdir -p "${DRILL_DIR}"
rm -rf "${RESTORE_DIR}"
mkdir -p "${RESTORE_DIR}"

printf 'Creating backup archive...\n'
tar --exclude='.git' --exclude='artifacts' -czf "${BACKUP_FILE}" -C "${ROOT_DIR}" .
sha256sum "${BACKUP_FILE}" > "${CHECKSUM_FILE}"
sha256sum -c "${CHECKSUM_FILE}" >/dev/null

printf 'Restoring backup archive...\n'
tar -xzf "${BACKUP_FILE}" -C "${RESTORE_DIR}"

source_count="0"
restored_count="0"

if [[ -d "${ROOT_DIR}/Sources" ]]; then
  source_count="$(find "${ROOT_DIR}/Sources" -type f | wc -l | tr -d ' ')"
fi

if [[ -d "${RESTORE_DIR}/Sources" ]]; then
  restored_count="$(find "${RESTORE_DIR}/Sources" -type f | wc -l | tr -d ' ')"
fi

if [[ "${source_count}" -ne "${restored_count}" ]]; then
  echo "Backup/restore validation failed: source file count mismatch (${source_count} != ${restored_count})" >&2
  exit 1
fi

printf 'Backup/restore drill succeeded.\n'
printf 'Archive: %s\n' "${BACKUP_FILE}"
printf 'Sources file count: %s\n' "${source_count}"
