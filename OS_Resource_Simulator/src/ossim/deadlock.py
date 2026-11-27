"""Module 3 - Deadlock handling: Banker's safety/request + detection."""
import json
from .utils import ValidationError, log, to_int


def load_banker(path):
    try:
        with open(path) as f:
            d = json.load(f)
    except FileNotFoundError:
        raise ValidationError(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise ValidationError(f"invalid JSON: {e}")
    validate_state(d["allocation"], d["max"], d["available"])
    return d


def validate_state(alloc, mx, avail):
    n, m = len(alloc), len(avail)
    if n == 0 or m == 0:
        raise ValidationError("empty state")
    if len(mx) != n or any(len(r) != m for r in alloc) or any(len(r) != m for r in mx):
        raise ValidationError("matrix dimensions are inconsistent")
    for i in range(n):
        for j in range(m):
            if alloc[i][j] < 0 or mx[i][j] < 0 or avail[j] < 0:
                raise ValidationError("negative values are not allowed")
            if alloc[i][j] > mx[i][j]:
                raise ValidationError(f"P{i} allocation exceeds its maximum claim for R{j}")


def need_matrix(alloc, mx):
    return [[mx[i][j] - alloc[i][j] for j in range(len(mx[0]))] for i in range(len(mx))]


def safety(alloc, mx, avail):
    """Banker's safety algorithm. Returns (is_safe, safe_sequence, steps)."""
    validate_state(alloc, mx, avail)
    need = need_matrix(alloc, mx)
    n = len(alloc)
    work, finish, seq, steps = list(avail), [False] * n, [], []
    progress = True
    while progress and len(seq) < n:
        progress = False
        for i in range(n):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(len(work))):
                before = list(work)
                work = [work[j] + alloc[i][j] for j in range(len(work))]
                finish[i] = True
                seq.append(f"P{i}")
                steps.append((f"P{i}", before, list(work)))
                progress = True
    safe = all(finish)
    log.info("Safety check -> %s seq=%s", "SAFE" if safe else "UNSAFE", seq)
    return safe, seq, steps


def request_resources(alloc, mx, avail, pid, request):
    """Banker's resource-request algorithm. Returns (granted, message)."""
    n, m = len(alloc), len(avail)
    pid = to_int(pid, "process id", 0, n - 1)
    if len(request) != m:
        raise ValidationError(f"request must have {m} values")
    request = [to_int(x, "request", 0) for x in request]
    need = need_matrix(alloc, mx)
    if any(request[j] > need[pid][j] for j in range(m)):
        log.warning("P%d request %s exceeds need", pid, request)
        return False, "DENIED: request exceeds the process's maximum claim"
    if any(request[j] > avail[j] for j in range(m)):
        log.info("P%d request %s must wait", pid, request)
        return False, "WAIT: resources not currently available"
    a2 = [list(r) for r in alloc]
    av2 = [avail[j] - request[j] for j in range(m)]
    for j in range(m):
        a2[pid][j] += request[j]
    safe, seq, _ = safety(a2, mx, av2)
    if safe:
        log.info("P%d request %s GRANTED", pid, request)
        return True, "GRANTED: state stays safe, sequence " + " -> ".join(seq)
    log.info("P%d request %s denied (unsafe)", pid, request)
    return False, "DENIED: granting would leave the system in an UNSAFE state"


def detect_deadlock(alloc, request, avail):
    """Deadlock detection (resource-allocation matrix form). Returns deadlocked pids."""
    n = len(alloc)
    work, finish = list(avail), [all(x == 0 for x in alloc[i]) for i in range(n)]
    changed = True
    while changed:
        changed = False
        for i in range(n):
            if not finish[i] and all(request[i][j] <= work[j] for j in range(len(work))):
                work = [work[j] + alloc[i][j] for j in range(len(work))]
                finish[i] = True
                changed = True
    dead = [f"P{i}" for i in range(n) if not finish[i]]
    log.info("Detection: deadlocked=%s", dead)
    return dead
