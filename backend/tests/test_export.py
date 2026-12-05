import json
import zipfile
from pathlib import Path

from app.export import ChapterEntry, build_manifest, write_chapter_zip


def test_manifest_numbers_files_and_keeps_titles_as_data() -> None:
    chapters = [
        ChapterEntry(number=1, title="Intro", start_seconds=0.0, duration_seconds=2.5),
        ChapterEntry(number=2, title='Part "Two"', start_seconds=2.5, duration_seconds=4.0),
    ]
    manifest = build_manifest("My Book", 6.5, chapters)
    assert manifest == {
        "book_title": "My Book",
        "total_duration_seconds": 6.5,
        "chapters": [
            {
                "number": 1,
                "title": "Intro",
                "file": "01.mp3",
                "start_seconds": 0.0,
                "duration_seconds": 2.5,
            },
            {
                "number": 2,
                "title": 'Part "Two"',
                "file": "02.mp3",
                "start_seconds": 2.5,
                "duration_seconds": 4.0,
            },
        ],
    }


def test_chapter_zip_stores_files_uncompressed(tmp_path: Path) -> None:
    mp3 = tmp_path / "01.mp3"
    mp3.write_bytes(b"ID3" * 100)
    out = tmp_path / "chapters.zip"
    write_chapter_zip(out, [mp3], {"book_title": "B"})
    with zipfile.ZipFile(out) as z:
        assert sorted(z.namelist()) == ["01.mp3", "manifest.json"]
        assert all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist())
        assert z.read("01.mp3") == mp3.read_bytes()
        assert json.loads(z.read("manifest.json")) == {"book_title": "B"}
