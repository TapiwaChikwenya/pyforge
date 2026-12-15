#!/usr/bin/env bash
# Dump the hosted Postgres database and optionally upload to S3.
#
# Env:
#   COMPOSE_FILE   default: docker-compose.hosted.yml
#   ENV_FILE       default: .env.hosted
#   BACKUP_DIR     default: /var/backups/pyforge
#   RETAIN_DAYS    default: 14
#   S3_BACKUP_URI  optional, e.g. s3://my-bucket/pyforge/db/
#
# Cron example (installed by Terraform user_data):
#   15 3 * * * root /opt/pyforge/scripts/backup_postgres.sh >>/var/log/pyforge-backup.log 2>&1
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/pyforge}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.hosted.yml}"
ENV_FILE="${ENV_FILE:-.env.hosted}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/pyforge}"
RETAIN_DAYS="${RETAIN_DAYS:-14}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${BACKUP_DIR}/pyforge-${STAMP}.sql.gz"

if ! [[ "${RETAIN_DAYS}" =~ ^[0-9]+$ ]]; then
  echo "RETAIN_DAYS must be a non-negative integer" >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"
cd "$APP_DIR"

tmp="${OUT}.partial"
rm -f "$tmp"
cleanup_partial() {
  rm -f "$tmp"
}
trap cleanup_partial EXIT

echo "[$(date -Is)] starting backup -> $OUT"
# Use the role already set inside the Postgres container. Cron does not
# export .env.hosted, so expanding POSTGRES_USER on the host would dump
# the wrong role. A failed dump must not leave a partial gzip behind.
if ! docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" exec -T db \
  sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' \
  | gzip -c > "$tmp"; then
  echo "[$(date -Is)] pg_dump failed; partial file discarded" >&2
  exit 1
fi

if ! gzip -t "$tmp" || [ ! -s "$tmp" ]; then
  echo "[$(date -Is)] backup gzip check failed" >&2
  exit 1
fi

mv "$tmp" "$OUT"
trap - EXIT
chmod 600 "$OUT"
echo "[$(date -Is)] wrote $(du -h "$OUT" | awk '{print $1}')"

if [ -n "${S3_BACKUP_URI:-}" ]; then
  aws s3 cp "$OUT" "${S3_BACKUP_URI%/}/$(basename "$OUT")"
  echo "[$(date -Is)] uploaded to $S3_BACKUP_URI"
fi

find "$BACKUP_DIR" -name 'pyforge-*.sql.gz' -mtime "+${RETAIN_DAYS}" -delete
echo "[$(date -Is)] prune complete (retain ${RETAIN_DAYS}d)"
