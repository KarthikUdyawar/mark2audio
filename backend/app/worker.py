"""Single-job worker: claim → parse → chunk → synthesize → encode → validate → publish."""

import logging
import os
import shutil
import time
from collections.abc import Callable
from pathlib import Path

from app.chunker import chunk_chapters
from app.config import Settings
from app.encoder import WavSink, encode_mp3, probe_mp3
from app.errors import AppError, as_disk_full
from app.export import ChapterEntry, export_chapters
from app.parser import Chapter, parse_markdown
from app.storage import book_dir, chapter_dir
from app.store import ChapterRow, Job, Store
from app.tts import TtsEngine, load_engine

log = logging.getLogger("mark2audio.worker")


class _CancelledError(Exception):
    pass


def beat(settings: Settings) -> None:
    """Touch the heartbeat file so the health check sees the worker alive (D-020)."""
    settings.heartbeat_path.touch()


def run_pending(store: Store, engine: TtsEngine, settings: Settings) -> bool:
    """Run one queued job if any. Returns whether a job was claimed."""
    job = store.claim_next()
    if job is None:
        return False
    temp = settings.temp_dir / job.id
    try:
        rows, book_seconds = _convert(store, engine, settings, job, temp)
        _unless_cancelled(lambda: store.complete_job(job.id, rows, book_seconds))
        if store.get_job(job.id).status == "completed":
            _remove_older_chapter_dirs(settings, job)
            _remove_older_audio(settings, job)
    except _CancelledError:
        pass
    except Exception as err:
        known = err if isinstance(err, AppError) else as_disk_full(err)
        if known is None:
            log.exception("job %s crashed", job.id)  # stack trace stays server-side
            _settle(store, job.id, "failed", "INTERNAL", "Conversion failed. See server logs.")
        else:
            log.warning("job %s failed: %s", job.id, known.code, exc_info=err.__cause__ is not None)
            _settle(store, job.id, "failed", known.code, known.message)
    finally:
        shutil.rmtree(temp, ignore_errors=True)
        (book_dir(settings.audio_dir, job.book_id) / f"{job.id}.mp3.part").unlink(missing_ok=True)
    return True


def _settle(
    store: Store, job_id: str, to: str, code: str | None = None, msg: str | None = None
) -> None:
    _unless_cancelled(lambda: store.transition(job_id, to, code, msg))


def _unless_cancelled(action: Callable[[], None]) -> None:
    try:
        action()
    except AppError as err:
        if err.code != "INVALID_TRANSITION":  # already cancelled by the user
            raise


def _chapter_entries(chapters: list[Chapter], seconds: list[float]) -> list[ChapterEntry]:
    entries: list[ChapterEntry] = []
    start = 0.0
    for number, (chapter, length) in enumerate(zip(chapters, seconds, strict=True), start=1):
        entries.append(ChapterEntry(number, chapter.title, start, length))
        start += length
    return entries


def _timed_rows(chapters: list[Chapter], seconds: list[float]) -> list[ChapterRow]:
    return [
        ChapterRow(e.number, e.title, e.start_seconds, e.duration_seconds)
        for e in _chapter_entries(chapters, seconds)
    ]


def _publish_chapters(settings: Settings, job: Job, export_dir: Path) -> None:
    target = chapter_dir(settings.chapters_dir, job.book_id, job.id)
    target.parent.mkdir(parents=True, exist_ok=True)
    os.replace(export_dir, target)


def _remove_older_chapter_dirs(settings: Settings, job: Job) -> None:
    book_chapters = book_dir(settings.chapters_dir, job.book_id)
    if not book_chapters.is_dir():
        return
    for old in book_chapters.iterdir():
        if old.name != job.id:
            shutil.rmtree(old, ignore_errors=True)


def _remove_older_audio(settings: Settings, job: Job) -> None:
    out_dir = book_dir(settings.audio_dir, job.book_id)
    if not out_dir.is_dir():
        return
    for old in out_dir.glob("*.mp3"):  # includes a pre-S5 audiobook.mp3, now superseded
        if old.name != f"{job.id}.mp3":
            old.unlink(missing_ok=True)


def _sweep_unreferenced(store: Store, settings: Settings) -> None:
    """Remove job files and chapter folders that no completed job points to."""
    if not settings.chapters_dir.is_dir():
        return  # nothing published yet
    for out_dir in (d for d in settings.audio_dir.iterdir() if d.is_dir()):
        latest = store.latest_completed_job(out_dir.name)
        keep = latest.id if latest else None
        for f in out_dir.glob("*.mp3"):
            if f.name != "audiobook.mp3" and f.stem != keep:  # legacy file stays
                f.unlink(missing_ok=True)
    for book_chapters in (d for d in settings.chapters_dir.iterdir() if d.is_dir()):
        latest = store.latest_completed_job(book_chapters.name)
        keep = latest.id if latest else None
        for job_dir in (d for d in book_chapters.iterdir() if d.is_dir()):
            if job_dir.name != keep:
                shutil.rmtree(job_dir, ignore_errors=True)


def _convert(
    store: Store, engine: TtsEngine, settings: Settings, job: Job, temp: Path
) -> tuple[list[ChapterRow], float]:
    book = store.get_book(job.book_id)
    source = book_dir(settings.uploads_dir, job.book_id) / "source.md"
    chapters = parse_markdown(
        source.read_text(encoding="utf-8"), include_code=job.include_code_blocks
    )
    if not chapters:
        raise AppError("NO_TEXT", "Document has no speakable text.")
    chunks = chunk_chapters(chapters, settings.chunk_max_chars)
    temp.mkdir(parents=True)
    wav = temp / "book.wav"
    seconds = [0.0] * len(chapters)  # per chapter, silence included
    with WavSink(wav) as sink:
        for done, chunk in enumerate(chunks, start=1):
            if store.get_job(job.id).status == "cancelled":
                raise _CancelledError
            audio = engine.synthesize(chunk.text, job.voice_id, job.speed, job.language)
            sink.write(audio.samples, audio.rate)
            sink.silence(settings.silence_ms)
            length = len(audio.samples) / audio.rate + settings.silence_ms / 1000
            seconds[chunk.chapter_index] += length
            store.set_progress(job.id, done, len(chunks), chunk.chapter_title)
            beat(settings)
    out_dir = book_dir(settings.audio_dir, job.book_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    part = out_dir / f"{job.id}.mp3.part"
    beat(settings)
    encode_mp3(wav, part, job.bitrate_kbps, book.title, settings.ffmpeg_timeout_s)
    book_seconds = probe_mp3(part)
    export_dir = temp / "chapters"
    export_chapters(part, _chapter_entries(chapters, seconds), book_seconds, book.title, export_dir)
    if store.get_job(job.id).status == "cancelled":
        raise _CancelledError
    # Chapter folder first: it is served only once complete_job runs, so a failure
    # here leaves the previous audio in place.
    _publish_chapters(settings, job, export_dir)
    os.replace(part, out_dir / f"{job.id}.mp3")  # atomic publish
    return _timed_rows(chapters, seconds), book_seconds


def startup(store: Store, settings: Settings) -> None:
    """Recover from a previous worker that died mid-job."""
    store.fail_stale()
    for part in settings.audio_dir.glob("*/*.mp3.part"):
        part.unlink(missing_ok=True)
    _sweep_unreferenced(store, settings)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    settings = Settings.from_env()
    settings.ensure_dirs()
    store = Store(settings.db_path)
    startup(store, settings)
    engine = load_engine(settings)  # model loaded once per process
    log.info("worker ready")
    while True:
        beat(settings)
        if not run_pending(store, engine, settings):
            time.sleep(settings.poll_seconds)


if __name__ == "__main__":
    main()
