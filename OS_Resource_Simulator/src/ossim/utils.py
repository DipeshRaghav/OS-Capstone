"""Shared helpers: logging, paths, validation errors, table formatting."""
import logging
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "outputs")
LOG_DIR = os.path.join(ROOT, "logs")


class ValidationError(ValueError):
    """Raised when user/file input is invalid."""


def setup_logging(name="ossim"):
    """Create a file logger (logs/activity.log). Never writes to stdout."""
    os.makedirs(LOG_DIR, exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "activity.log"))
    fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(module)s | %(message)s"))
    logger.addHandler(fh)
    return logger


log = setup_logging()


def ensure_dirs():
    for sub in ("traces", "charts", "tables"):
        os.makedirs(os.path.join(OUT_DIR, sub), exist_ok=True)


def to_int(value, name, minimum=None, maximum=None):
    """Validate that value is an integer within [minimum, maximum]."""
    try:
        v = int(str(value).strip())
    except (TypeError, ValueError):
        log.error("Invalid integer for %s: %r", name, value)
        raise ValidationError(f"{name} must be an integer, got {value!r}")
    if minimum is not None and v < minimum:
        log.error("%s=%s below minimum %s", name, v, minimum)
        raise ValidationError(f"{name} must be >= {minimum}, got {v}")
    if maximum is not None and v > maximum:
        log.error("%s=%s above maximum %s", name, v, maximum)
        raise ValidationError(f"{name} must be <= {maximum}, got {v}")
    return v


def format_table(headers, rows, title=None):
    """Return a plain-text table (also used for saved .txt tables)."""
    rows = [[str(c) for c in r] for r in rows]
    widths = [max([len(str(h))] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    out = []
    if title:
        out.append(title)
    out.append(line)
    out.append("| " + " | ".join(str(h).ljust(w) for h, w in zip(headers, widths)) + " |")
    out.append(line)
    for r in rows:
        out.append("| " + " | ".join(c.ljust(w) for c, w in zip(r, widths)) + " |")
    out.append(line)
    return "\n".join(out)


def eprint(*a):
    print(*a, file=sys.stderr)
