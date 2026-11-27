#!/usr/bin/env python3
"""Renders captured terminal traces as PNG 'screenshots' (dark terminal style)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def render(text, out, title, max_lines=48):
    lines = text.splitlines()[:max_lines]
    f = ImageFont.truetype(FONT, 15) if os.path.exists(FONT) else ImageFont.load_default()
    w = max(len(l) for l in lines) * 9 + 40
    h = len(lines) * 20 + 70
    img = Image.new("RGB", (max(w, 600), h), "#1e1e1e")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 32], fill="#3a3a3a")
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        d.ellipse([12 + i * 22, 9, 26 + i * 22, 23], fill=c)
    d.text((90, 7), title, fill="#dddddd", font=f)
    y = 44
    for l in lines:
        col = "#9cdcfe"
        if "FAULT" in l or "DENIED" in l or "error" in l.lower() or "UNSAFE" in l: col = "#f48771"
        elif "GRANTED" in l or "SAFE" in l or " ok" in l or l.startswith("OK"): col = "#89d185"
        elif l.startswith(("+", "|")): col = "#d4d4d4"
        d.text((20, y), l, fill=col, font=f); y += 20
    img.save(out)


def section(path, start, end=None):
    t = open(path).read()
    i = t.index(start)
    j = t.index(end, i + 1) if end else len(t)
    return t[i:j]


if __name__ == "__main__":
    tr = os.path.join(ROOT, "outputs/traces")
    S = os.path.join(ROOT, "screenshots")
    demo = os.path.join(tr, "demo_run.txt")
    jobs = [
        ("01_main_menu.png", "python3 main.py  (interactive menu)",
         open(os.path.join(tr, "menu_session_invalid_inputs.txt")).read().split("Choose:")[0]),
        ("02_scheduling_rr_comparison.png", "CPU Scheduling - comparison table",
         section(demo, "--- RR(q=3) ---", "Observation:") + "\nObservation: lowest average waiting time -> SRTF (8.50)."),
        ("03_paging_comparison.png", "Memory - page replacement comparison",
         section(demo, "PAGE REPLACEMENT COMPARISON", "Belady") ),
        ("04_deadlock_banker.png", "Deadlock - Banker's algorithm",
         section(demo, "BANKER'S STATE", "4. DISK").rsplit("=" * 70, 1)[0]),
        ("05_disk_scheduling.png", "Disk scheduling comparison",
         section(demo, "Requests [98", "5. BASH").rsplit("=" * 70, 1)[0]),
        ("06_bash_integration.png", "Bash integration - sysinfo.sh / top_procs.sh",
         section(demo, "HOST SNAPSHOT", "Archive created")),
        ("07_unit_tests.png", "./run.sh test  (39 tests)",
         "\n".join(l for l in open(os.path.join(tr, "test_run.txt")).read().splitlines()[-14:])),
        ("08_invalid_input_handling.png", "Invalid input handling (Phase 4)",
         "\n".join(l.replace(open(os.path.join(tr, "menu_session_invalid_inputs.txt")).read()[:0], "")
                   for l in open(os.path.join(tr, "menu_session_invalid_inputs.txt")).read().splitlines()
                   if "error" in l.lower() or "Invalid" in l)),
    ]
    for fn, title, txt in jobs:
        render(txt.strip("\n"), os.path.join(S, fn), title)
        print("wrote", fn)
