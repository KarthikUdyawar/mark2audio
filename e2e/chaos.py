"""Chaos step: SIGKILL the worker container at a random progress point of a conversion.

Set M2A_E2E_SEED to replay the same kill timing.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("M2A_E2E_DATA", ROOT / "data"))
BASE = os.environ.get("M2A_E2E_URL", "http://127.0.0.1:8000")
API = f"{BASE}/api/v1"
TERMINAL = {"completed", "failed", "cancelled"}
_rng = random.Random(int(os.environ.get("M2A_E2E_SEED", "1")))


def _compose(*args: str) -> None:
    subprocess.run(  # fixed argv, no untrusted input
        ["docker", "compose", *args],
        cwd=ROOT,
        check=True,
        timeout=120,
    )


def _job(job_id: str) -> dict[str, Any]:
    with urllib.request.urlopen(f"{API}/jobs/{job_id}", timeout=10) as r:
        return dict(json.load(r))


def job_status(job_id: str) -> str:
    return str(_job(job_id)["status"])


def kill_worker_while_processing(job_id: str) -> bool:
    """Kill the worker at a random progress point (10-90%). False if the job finished first."""
    target = _rng.randint(10, 90)
    deadline = time.monotonic() + 120
    while True:
        job = _job(job_id)
        if job["status"] in TERMINAL or time.monotonic() > deadline:
            return False
        if job["status"] == "processing" and job["progress_percent"] >= target:
            break
        time.sleep(0.1)
    _compose("kill", "-s", "SIGKILL", "worker")
    _compose("up", "-d", "worker")  # restart policy may already have done this
    return True
