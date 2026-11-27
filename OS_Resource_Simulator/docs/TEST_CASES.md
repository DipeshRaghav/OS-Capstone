# Test Cases (39 automated — all PASS, see outputs/traces/test_run.txt)

| ID | Module | Type | Description | Expected |
|---|---|---|---|---|
| TC01 | Scheduler | Valid | FCFS on sample data | avg wait = 13.17, ends t=34 |
| TC02 | Scheduler | Valid | SJF vs FCFS | SJF wait < FCFS wait |
| TC03 | Scheduler | Valid | Best algorithm | SRTF lowest wait |
| TC04 | Scheduler | Valid | RR conserves CPU time | executed = sum bursts |
| TC05 | Scheduler | Boundary | Idle gap between arrivals | IDLE slot in Gantt |
| TC06 | Scheduler | Boundary | Single process | wait = 0 |
| TC07 | Scheduler | Boundary | Quantum > all bursts | RR = FCFS |
| TC08 | Scheduler | Invalid | Quantum 0, -1, "x" | ValidationError |
| TC09 | Scheduler | Invalid | Non-numeric burst in CSV | ValidationError |
| TC10 | Scheduler | Invalid | Missing file | ValidationError |
| TC11 | Scheduler | Invalid | Duplicate PID / burst 0 | ValidationError |
| TC12 | Memory | Valid | 3-frame fault counts | FIFO 15, LRU 12, OPT 9 |
| TC13 | Memory | Valid | OPT lower bound, 1–7 frames | OPT ≤ LRU, FIFO |
| TC14 | Memory | Valid | Belady's anomaly string | faults(4) > faults(3) |
| TC15 | Memory | Boundary | 1 frame | every change faults |
| TC16 | Memory | Boundary | frames ≥ unique pages | faults = unique pages |
| TC17 | Memory | Valid | hits + faults | = reference length |
| TC18 | Memory | Invalid | frames 0/-2/abc/65, bad refs, empty | ValidationError |
| TC19 | Memory | Valid | First vs Best fit | 1 vs 0 unallocated |
| TC20 | Memory | Invalid | Unknown strategy / missing file | ValidationError |
| TC21 | Deadlock | Valid | Safe state | P1,P3,P4,P0,P2 |
| TC22 | Deadlock | Valid | P1 requests (1,0,2) | GRANTED |
| TC23 | Deadlock | Valid | P4 requests (3,3,0) | DENIED unsafe |
| TC24 | Deadlock | Invalid | Request > max claim | DENIED |
| TC25 | Deadlock | Boundary | Request > available | WAIT |
| TC26 | Deadlock | Valid | Unsafe state | not safe, empty seq |
| TC27 | Deadlock | Valid | Detection | P1–P4 deadlocked |
| TC28 | Deadlock | Boundary | Enough free resources | no deadlock |
| TC29 | Deadlock | Invalid | Alloc > max, dimension, negative, bad pid/length | ValidationError |
| TC30–32 | Storage | Valid | Head movement FCFS 640, SSTF 236, SCAN 331, LOOK 299, C-SCAN 382 | match |
| TC33 | Storage | Valid | LOOK ≤ SCAN | true |
| TC34 | Storage | Valid | Every request served | true |
| TC35 | Storage | Boundary | Head at 0 / edge | correct movement |
| TC36 | Storage | Invalid | Empty, out-of-range, non-numeric, bad direction | ValidationError |
| TC37 | Bash | Valid | sysinfo.sh | rc 0, kernel key |
| TC38 | Bash | Valid/Invalid | top_procs.sh 3 / "abc" | 4 lines / rc≠0 |
| TC39 | Bash | Invalid | Missing script | rc 2, no crash |
