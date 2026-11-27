"""Module 5 - Reporting: text tables, CSV export, matplotlib charts, traces."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .utils import OUT_DIR, ensure_dirs, format_table, log

COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]


def save_text(subdir, name, text):
    ensure_dirs()
    path = os.path.join(OUT_DIR, subdir, name)
    with open(path, "w") as f:
        f.write(text + "\n")
    log.info("Saved %s", path)
    return path


def save_csv(name, headers, rows):
    ensure_dirs()
    path = os.path.join(OUT_DIR, "tables", name)
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(headers); w.writerows(rows)
    return path


def _bar(ax, labels, values, title, ylabel):
    bars = ax.bar(labels, values, color=COLORS[:len(labels)])
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=.3)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8)


# ---------------------------------------------------------------- scheduler
def scheduler_table(results):
    headers = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "CPU %", "Throughput"]
    rows = [[r["algorithm"], f'{r["avg_waiting"]:.2f}', f'{r["avg_turnaround"]:.2f}',
             f'{r["avg_response"]:.2f}', f'{r["cpu_util"]:.1f}', f'{r["throughput"]:.3f}'] for r in results]
    save_csv("scheduler_comparison.csv", headers, rows)
    return format_table(headers, rows, "CPU SCHEDULING COMPARISON"), headers, rows


def scheduler_chart(results):
    ensure_dirs()
    fig, axs = plt.subplots(1, 3, figsize=(13, 4))
    names = [r["algorithm"] for r in results]
    _bar(axs[0], names, [r["avg_waiting"] for r in results], "Average Waiting Time", "time units")
    _bar(axs[1], names, [r["avg_turnaround"] for r in results], "Average Turnaround Time", "time units")
    _bar(axs[2], names, [r["avg_response"] for r in results], "Average Response Time", "time units")
    for a in axs: a.tick_params(axis="x", labelsize=8)
    fig.suptitle("CPU Scheduling Algorithm Comparison", fontweight="bold")
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", "scheduler_comparison.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p


def gantt_chart(result, fname):
    ensure_dirs()
    pids = sorted({g[0] for g in result["gantt"] if g[0] != "IDLE"})
    fig, ax = plt.subplots(figsize=(11, 2.8))
    for pid, s, e in result["gantt"]:
        if pid == "IDLE":
            continue
        ax.barh(0, e - s, left=s, color=COLORS[pids.index(pid) % 6], edgecolor="white")
        ax.text((s + e) / 2, 0, pid, ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax.set_yticks([]); ax.set_xlabel("Time")
    ax.set_title(f'Gantt Chart - {result["algorithm"]}', fontweight="bold")
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", fname)
    fig.savefig(p, dpi=130); plt.close(fig)
    return p


# ------------------------------------------------------------------- memory
def paging_table(results):
    headers = ["Algorithm", "Frames", "Faults", "Hits", "Fault %", "Hit %"]
    rows = [[r["algorithm"], r["frames"], r["faults"], r["hits"],
             f'{r["fault_rate"]:.1f}', f'{r["hit_ratio"]:.1f}'] for r in results]
    save_csv("paging_comparison.csv", headers, rows)
    return format_table(headers, rows, "PAGE REPLACEMENT COMPARISON"), headers, rows


def paging_trace(result):
    rows = [[r, " ".join(map(str, m)), "FAULT" if f else "hit"] for r, m, f in result["trace"]]
    return format_table(["Ref", "Frames", "Result"], rows,
                        f'TRACE - {result["algorithm"]} ({result["frames"]} frames)')


def paging_chart(refs, frame_counts=(1, 2, 3, 4, 5, 6, 7)):
    from .memory import fifo, lru, optimal
    ensure_dirs()
    fig, ax = plt.subplots(figsize=(7, 4))
    for fn, nm, c in ((fifo, "FIFO", COLORS[0]), (lru, "LRU", COLORS[1]), (optimal, "OPT", COLORS[2])):
        ax.plot(frame_counts, [fn(refs, f)["faults"] for f in frame_counts], marker="o", label=nm, color=c)
    ax.set_xlabel("Number of frames"); ax.set_ylabel("Page faults")
    ax.set_title("Page Faults vs Frame Count", fontweight="bold"); ax.grid(alpha=.3); ax.legend()
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", "paging_faults.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p


def belady_chart(refs):
    from .memory import belady_series
    ensure_dirs()
    s = belady_series(refs, 7)
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.plot([x for x, _ in s], [y for _, y in s], marker="s", color=COLORS[3])
    ax.set_xlabel("Frames"); ax.set_ylabel("FIFO page faults")
    ax.set_title("Belady's Anomaly (FIFO)", fontweight="bold"); ax.grid(alpha=.3)
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", "belady_anomaly.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p, s


def allocation_table(results):
    headers = ["Strategy", "Unallocated", "Free left (KB)", "Utilization %"]
    rows = [[r["strategy"], r["unallocated"], r["external_frag"], f'{r["utilization"]:.1f}'] for r in results]
    save_csv("allocation_comparison.csv", headers, rows)
    return format_table(headers, rows, "CONTIGUOUS ALLOCATION COMPARISON"), headers, rows


# ------------------------------------------------------------------- disk
def disk_table(results):
    headers = ["Algorithm", "Total Movement", "Avg Seek", "Service Order"]
    rows = [[r["algorithm"], r["movement"], f'{r["avg_seek"]:.1f}', " ".join(map(str, r["order"]))] for r in results]
    save_csv("disk_comparison.csv", headers, rows)
    return format_table(headers, rows, "DISK SCHEDULING COMPARISON"), headers, rows


def disk_chart(results, head=None):
    ensure_dirs()
    fig, ax = plt.subplots(figsize=(7, 4))
    _bar(ax, [r["algorithm"] for r in results], [r["movement"] for r in results],
         "Total Head Movement by Algorithm", "cylinders")
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", "disk_movement.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p


def disk_path_chart(result, head):
    ensure_dirs()
    path = [head] + result["order"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(path, range(len(path)), marker="o", color=COLORS[0])
    ax.invert_yaxis(); ax.set_xlabel("Cylinder"); ax.set_ylabel("Service step")
    ax.set_title(f'Head Path - {result["algorithm"]}', fontweight="bold"); ax.grid(alpha=.3)
    fig.tight_layout()
    p = os.path.join(OUT_DIR, "charts", f'disk_path_{result["algorithm"].lower().replace("-","")}.png')
    fig.savefig(p, dpi=130); plt.close(fig)
    return p
