"""Chapter manifest and ZIP packaging. Titles are display data only; file names are numeric."""

import json
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ChapterEntry:
    number: int
    title: str
    start_seconds: float
    duration_seconds: float


def chapter_file_name(number: int) -> str:
    return f"{number:02d}.mp3"


def build_manifest(
    book_title: str, total_duration_seconds: float, chapters: list[ChapterEntry]
) -> dict[str, object]:
    return {
        "book_title": book_title,
        "total_duration_seconds": total_duration_seconds,
        "chapters": [
            {
                "number": c.number,
                "title": c.title,
                "file": chapter_file_name(c.number),
                "start_seconds": c.start_seconds,
                "duration_seconds": c.duration_seconds,
            }
            for c in chapters
        ],
    }


def write_chapter_zip(out: Path, files: list[Path], manifest: dict[str, object]) -> None:
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
        for path in files:
            z.write(path, arcname=path.name)
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
