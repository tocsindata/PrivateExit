#!/bin/bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
exec bash "$root/gateway.sh" lightsail-proton install "$@"
