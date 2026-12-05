import io
import shutil
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.config import Settings
from app.store import Store
from app.tts import FakeTts
from app.worker import run_pending

MD = b"# My Book\nHello there. Second sentence.\n\n# Part Two\nMore text.\n"
CONVERT = {"voice_id": "fake_a", "language": "en-us", "speed": 1.0, "bitrate_kbps": 128}


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings, FakeTts()))


def upload(client: TestClient) -> str:
    res = client.post("/api/v1/books/upload", files={"file": ("b.md", MD, "text/markdown")})
    assert res.status_code == 201, res.text
    return str(res.json()["id"])


def upload_and_convert(client: TestClient, settings: Settings, store: Store) -> str:
    book_id = upload(client)
    res = client.post(f"/api/v1/books/{book_id}/convert", json=CONVERT)
    assert res.status_code == 202, res.text
    run_pending(store, FakeTts(), settings)
    return book_id


def test_chapter_downloads_after_conversion(
    client: TestClient, settings: Settings, store: Store
) -> None:
    book_id = upload_and_convert(client, settings, store)
    mp3 = client.get(f"/api/v1/books/{book_id}/chapters/1.mp3")
    assert mp3.status_code == 200 and mp3.headers["content-type"] == "audio/mpeg"
    archive = client.get(f"/api/v1/books/{book_id}/chapters.zip")
    assert archive.status_code == 200 and archive.headers["content-type"] == "application/zip"
    names = zipfile.ZipFile(io.BytesIO(archive.content)).namelist()
    assert sorted(names) == ["01.mp3", "02.mp3", "manifest.json"]


def test_index_page_links_zip_and_reconvert_hint() -> None:
    page = Path(__file__).resolve().parents[1] / "app" / "static" / "index.html"
    html = page.read_text(encoding="utf-8")
    assert "/chapters.zip" in html
    assert "Reconvert this book to create chapter files." in html


def test_downloads_report_missing_files_before_conversion(client: TestClient) -> None:
    book_id = upload(client)
    for path in (
        f"/api/v1/books/{book_id}/chapters/1.mp3",
        f"/api/v1/books/{book_id}/chapters.zip",
    ):
        res = client.get(path)
        assert res.status_code == 404
        assert res.json()["error"]["code"] == "CHAPTER_FILES_MISSING"
    assert client.get(f"/api/v1/books/{book_id}").json()["chapter_files_ready"] is False


def test_unknown_chapter_number_is_not_found(
    client: TestClient, settings: Settings, store: Store
) -> None:
    book_id = upload_and_convert(client, settings, store)
    res = client.get(f"/api/v1/books/{book_id}/chapters/9.mp3")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "CHAPTER_NOT_FOUND"


def test_detail_reports_ready_after_conversion(
    client: TestClient, settings: Settings, store: Store
) -> None:
    book_id = upload_and_convert(client, settings, store)
    assert client.get(f"/api/v1/books/{book_id}").json()["chapter_files_ready"] is True


def test_removed_chapter_files_report_missing(
    client: TestClient, settings: Settings, store: Store
) -> None:
    book_id = upload_and_convert(client, settings, store)
    shutil.rmtree(settings.chapters_dir / book_id)
    res = client.get(f"/api/v1/books/{book_id}/chapters/1.mp3")
    assert res.json()["error"]["code"] == "CHAPTER_FILES_MISSING"
    assert client.get(f"/api/v1/books/{book_id}").json()["chapter_files_ready"] is False
