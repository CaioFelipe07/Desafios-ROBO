#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export GZ_PARTITION=entrega03
if [[ "${1:-}" == --servidor ]]; then
  shift
  exec gz sim -s -r -v 2 "${1:-mundos/treino.sdf}"
fi
exec gz sim -r -v 3 "${1:-mundos/treino.sdf}"
