#!/usr/bin/env bash
# OS Resource Simulator launcher.
#   ./run.sh          interactive menu
#   ./run.sh demo     full automatic demo
#   ./run.sh test     unit tests
#   ./run.sh clean    remove generated outputs/logs
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
python3 - <<'PY' || { echo "Install dependency: pip install -r requirements.txt"; exit 1; }
import matplotlib
PY
chmod +x scripts/*.sh

case "${1:-menu}" in
  menu)  python3 main.py ;;
  demo)  bash scripts/run_demo.sh ;;
  test)  bash scripts/run_tests.sh ;;
  clean) rm -rf outputs/charts/* outputs/tables/* outputs/traces/* outputs/archive logs/*.log; echo "Cleaned." ;;
  *)     echo "Usage: $0 [menu|demo|test|clean]"; exit 1 ;;
esac
