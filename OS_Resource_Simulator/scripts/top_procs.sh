#!/usr/bin/env bash
# Usage: top_procs.sh [N]  -> top N processes by CPU (real data to compare with simulation)
N="${1:-5}"
[[ "$N" =~ ^[0-9]+$ ]] || { echo "N must be an integer" >&2; exit 1; }
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -n $((N + 1))
