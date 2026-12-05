from pathlib import Path

import numpy as np
import pytest

from app.encoder import WavSink, encode_mp3, probe_mp3
from app.errors import AppError
from app.export import ChapterEntry, export_chapters

CHAPTERS = [
    ChapterEntry(number=1, title="A", start_seconds=0.0, duration_seconds=1.0),
    ChapterEntry(number=2, title="B", start_seconds=1.0, duration_seconds=2.0),
]


def make_book_mp3(path: Path, seconds: float) -> None:
    rate = 24000
    wav = path.with_suffix(".wav")
    with WavSink(wav) as sink:
        sink.write(np.sin(np.linspace(0, 440, int(rate * seconds))).astype(np.float32), rate)
    encode_mp3(wav, path, 128, "Book")


def test_export_writes_chapter_files_manifest_and_zip(tmp_path: Path) -> None:
    book = tmp_path / "book.mp3"
    make_book_mp3(book, 4.0)
    out = tmp_path / "job"
    export_chapters(book, CHAPTERS, 3.0, "My Book", out)
    names = sorted(p.name for p in out.iterdir())
    assert names == ["01.mp3", "02.mp3", "chapters.zip", "manifest.json"]
    assert abs(probe_mp3(out / "02.mp3") - 2.0) < 0.1


def test_export_fails_on_garbage_source(tmp_path: Path) -> None:
    book = tmp_path / "book.mp3"
    book.write_bytes(b"not audio" * 100)
    with pytest.raises(AppError) as err:
        export_chapters(book, CHAPTERS, 3.0, "My Book", tmp_path / "job")
    assert err.value.code == "CHAPTER_EXPORT_FAILED"


def test_export_fails_when_a_chapter_is_past_the_end(tmp_path: Path) -> None:
    book = tmp_path / "book.mp3"
    make_book_mp3(book, 3.0)
    past_end = [ChapterEntry(number=1, title="Past end", start_seconds=10.0, duration_seconds=1.0)]
    with pytest.raises(AppError) as err:
        export_chapters(book, past_end, 3.0, "My Book", tmp_path / "job")
    assert err.value.code == "CHAPTER_EXPORT_FAILED"
