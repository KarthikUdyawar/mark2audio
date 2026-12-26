import subprocess
import sys
import time
from pathlib import Path

from app import worker
from app.config import Settings
from app.storage import book_dir
from app.store import JobParams, Store
from tests.conftest import add_book

BACKEND = Path(__file__).resolve().parents[1]
PARAMS = JobParams("fake_a", "en-us", 1.0, 128, False)


def test_kill_during_encode_leaves_no_partial_and_restart_fails_job(
    settings: Settings, store: Store
) -> None:
    book_id = add_book(settings, store)
    job = store.create_job(book_id, PARAMS)
    part = book_dir(settings.audio_dir, book_id) / f"{job.id}.mp3.part"
    proc = subprocess.Popen(  # noqa: S603  # fixed argv, no untrusted input
        [
            sys.executable,
            "-m",
            "tests._hang_encode",
            str(settings.data_dir),
            str(settings.model_dir),
        ],
        cwd=BACKEND,
    )
    try:
        deadline = time.monotonic() + 60
        while not part.exists():
            assert proc.poll() is None, "worker exited before encoding"
            assert time.monotonic() < deadline, "worker never reached encode"
            time.sleep(0.05)
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=10)
    assert part.exists()  # SIGKILL skips the worker's cleanup

    worker.startup(store, settings)  # what the worker runs on start

    assert store.get_job(job.id).error_code == "WORKER_RESTARTED"
    assert not part.exists()
