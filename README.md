# OS Resource Management Simulator (Python + Bash) — Capstone

An **integrated** application that simulates the major resource-management functions of an
operating system and produces analytical tables, charts and logs.

| Module | Python file | Algorithms |
|---|---|---|
| Process scheduling | `src/ossim/scheduler.py` | FCFS, SJF, SRTF, Priority, Round Robin |
| Memory management | `src/ossim/memory.py` | FIFO / LRU / Optimal paging, First/Best/Worst-fit, Belady's anomaly |
| Deadlock handling | `src/ossim/deadlock.py` | Banker's safety + resource-request, deadlock detection |
| Storage (disk) | `src/ossim/storage.py` | FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK |
| Reporting | `src/ossim/reporting.py` | text/CSV tables, matplotlib charts, Gantt charts, traces |
| Bash integration | `src/ossim/bash_bridge.py` + `scripts/*.sh` | host snapshot, top processes, archiving, launcher, test runner |

## Requirements
* Linux/macOS/WSL, **Python 3.8+**, **Bash 4+**
* `pip install -r requirements.txt` (only `matplotlib`)

## Execution steps
```bash
cd OS_Resource_Simulator
pip install -r requirements.txt
chmod +x run.sh scripts/*.sh

./run.sh            # interactive menu
./run.sh demo       # full automatic demo (all 5 modules, writes outputs/)
./run.sh test       # 39 unit tests (valid / invalid / boundary)
./run.sh clean      # remove generated files
python3 scripts/make_screenshots.py   # re-render screenshots from traces
```

## Menu flow
```
1 CPU Scheduling   2 Memory Management   3 Deadlock Handling   4 Disk Scheduling
5 Bash System Snapshot   6 Run FULL demo   7 Archive logs/outputs (Bash)   0 Exit
```
Pressing Enter at a prompt uses the sample dataset shown in `[brackets]`.

## Project layout
```
main.py                 entry point (menu + --demo)
run.sh                  Bash launcher (menu|demo|test|clean)
src/ossim/              Python package (modules above + utils.py logging/validation)
scripts/                sysinfo.sh, top_procs.sh, archive_logs.sh, run_tests.sh, run_demo.sh, make_screenshots.py
data/                   sample inputs (valid + deliberately invalid files)
tests/                  unit tests TC01-TC39
outputs/traces|charts|tables   generated evidence
logs/activity.log       activity & error log
screenshots/            terminal screenshots
docs/                   Report.docx, TEST_CASES.md, DESIGN.md
```

## Input formats
* `processes.csv` — `pid,arrival,burst,priority` (lower priority number = higher priority)
* `page_refs.txt` — space/comma separated page numbers
* `partitions.json` — `{"blocks":[...], "requests":[...]}`
* `banker.json` — `allocation`, `max`, `available`
* `deadlock_detect.json` — `allocation`, `request`, `available`
* `disk.json` — `requests`, `head`, `cylinders`, `direction`

## Error handling & logging
Every input is validated (`utils.to_int`, per-module validators) and raises `ValidationError`
with a clear message; the menu catches it and continues. All activity, warnings and errors are
written to `logs/activity.log`. Bash failures never crash Python (`run_script` returns an rc).

## Sample results (default data)
* Scheduling avg waiting: FCFS 13.17, SJF 10.00, **SRTF 8.50**, Priority 12.67, RR(q=3) 17.83
* Page faults (3 frames, 20 refs): FIFO 15, LRU 12, **OPT 9**
* Banker's: SAFE, sequence P1→P3→P4→P0→P2
* Disk head movement: FCFS 640, **SSTF 236**, SCAN 331, C-SCAN 382, LOOK 299, C-LOOK 322

## Originality
All algorithms and the integration layer were implemented from scratch for this project
(no scheduling/OS-simulation libraries). Only `matplotlib` is used, for charts.
