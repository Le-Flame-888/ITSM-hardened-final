#!/bin/sh
set -eu
mkdir -p /tls
if [ ! -f /tls/server.key ] && [ ! -f /tls/server.crt ]; then
    umask 077
    openssl req -x509 -newkey rsa:3072 -nodes -days 365 \
        -subj '/CN=postgres' -addext 'subjectAltName=DNS:postgres' \
        -keyout /tls/server.key -out /tls/server.crt
fi
chown postgres:postgres /tls/server.key /tls/server.crt
chmod 600 /tls/server.key
chmod 644 /tls/server.crt
exec /usr/local/bin/docker-entrypoint.sh "$@"
