#!/usr/bin/env python3
"""OS Resource Management Simulator - integrated entry point.

Usage:  python3 main.py            interactive menu
        python3 main.py --demo     run every module with sample data
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from ossim import __version__, bash_bridge, deadlock, memory, reporting, scheduler, storage  # noqa: E402
from ossim.utils import DATA_DIR, OUT_DIR, ValidationError, ensure_dirs, format_table, log  # noqa: E402


def D(name):
    return os.path.join(DATA_DIR, name)


# ============================================================ module drivers
def demo_scheduler(path=None, quantum=3, out=print):
    procs = scheduler.load_processes(path or D("processes.csv"))
    out(format_table(["PID", "Arrival", "Burst", "Priority"],
                     [[p.pid, p.arrival, p.burst, p.priority] for p in procs], "INPUT PROCESSES"))
    results = scheduler.run_all(procs, quantum)
    for r in results:
        out(f"\n--- {r['algorithm']} ---")
        out(scheduler.gantt_text(r))
        out(format_table(["PID", "Start", "Finish", "Waiting", "Turnaround", "Response"],
                         [[p.pid, p.start, p.finish, p.waiting, p.turnaround, p.response]
                          for p in sorted(r["processes"], key=lambda x: x.pid)]))
        reporting.gantt_chart(r, f"gantt_{r['algorithm'].split('(')[0].lower()}.png")
    text, *_ = reporting.scheduler_table(results)
    out("\n" + text)
    reporting.scheduler_chart(results)
    best = min(results, key=lambda r: r["avg_waiting"])
    out(f"\nObservation: lowest average waiting time -> {best['algorithm']} ({best['avg_waiting']:.2f}).")
    reporting.save_text("tables", "scheduler_comparison.txt", text)
    return results


def demo_memory(path=None, frames=3, out=print):
    refs = memory.load_page_refs(path or D("page_refs.txt"))
    out(f"Reference string ({len(refs)}): {' '.join(map(str, refs))}   frames={frames}")
    res = memory.compare_paging(refs, frames)
    for r in res:
        t = reporting.paging_trace(r)
        out("\n" + t)
        reporting.save_text("traces", f"paging_{r['algorithm'].lower()}_trace.txt", t)
    text, *_ = reporting.paging_table(res)
    out("\n" + text)
    reporting.save_text("tables", "paging_comparison.txt", text)
    reporting.paging_chart(refs)
    bref = memory.load_page_refs(D("belady_refs.txt"))
    _, series = reporting.belady_chart(bref)
    out("\nBelady's anomaly series (frames, FIFO faults): " + str(series))
    blocks, reqs = memory.load_partitions(D("partitions.json"))
    out(f"\nPartitions {blocks}  requests {reqs}")
    ares = memory.compare_allocation(blocks, reqs)
    for a in ares:
        out(f"  {a['strategy']:5}-fit: " + ", ".join(f"{p}({s})->{'B'+str(b) if b else 'WAIT'}" for p, s, b in a["assign"]))
    atext, *_ = reporting.allocation_table(ares)
    out("\n" + atext)
    reporting.save_text("tables", "allocation_comparison.txt", atext)
    return res


def demo_deadlock(out=print):
    d = deadlock.load_banker(D("banker.json"))
    need = deadlock.need_matrix(d["allocation"], d["max"])
    out(format_table(["Proc", "Allocation", "Max", "Need"],
                     [[f"P{i}", d["allocation"][i], d["max"][i], need[i]] for i in range(len(need))],
                     f"BANKER'S STATE  Available={d['available']}"))
    safe, seq, steps = deadlock.safety(d["allocation"], d["max"], d["available"])
    for p, before, after in steps:
        out(f"  run {p}: work {before} -> {after}")
    out(f"System is {'SAFE' if safe else 'UNSAFE'}; sequence: {' -> '.join(seq)}")
    for pid, req in ((1, [1, 0, 2]), (4, [3, 3, 0]), (0, [0, 2, 0]), (0, [8, 0, 0])):
        ok, msg = deadlock.request_resources(d["allocation"], d["max"], d["available"], pid, req)
        out(f"  Request P{pid} {req}: {msg}")
    dd = D("deadlock_detect.json")
    import json
    with open(dd) as f:
        x = json.load(f)
    dead = deadlock.detect_deadlock(x["allocation"], x["request"], x["available"])
    out("Deadlock detection on 2nd state: " + (", ".join(dead) + " are DEADLOCKED" if dead else "no deadlock"))
    return safe, seq, dead


def demo_disk(out=print):
    reqs, head, cyl, d = storage.load_disk(D("disk.json"))
    out(f"Requests {reqs}  head={head}  cylinders={cyl}  direction={d}")
    res = storage.compare(reqs, head, cyl, d)
    text, *_ = reporting.disk_table(res)
    out(text)
    reporting.save_text("tables", "disk_comparison.txt", text)
    reporting.disk_chart(res)
    for r in res:
        reporting.disk_path_chart(r, head)
    out(f"Observation: least movement -> {min(res, key=lambda r: r['movement'])['algorithm']}.")
    return res


def demo_bash(out=print):
    rc, info = bash_bridge.system_info()
    out(format_table(["Property", "Value"], list(info.items()), f"HOST SNAPSHOT via Bash (rc={rc})"))
    rc, tp = bash_bridge.top_processes(5)
    out("\nTop processes (real, via ps):\n" + tp)
    return info


def run_demo(out=print):
    ensure_dirs()
    out(f"=== OS Resource Management Simulator v{__version__} - FULL DEMO ===")
    sections = [("1. CPU SCHEDULING", demo_scheduler), ("2. MEMORY MANAGEMENT", demo_memory),
                ("3. DEADLOCK HANDLING", demo_deadlock), ("4. DISK / STORAGE SCHEDULING", demo_disk),
                ("5. BASH SYSTEM SNAPSHOT", demo_bash)]
    for title, fn in sections:
        out("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)
        fn(out=out)
    rc, msg = bash_bridge.archive_outputs()
    out("\n" + msg)
    out("\nDemo complete. Charts -> outputs/charts, tables -> outputs/tables, log -> logs/activity.log")


# ================================================================ menu (UI)
def ask(prompt, default=None):
    try:
        s = input(f"{prompt}" + (f" [{default}]" if default is not None else "") + ": ").strip()
    except EOFError:
        raise SystemExit(0)
    return s if s else (str(default) if default is not None else "")


def menu_scheduler():
    p = ask("CSV path", D("processes.csv"))
    q = ask("Time quantum", 3)
    demo_scheduler(p, q)


def menu_memory():
    s = ask("Reference string (space separated) or blank for sample", "")
    f = ask("Number of frames", 3)
    if s:
        refs = memory.parse_refs(s.replace(",", " ").split())
        for r in memory.compare_paging(refs, f):
            print(reporting.paging_trace(r))
        print(reporting.paging_table(memory.compare_paging(refs, f))[0])
    else:
        demo_memory(frames=memory.to_int(f, "frames", 1, 64))


def menu_deadlock():
    demo_deadlock()


def menu_disk():
    s = ask("Requests (space separated) or blank for sample", "")
    if not s:
        return demo_disk()
    head = ask("Head position", 50)
    cyl = ask("Total cylinders", 200)
    d = ask("Direction (up/down)", "up")
    reqs, head, cyl, d = storage.validate(s.split(), head, cyl, d)
    print(reporting.disk_table(storage.compare(reqs, head, cyl, d))[0])


MENU = [("CPU Scheduling (FCFS/SJF/SRTF/Priority/RR)", menu_scheduler),
        ("Memory Management (Paging + Allocation)", menu_memory),
        ("Deadlock Handling (Banker's + Detection)", menu_deadlock),
        ("Disk / Storage Scheduling", menu_disk),
        ("Bash System Snapshot", demo_bash),
        ("Run FULL demo", run_demo),
        ("Archive logs/outputs (Bash)", lambda: print(bash_bridge.archive_outputs()[1]))]


def main_menu():
    ensure_dirs()
    while True:
        print(f"\n==== OS Resource Simulator v{__version__} ====")
        for i, (name, _) in enumerate(MENU, 1):
            print(f" {i}. {name}")
        print(" 0. Exit")
        c = ask("Choose")
        if c == "0":
            log.info("Session ended"); print("Goodbye."); return
        if not c.isdigit() or not 1 <= int(c) <= len(MENU):
            print("Invalid choice - enter a number from the menu.")
            log.warning("Invalid menu choice %r", c)
            continue
        try:
            log.info("Menu: %s", MENU[int(c) - 1][0])
            MENU[int(c) - 1][1]()
        except ValidationError as e:
            print(f"Input error: {e}")
        except Exception as e:  # keep the app alive on unexpected failures
            log.exception("Unexpected failure")
            print(f"Unexpected error: {e} (see logs/activity.log)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true", help="run all modules non-interactively")
    a = ap.parse_args()
    log.info("Application started (demo=%s)", a.demo)
    try:
        run_demo() if a.demo else main_menu()
    except ValidationError as e:
        print(f"Input error: {e}", file=sys.stderr); sys.exit(2)
    except KeyboardInterrupt:
        print("\nInterrupted."); sys.exit(130)


if __name__ == "__main__":
    main()
