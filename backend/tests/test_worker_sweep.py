import uuid

from app.config import Settings
from app.storage import book_dir, chapter_dir
from app.store import JobParams, Store
from app.tts import FakeTts
from app.worker import run_pending, startup
from tests.conftest import add_book

PARAMS = JobParams("fake_a", "en-us", 1.0, 128, False)


def test_completion_removes_older_job_audio(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store)
    first = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    second = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    out_dir = book_dir(settings.audio_dir, book_id)
    assert not (out_dir / f"{first.id}.mp3").exists()
    assert (out_dir / f"{second.id}.mp3").exists()


def test_startup_removes_unreferenced_job_files_and_keeps_served_output(
    settings: Settings, store: Store, engine: FakeTts
) -> None:
    book_id = add_book(settings, store)
    served = store.create_job(book_id, PARAMS)
    run_pending(store, engine, settings)
    orphan = str(uuid.uuid4())
    out_dir = book_dir(settings.audio_dir, book_id)
    (out_dir / f"{orphan}.mp3").write_bytes(b"crashed commit")
    (chapter_dir(settings.chapters_dir, book_id, orphan)).mkdir(parents=True)
    legacy = out_dir / "audiobook.mp3"
    legacy.write_bytes(b"pre-S5")

    startup(store, settings)

    assert (out_dir / f"{served.id}.mp3").exists()
    assert (chapter_dir(settings.chapters_dir, book_id, served.id)).is_dir()
    assert not (out_dir / f"{orphan}.mp3").exists()
    assert not chapter_dir(settings.chapters_dir, book_id, orphan).exists()
    assert legacy.exists()
