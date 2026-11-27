#!/usr/bin/env bash
# Prints key=value host facts used by the Python layer (real vs simulated context).
echo "hostname=$(hostname)"
echo "kernel=$(uname -sr)"
echo "cpu_cores=$(nproc 2>/dev/null || echo unknown)"
if command -v free >/dev/null 2>&1; then
  echo "mem_total_mb=$(free -m | awk '/^Mem:/{print $2}')"
  echo "mem_used_mb=$(free -m | awk '/^Mem:/{print $3}')"
fi
echo "load_avg=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || echo n/a)"
echo "disk_root_use=$(df -h / | awk 'NR==2{print $5}')"
