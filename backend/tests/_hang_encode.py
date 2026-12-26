"""Test helper run as a subprocess: runs one job whose encoder writes a partial file, then hangs."""

import sys
import time
from pathlib import Path
from unittest import mock

from app import worker
from app.config import Settings
from app.store import Store
from app.tts import FakeTts


def _hang_encode(_wav: Path, part: Path, *_args: object) -> None:
    part.write_bytes(b"partial")
    time.sleep(120)  # the parent kills this process here


def main() -> None:
    settings = Settings(data_dir=Path(sys.argv[1]), model_dir=Path(sys.argv[2]))
    store = Store(settings.db_path)
    with mock.patch.object(worker, "encode_mp3", _hang_encode):
        worker.run_pending(store, FakeTts(), settings)


if __name__ == "__main__":
    main()
