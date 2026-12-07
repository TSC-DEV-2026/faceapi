#!/bin/sh
set -eu

if [ -z "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL ausente" >&2
  exit 1
fi

rest=${DATABASE_URL#*://}
hostpart=${rest##*@}
endpoint=${hostpart%%/*}
host=${endpoint%%:*}
port=${endpoint#*:}

if [ "$port" = "$endpoint" ]; then
  port=5432
fi

case "$host" in
  ''|*[!A-Za-z0-9.-]*)
    echo "host do banco invalido" >&2
    exit 1
    ;;
esac

case "$port" in
  ''|*[!0-9]*)
    echo "porta do banco invalida" >&2
    exit 1
    ;;
esac

exec socat TCP-LISTEN:5432,bind=0.0.0.0,fork,reuseaddr "TCP:${host}:${port}"
