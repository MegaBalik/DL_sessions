#!/bin/sh
set -eu
if [ "${RENEWED_LINEAGE:-}" = /etc/letsencrypt/live/sessions.rb-now.cz ]; then
    /usr/sbin/nginx -t
    /usr/bin/systemctl reload nginx
fi
