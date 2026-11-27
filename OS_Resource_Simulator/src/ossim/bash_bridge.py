"""Python <-> Bash integration layer. All shell calls go through run_script()."""
import os
import shutil
import subprocess

from .utils import ROOT, log

SCRIPT_DIR = os.path.join(ROOT, "scripts")


def run_script(name, *args, timeout=20):
    """Run scripts/<name> with bash; return (returncode, stdout). Never raises."""
    path = os.path.join(SCRIPT_DIR, name)
    if not shutil.which("bash"):
        log.error("bash not available")
        return 127, "bash is not installed"
    if not os.path.isfile(path):
        log.error("script missing: %s", path)
        return 2, f"script not found: {name}"
    try:
        cp = subprocess.run(["bash", path, *map(str, args)], capture_output=True,
                            text=True, timeout=timeout)
        log.info("bash %s %s -> rc=%d", name, args, cp.returncode)
        return cp.returncode, (cp.stdout + cp.stderr).strip()
    except subprocess.TimeoutExpired:
        log.error("bash %s timed out", name)
        return 124, "script timed out"


def system_info():
    """Host snapshot (CPU count, memory, load, disk) for 'real vs simulated' comparison."""
    rc, out = run_script("sysinfo.sh")
    info = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            info[k.strip()] = v.strip()
    return rc, info


def top_processes(n=5):
    rc, out = run_script("top_procs.sh", n)
    return rc, out


def archive_outputs():
    return run_script("archive_logs.sh")
