"""Module 2 - Memory management: page replacement + contiguous allocation."""
import json
from .utils import ValidationError, log, to_int


# ------------------------------------------------------------------ paging
def load_page_refs(path):
    try:
        with open(path) as f:
            toks = f.read().replace(",", " ").split()
    except FileNotFoundError:
        raise ValidationError(f"file not found: {path}")
    return parse_refs(toks)


def parse_refs(tokens):
    refs = [to_int(t, "page reference", 0, 9999) for t in tokens]
    if not refs:
        raise ValidationError("reference string is empty")
    return refs


def _result(name, refs, frames, trace, faults):
    n = len(refs)
    return {"algorithm": name, "frames": frames, "faults": faults, "hits": n - faults,
            "fault_rate": 100.0 * faults / n, "hit_ratio": 100.0 * (n - faults) / n, "trace": trace}


def fifo(refs, frames):
    frames = to_int(frames, "frames", 1, 64)
    mem, trace, faults = [], [], 0
    for r in refs:
        fault = r not in mem
        if fault:
            faults += 1
            if len(mem) == frames:
                mem.pop(0)
            mem.append(r)
        trace.append((r, list(mem), fault))
    return _result("FIFO", refs, frames, trace, faults)


def lru(refs, frames):
    frames = to_int(frames, "frames", 1, 64)
    mem, trace, faults = [], [], 0   # mem ordered least -> most recently used
    for r in refs:
        fault = r not in mem
        if fault:
            faults += 1
            if len(mem) == frames:
                mem.pop(0)
        else:
            mem.remove(r)
        mem.append(r)
        trace.append((r, list(mem), fault))
    return _result("LRU", refs, frames, trace, faults)


def optimal(refs, frames):
    frames = to_int(frames, "frames", 1, 64)
    mem, trace, faults = [], [], 0
    for i, r in enumerate(refs):
        fault = r not in mem
        if fault:
            faults += 1
            if len(mem) == frames:
                def nxt(p):
                    try:
                        return refs.index(p, i + 1)
                    except ValueError:
                        return float("inf")
                victim = max(mem, key=nxt)
                mem[mem.index(victim)] = r
            else:
                mem.append(r)
        trace.append((r, list(mem), fault))
    return _result("OPT", refs, frames, trace, faults)


def compare_paging(refs, frames):
    out = [fifo(refs, frames), lru(refs, frames), optimal(refs, frames)]
    log.info("Paging compared: %d refs, %s frames", len(refs), frames)
    return out


def belady_series(refs, max_frames=7):
    """FIFO faults for 1..max_frames frames (demonstrates Belady's anomaly)."""
    return [(f, fifo(refs, f)["faults"]) for f in range(1, max_frames + 1)]


# ------------------------------------------------------- contiguous allocation
def load_partitions(path):
    try:
        with open(path) as f:
            d = json.load(f)
    except FileNotFoundError:
        raise ValidationError(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise ValidationError(f"invalid JSON in {path}: {e}")
    blocks, reqs = d.get("blocks"), d.get("requests")
    if not blocks or not reqs:
        raise ValidationError("JSON must contain non-empty 'blocks' and 'requests'")
    blocks = [to_int(b, "block size", 1) for b in blocks]
    reqs = [to_int(r, "request size", 1) for r in reqs]
    return blocks, reqs


def allocate(blocks, requests, strategy="first"):
    """First/Best/Worst-fit allocation. Returns result dict with fragmentation."""
    free = list(blocks)
    assign, unalloc = [], 0
    for i, req in enumerate(requests):
        cand = [(j, s) for j, s in enumerate(free) if s >= req]
        if not cand:
            assign.append((f"P{i+1}", req, None)); unalloc += 1
            continue
        if strategy == "first":
            j = cand[0][0]
        elif strategy == "best":
            j = min(cand, key=lambda x: x[1])[0]
        elif strategy == "worst":
            j = max(cand, key=lambda x: x[1])[0]
        else:
            raise ValidationError(f"unknown strategy {strategy}")
        free[j] -= req
        assign.append((f"P{i+1}", req, j + 1))
    return {"strategy": strategy, "assign": assign, "unallocated": unalloc,
            "remaining": free, "external_frag": sum(free),
            "utilization": 100.0 * (sum(blocks) - sum(free)) / sum(blocks)}


def compare_allocation(blocks, requests):
    return [allocate(blocks, requests, s) for s in ("first", "best", "worst")]
