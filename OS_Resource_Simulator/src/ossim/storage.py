"""Module 4 - Disk scheduling (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK)."""
import json
from .utils import ValidationError, log, to_int


def load_disk(path):
    try:
        with open(path) as f:
            d = json.load(f)
    except FileNotFoundError:
        raise ValidationError(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise ValidationError(f"invalid JSON: {e}")
    return validate(d["requests"], d["head"], d["cylinders"], d.get("direction", "up"))


def validate(requests, head, cylinders, direction="up"):
    cylinders = to_int(cylinders, "cylinders", 2, 100000)
    head = to_int(head, "head", 0, cylinders - 1)
    if not requests:
        raise ValidationError("request queue is empty")
    reqs = [to_int(r, "cylinder request", 0, cylinders - 1) for r in requests]
    if direction not in ("up", "down"):
        raise ValidationError("direction must be 'up' or 'down'")
    return reqs, head, cylinders, direction


def _res(name, order, head):
    pos, total = head, 0
    for c in order:
        total += abs(c - pos)
        pos = c
    return {"algorithm": name, "order": order, "movement": total,
            "avg_seek": total / max(1, len(order))}


def fcfs(reqs, head, cyl, d="up"):
    return _res("FCFS", list(reqs), head)


def sstf(reqs, head, cyl, d="up"):
    pend, pos, order = list(reqs), head, []
    while pend:
        n = min(pend, key=lambda c: (abs(c - pos), c))
        pend.remove(n); order.append(n); pos = n
    return _res("SSTF", order, head)


def scan(reqs, head, cyl, d="up"):
    lo = sorted(c for c in reqs if c < head)
    hi = sorted(c for c in reqs if c >= head)
    if d == "up":
        order = hi + [cyl - 1] + lo[::-1] if lo else hi
    else:
        order = lo[::-1] + ([0] if hi else []) + hi
    return _res("SCAN", order, head)


def cscan(reqs, head, cyl, d="up"):
    lo = sorted(c for c in reqs if c < head)
    hi = sorted(c for c in reqs if c >= head)
    order = hi + [cyl - 1, 0] + lo if lo else hi
    return _res("C-SCAN", order, head)


def look(reqs, head, cyl, d="up"):
    lo = sorted(c for c in reqs if c < head)
    hi = sorted(c for c in reqs if c >= head)
    order = hi + lo[::-1] if d == "up" else lo[::-1] + hi
    return _res("LOOK", order, head)


def clook(reqs, head, cyl, d="up"):
    lo = sorted(c for c in reqs if c < head)
    hi = sorted(c for c in reqs if c >= head)
    return _res("C-LOOK", hi + lo, head)


def compare(reqs, head, cyl, d="up"):
    out = [f(reqs, head, cyl, d) for f in (fcfs, sstf, scan, cscan, look, clook)]
    log.info("Disk compared: %d requests head=%d", len(reqs), head)
    return out
