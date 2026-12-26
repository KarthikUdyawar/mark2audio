from pathlib import Path

import pytest

from app import worker
from app.config import Settings
from app.errors import AppError
from app.store import JobParams, Store
from app.tts import FakeTts
from app.worker import run_pending
from tests.conftest import add_book

PARAMS = JobParams("fake_a", "en-us", 1.0, 128, False)
TEXT = "# One\nFirst text here.\n\n# Two\nSecond text here.\n"
CHAPTER_FILES = {"01.mp3", "02.mp3", "chapters.zip", "manifest.json"}


def chapter_dir(settings: Settings, book_id: str, job_id: str) -> Path:
    return settings.data_dir / "chapters" / book_id / job_id


def test_completed_job_publishes_chapter_files(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store, TEXT)
    job = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    assert store.get_job(job.id).status == "completed"
    published = {p.name for p in chapter_dir(settings, book_id, job.id).iterdir()}
    assert published == CHAPTER_FILES


def test_failed_chapter_publish_keeps_previous_audio(
    settings: Settings, store: Store, engine: FakeTts, monkeypatch: pytest.MonkeyPatch
) -> None:
    book_id = add_book(settings, store, TEXT)
    first = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    audio = settings.audio_dir / book_id / f"{first.id}.mp3"
    before = audio.read_bytes()
    second = store.create_job(book_id, JobParams("fake_a", "en-us", 1.0, 192, False))

    def publish_fails(*_args: object) -> None:
        raise OSError("publish failed")

    monkeypatch.setattr(worker, "_publish_chapters", publish_fails)
    run_pending(store, engine, settings)
    assert store.get_job(second.id).status == "failed"
    assert audio.read_bytes() == before


def test_failed_export_keeps_previous_chapter_files(
    settings: Settings, store: Store, engine: FakeTts, monkeypatch: pytest.MonkeyPatch
) -> None:
    book_id = add_book(settings, store, TEXT)
    first = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    previous = chapter_dir(settings, book_id, first.id)
    assert previous.is_dir()

    def export_fails(*_args: object, **_kwargs: object) -> None:
        raise AppError("CHAPTER_EXPORT_FAILED", "Chapter export failed.", 500)

    monkeypatch.setattr(worker, "export_chapters", export_fails)
    second = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    assert store.get_job(second.id).error_code == "CHAPTER_EXPORT_FAILED"
    assert previous.is_dir()


def test_completed_job_removes_older_chapter_folders(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store, TEXT)
    first = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    second = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    assert store.get_job(second.id).status == "completed"
    assert not chapter_dir(settings, book_id, first.id).exists()
    assert chapter_dir(settings, book_id, second.id).is_dir()
