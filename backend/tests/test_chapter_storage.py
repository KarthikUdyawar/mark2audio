from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.config import Settings
from app.errors import AppError
from app.storage import chapter_dir
from app.store import JobParams, Store
from app.tts import FakeTts
from app.worker import run_pending
from tests.conftest import add_book

PARAMS = JobParams("fake_a", "en-us", 1.0, 128, False)
TEXT = "# One\nFirst text here.\n\n# Two\nSecond text here.\n"
BOOK = "00000000-0000-4000-8000-000000000001"
JOB = "00000000-0000-4000-8000-000000000002"


def test_chapter_dir_is_scoped_to_book_and_job(tmp_path: Path) -> None:
    assert chapter_dir(tmp_path, BOOK, JOB) == tmp_path.resolve() / BOOK / JOB


@pytest.mark.parametrize(
    ("book_id", "job_id"), [("../etc", JOB), (BOOK, "../x"), (BOOK, "not-a-uuid")]
)
def test_chapter_dir_rejects_non_uuid_ids(tmp_path: Path, book_id: str, job_id: str) -> None:
    with pytest.raises(AppError) as err:
        chapter_dir(tmp_path, book_id, job_id)
    assert err.value.code == "INVALID_ID"


def test_latest_completed_job_ignores_unfinished_jobs(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store, TEXT)
    done = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    store.create_job(book_id, PARAMS)
    latest = store.latest_completed_job(book_id)
    assert latest is not None and latest.id == done.id


def test_latest_completed_job_is_none_when_nothing_completed(
    settings: Settings, store: Store
) -> None:
    book_id = add_book(settings, store)
    store.create_job(book_id, PARAMS)
    assert store.latest_completed_job(book_id) is None


def test_delete_book_removes_chapter_files(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store, TEXT)
    store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    assert (settings.chapters_dir / book_id).is_dir()
    client = TestClient(create_app(settings, engine))
    assert client.delete(f"/api/v1/books/{book_id}").status_code == 204
    assert not (settings.chapters_dir / book_id).exists()
