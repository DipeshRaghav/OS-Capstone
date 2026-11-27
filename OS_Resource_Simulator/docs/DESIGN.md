# Phase 1 – System Design and Planning

## Problem statement
Operating-system resource-management algorithms are hard to compare by theory alone. This project
builds one tool that simulates them on shared input files and reports comparable metrics.

## Architecture
```
            +------------------ main.py (menu / --demo) ------------------+
            |                                                              |
   scheduler.py   memory.py   deadlock.py   storage.py        bash_bridge.py --> scripts/*.sh
            \         |           |            /                    |
             +------------- reporting.py --------------+     (sysinfo, ps, archive)
                              |                    utils.py (validation + logging)
              outputs/{tables,charts,traces}   logs/activity.log
```

## Workflow
1. Load + validate input file → 2. run algorithm(s) on **cloned** data → 3. build result dict →
4. reporting (table/CSV/chart/trace) → 5. log activity → 6. Bash archive of outputs.

## Data structures
| Module | Structure |
|---|---|
| Scheduler | `Process` dataclass; ready list; Gantt list of `(pid,start,end)`; RR queue (list) |
| Memory | frame list (FIFO order / LRU order), trace list `(ref, frames, fault)`, free-block list |
| Deadlock | Allocation, Max, Need matrices (list of lists), Work vector, Finish flags |
| Storage | request list, sorted lo/hi partitions, service-order list |

## Input / output flow
CSV/JSON/TXT in `data/` → validated Python objects → result dictionaries → `.txt/.csv` tables,
`.png` charts, console traces, log lines.

## Implementation plan
Week 1 design & data formats · Week 2 four modules · Week 3 reporting + Bash layer ·
Week 4 tests, validation, logging · Week 5 report, screenshots, demo.
