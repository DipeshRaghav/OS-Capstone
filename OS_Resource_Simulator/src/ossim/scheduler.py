"""Module 1 - CPU process scheduling (FCFS, SJF, SRTF, Priority, Round Robin)."""
import csv
from dataclasses import dataclass, field
from typing import List

from .utils import ValidationError, log, to_int


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0
    remaining: int = field(default=0, repr=False)
    start: int = -1
    finish: int = 0

    def __post_init__(self):
        self.remaining = self.burst

    @property
    def turnaround(self):
        return self.finish - self.arrival

    @property
    def waiting(self):
        return self.turnaround - self.burst

    @property
    def response(self):
        return self.start - self.arrival


def load_processes(path) -> List[Process]:
    """Load processes from CSV with header pid,arrival,burst,priority."""
    procs, seen = [], set()
    try:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            need = {"pid", "arrival", "burst"}
            if not reader.fieldnames or not need.issubset(set(reader.fieldnames)):
                raise ValidationError(f"CSV must contain columns {sorted(need)} (+ optional priority)")
            for i, row in enumerate(reader, start=2):
                pid = (row["pid"] or "").strip()
                if not pid:
                    raise ValidationError(f"line {i}: empty pid")
                if pid in seen:
                    raise ValidationError(f"line {i}: duplicate pid {pid}")
                seen.add(pid)
                arr = to_int(row["arrival"], f"arrival({pid})", 0)
                bur = to_int(row["burst"], f"burst({pid})", 1)
                pri = to_int(row.get("priority") or 0, f"priority({pid})", 0)
                procs.append(Process(pid, arr, bur, pri))
    except FileNotFoundError:
        log.error("Process file not found: %s", path)
        raise ValidationError(f"file not found: {path}")
    if not procs:
        raise ValidationError("no processes found in file")
    log.info("Loaded %d processes from %s", len(procs), path)
    return procs


def _clone(procs):
    return [Process(p.pid, p.arrival, p.burst, p.priority) for p in procs]


def _result(name, procs, gantt, quantum=None):
    n = len(procs)
    total_time = max(p.finish for p in procs) - min(p.arrival for p in procs)
    busy = sum(p.burst for p in procs)
    return {
        "algorithm": name,
        "quantum": quantum,
        "gantt": gantt,
        "processes": procs,
        "avg_waiting": sum(p.waiting for p in procs) / n,
        "avg_turnaround": sum(p.turnaround for p in procs) / n,
        "avg_response": sum(p.response for p in procs) / n,
        "cpu_util": 100.0 * busy / (max(p.finish for p in procs)) if procs else 0,
        "throughput": n / total_time if total_time else 0,
    }


def _append(gantt, pid, s, e):
    if gantt and gantt[-1][0] == pid and gantt[-1][2] == s:
        gantt[-1] = (pid, gantt[-1][1], e)
    else:
        gantt.append((pid, s, e))


def _nonpreemptive(procs, key, name):
    procs = _clone(procs)
    t, done, gantt = 0, 0, []
    while done < len(procs):
        ready = [p for p in procs if p.arrival <= t and p.remaining > 0]
        if not ready:
            nxt = min(p.arrival for p in procs if p.remaining > 0)
            _append(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        p = min(ready, key=key)
        p.start = t
        t += p.burst
        p.remaining = 0
        p.finish = t
        _append(gantt, p.pid, p.start, t)
        done += 1
    return _result(name, procs, gantt)


def fcfs(procs):
    return _nonpreemptive(procs, lambda p: (p.arrival, p.pid), "FCFS")


def sjf(procs):
    return _nonpreemptive(procs, lambda p: (p.burst, p.arrival, p.pid), "SJF")


def priority_np(procs):
    return _nonpreemptive(procs, lambda p: (p.priority, p.arrival, p.pid), "Priority")


def srtf(procs):
    procs = _clone(procs)
    t, done, gantt = 0, 0, []
    while done < len(procs):
        ready = [p for p in procs if p.arrival <= t and p.remaining > 0]
        if not ready:
            nxt = min(p.arrival for p in procs if p.remaining > 0)
            _append(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        p = min(ready, key=lambda x: (x.remaining, x.arrival, x.pid))
        if p.start < 0:
            p.start = t
        _append(gantt, p.pid, t, t + 1)
        p.remaining -= 1
        t += 1
        if p.remaining == 0:
            p.finish = t
            done += 1
    return _result("SRTF", procs, gantt)


def round_robin(procs, quantum=3):
    quantum = to_int(quantum, "time quantum", 1, 1000)
    procs = _clone(procs)
    procs.sort(key=lambda p: (p.arrival, p.pid))
    t, gantt, queue, i, done = 0, [], [], 0, 0
    n = len(procs)
    while done < n:
        while i < n and procs[i].arrival <= t:
            queue.append(procs[i]); i += 1
        if not queue:
            nxt = procs[i].arrival
            _append(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        p = queue.pop(0)
        if p.start < 0:
            p.start = t
        run = min(quantum, p.remaining)
        _append(gantt, p.pid, t, t + run)
        t += run
        p.remaining -= run
        while i < n and procs[i].arrival <= t:
            queue.append(procs[i]); i += 1
        if p.remaining > 0:
            queue.append(p)
        else:
            p.finish = t
            done += 1
    return _result(f"RR(q={quantum})", procs, gantt, quantum)


ALGORITHMS = {
    "FCFS": fcfs, "SJF": sjf, "SRTF": srtf, "PRIORITY": priority_np,
}


def run_all(procs, quantum=3):
    """Run every algorithm on the same dataset; returns list of results."""
    res = [fcfs(procs), sjf(procs), srtf(procs), priority_np(procs), round_robin(procs, quantum)]
    log.info("Scheduler comparison done for %d processes (q=%s)", len(procs), quantum)
    return res


def gantt_text(result):
    """ASCII Gantt chart."""
    g = result["gantt"]
    bar = "|" + "|".join(f" {pid} ".center(max(len(pid) + 2, (e - s) * 2)) for pid, s, e in g) + "|"
    marks, pos = "", 0
    for pid, s, e in g:
        cell = max(len(pid) + 2, (e - s) * 2)
        marks += str(s).ljust(cell + 1)
    marks += str(g[-1][2])
    return bar + "\n" + marks
