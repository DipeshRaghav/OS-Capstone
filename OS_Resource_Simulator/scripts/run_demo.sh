#!/usr/bin/env bash
# Non-interactive end-to-end demo: runs all modules and writes outputs/
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p outputs/traces logs
python3 main.py --demo | tee outputs/traces/demo_run.txt
