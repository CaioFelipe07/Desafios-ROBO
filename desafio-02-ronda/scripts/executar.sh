#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export GZ_PARTITION=ronda02
exec /usr/bin/python3 -m infra.executar "$@"
