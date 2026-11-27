#!/usr/bin/env bash
# Runs the full unit-test suite and stores the trace in outputs/traces/test_run.txt
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p outputs/traces
python3 -m unittest discover -s tests -v 2>&1 | tee outputs/traces/test_run.txt
exit "${PIPESTATUS[0]}"
