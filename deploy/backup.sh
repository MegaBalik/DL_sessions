#!/bin/sh
set -eu
umask 077
backup_dir=/var/backups/sessions
install -d -m 0700 "$backup_dir"
backup="$backup_dir/sessions-$(date -u +%Y%m%dT%H%M%SZ).dump"
trap 'rm -f "$backup.partial"' EXIT
runuser -u postgres -- pg_dump --format=custom --no-owner --no-acl sessions > "$backup.partial"
pg_restore --list "$backup.partial" > /dev/null
mv "$backup.partial" "$backup"
find "$backup_dir" -maxdepth 1 -type f -name 'sessions-*.dump' -mtime +30 -delete
printf 'Sessions backup completed: %s\n' "$backup"
