"""Sobe e para o processo do monitor a partir da dashboard."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
from pathlib import Path

from ergovision.paths import ROOT, RUN_DIR

PID_PATH = RUN_DIR / "monitor.pid"


def monitor_running() -> bool:
    pid = _read_pid()
    if pid is None:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        PID_PATH.unlink(missing_ok=True)
        return False


def start_monitor(slug: str, notify: bool = False, db_path: Path | None = None) -> int:
    if monitor_running():
        raise RuntimeError("monitor já está em execução")
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "ergovision.monitor", "--user", slug]
    cmd.append("--notify" if notify else "--no-notify")
    if db_path is not None:
        cmd.extend(["--db", str(db_path)])
    log = open(RUN_DIR / "monitor.log", "ab", buffering=0)
    proc = subprocess.Popen(
        cmd,
        cwd=str(ROOT),
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    PID_PATH.write_text(str(proc.pid))
    return proc.pid


def stop_monitor() -> bool:
    pid = _read_pid()
    if pid is None:
        return False
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        PID_PATH.unlink(missing_ok=True)
        return False
    try:
        os.waitpid(pid, os.WNOHANG)
    except ChildProcessError:
        pass
    PID_PATH.unlink(missing_ok=True)
    return True


def _read_pid() -> int | None:
    if not PID_PATH.exists():
        return None
    raw = PID_PATH.read_text().strip()
    if not raw.isdigit():
        PID_PATH.unlink(missing_ok=True)
        return None
    return int(raw)
