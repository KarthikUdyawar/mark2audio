"""Chapter manifest and ZIP packaging. Titles are display data only; file names are numeric."""

import json
import zipfile
from dataclasses import dataclass
from pathlib import Path

from app.encoder import cut_mp3, probe_mp3
from app.errors import AppError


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


def export_chapters(
    book_mp3: Path,
    chapters: list[ChapterEntry],
    total_duration_seconds: float,
    book_title: str,
    out_dir: Path,
) -> None:
    """Write NN.mp3 per chapter, manifest.json and chapters.zip; the first bad chapter fails all."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mp3_files: list[Path] = []
    for chapter in chapters:
        target = out_dir / chapter_file_name(chapter.number)
        try:
            cut_mp3(book_mp3, target, chapter.start_seconds, chapter.duration_seconds)
            probe_mp3(target)
        except AppError as exc:
            raise AppError("CHAPTER_EXPORT_FAILED", "Chapter export failed.", 500) from exc
        mp3_files.append(target)
    manifest = build_manifest(book_title, total_duration_seconds, chapters)
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2)
    (out_dir / "manifest.json").write_text(manifest_text, encoding="utf-8")
    write_chapter_zip(out_dir / "chapters.zip", mp3_files, manifest)
