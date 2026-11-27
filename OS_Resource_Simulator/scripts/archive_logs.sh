#!/usr/bin/env bash
# Archives logs + outputs into a timestamped tar.gz under outputs/archive/
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/outputs/archive"
STAMP="$(date +%Y%m%d_%H%M%S)"
tar -czf "$ROOT/outputs/archive/run_$STAMP.tar.gz" -C "$ROOT" logs outputs/tables outputs/traces 2>/dev/null
echo "Archive created: outputs/archive/run_$STAMP.tar.gz"
