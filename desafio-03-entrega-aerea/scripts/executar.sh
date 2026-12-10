#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export GZ_PARTITION=entrega03
exec /usr/bin/python3 -m infra.executar "$@"
