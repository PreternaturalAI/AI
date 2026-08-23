#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DRILL_DIR="${ROOT_DIR}/artifacts/backup-drill"
BACKUP_FILE="${DRILL_DIR}/repo-backup.tgz"
RESTORE_DIR="${DRILL_DIR}/restore"

mkdir -p "${DRILL_DIR}"
rm -rf "${RESTORE_DIR}"
mkdir -p "${RESTORE_DIR}"

printf 'Creating backup archive...\n'
tar --exclude='.git' --exclude='artifacts' -czf "${BACKUP_FILE}" -C "${ROOT_DIR}" .

printf 'Restoring backup archive...\n'
tar -xzf "${BACKUP_FILE}" -C "${RESTORE_DIR}"

source_count="$(find "${ROOT_DIR}/Sources" -type f | wc -l | tr -d ' ')"
restored_count="$(find "${RESTORE_DIR}/Sources" -type f | wc -l | tr -d ' ')"

if [[ "${source_count}" -ne "${restored_count}" ]]; then
  echo "Backup/restore validation failed: source file count mismatch (${source_count} != ${restored_count})" >&2
  exit 1
fi

printf 'Backup/restore drill succeeded.\n'
printf 'Archive: %s\n' "${BACKUP_FILE}"
printf 'Sources file count: %s\n' "${source_count}"
