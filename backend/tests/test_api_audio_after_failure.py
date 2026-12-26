from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import worker
from app.api import create_app
from app.config import Settings
from app.errors import AppError
from app.store import Store
from app.tts import FakeTts
from app.worker import run_pending
from tests.test_api import CONVERT, upload


def _fail_encode(_wav: Path, _part: Path, *_args: object) -> None:
    raise AppError("ENCODE_FAILED", "Audio encoding failed.", 500)


def test_failed_reconversion_keeps_serving_previous_audio(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = TestClient(create_app(settings, FakeTts()))
    book = upload(client)
    client.post(f"/api/v1/books/{book['id']}/convert", json=CONVERT)
    store = Store(settings.db_path)
    run_pending(store, FakeTts(), settings)
    first = client.get(f"/api/v1/books/{book['id']}/audio")
    assert first.status_code == 200

    client.post(f"/api/v1/books/{book['id']}/convert", json={**CONVERT, "bitrate_kbps": 192})
    monkeypatch.setattr(worker, "encode_mp3", _fail_encode)
    run_pending(store, FakeTts(), settings)

    again = client.get(f"/api/v1/books/{book['id']}/audio")
    assert again.status_code == 200
    assert again.content == first.content
