#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f ".env" ]]; then
  echo "Missing .env file in $(pwd)" >&2
  exit 1
fi

set -a
source .env
set +a

echo "Loaded environment from .env"

