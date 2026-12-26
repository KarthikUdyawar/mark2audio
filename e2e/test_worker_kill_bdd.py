"""BDD steps for the worker-kill scenario. Needs the stack running (`make up`) and the real model."""

from __future__ import annotations

import json
import time
import urllib.request
import uuid
from collections.abc import Callable, Iterator
from typing import Any, TypeVar

import pytest
from playwright.sync_api import Page, sync_playwright
from pytest_bdd import given, parsers, scenarios, then, when

from e2e.chaos import API, BASE, DATA, job_status, kill_worker_while_processing

scenarios("features/worker_kill.feature")

T = TypeVar("T")
TERMINAL = {"completed", "failed", "cancelled"}


def _get(path: str) -> Any:
    with urllib.request.urlopen(f"{API}{path}", timeout=10) as r:
        return json.load(r)


def _bytes(path: str) -> bytes:
    with urllib.request.urlopen(f"{API}{path}", timeout=30) as r:
        return bytes(r.read())


def _until(check: Callable[[], T | None], timeout: float = 120.0) -> T:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = check()
        if value is not None:
            return value
        time.sleep(0.5)
    raise AssertionError("timed out waiting for the app state")


def _latest(book_id: str) -> dict[str, Any] | None:
    return _get(f"/books/{book_id}")["latest_job"]  # type: ignore[no-any-return]


def _completed_job(book_id: str) -> str | None:
    job = _latest(book_id)
    return job["id"] if job and job["status"] == "completed" else None


def _new_job(book_id: str, previous: str) -> str | None:
    job = _latest(book_id)
    return job["id"] if job and job["id"] != previous else None


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


@pytest.fixture
def page() -> Iterator[Page]:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser.new_page()
        browser.close()


@given(parsers.parse('a book "{name}" is converted and its audio is saved'))
def given_converted(page: Page, ctx: dict[str, Any], tmp_path: Any, name: str) -> None:
    md = tmp_path / name
    heading = (
        f"Chaos {uuid.uuid4().hex[:8]}"  # unique title, so each run finds its own book
    )
    body = " ".join(f"Sentence number {i} of the chaos book." for i in range(60))
    md.write_text(f"# {heading}\n\n{body}\n", encoding="utf-8")
    page.goto(BASE)
    page.set_input_files("#file", str(md))
    book_id = _until(
        lambda: next(
            (b["id"] for b in _get("/books") if b["original_filename"] == name), None
        )
    )
    title = _get(f"/books/{book_id}")[
        "title"
    ]  # library shows the first heading, not the filename
    page.locator("#books button", has_text=title).click()
    page.click("#go")
    ctx.update(name=name, book=book_id, title=title)
    ctx["first_job"] = _until(lambda: _completed_job(book_id))
    ctx["first_audio"] = _bytes(f"/books/{book_id}/audio")


@when("the book is reconverted and the worker is killed at a random moment")
def when_reconvert_and_kill(page: Page, ctx: dict[str, Any]) -> None:
    page.locator("#books button", has_text=ctx["title"]).click()
    page.click("#go")
    job_id: str = _until(lambda: _new_job(ctx["book"], ctx["first_job"]))
    ctx["job"] = job_id
    assert kill_worker_while_processing(job_id), "kill missed: the job finished first"


@when("the worker is started again")
def when_worker_back(ctx: dict[str, Any]) -> None:
    _until(
        lambda: job_status(ctx["job"]) if job_status(ctx["job"]) in TERMINAL else None
    )


@then("the audio still downloads byte-identical to the saved copy")
def then_audio_same(ctx: dict[str, Any]) -> None:
    assert _bytes(f"/books/{ctx['book']}/audio") == ctx["first_audio"]


@then("no partial audio file is left on disk")
def then_no_part(ctx: dict[str, Any]) -> None:
    folder = DATA / "audio" / ctx["book"]
    _until(lambda: True if not list(folder.glob("*.mp3.part")) else None)


@then(parsers.parse('the latest job is "{status}" with code "{code}"'))
def then_job_state(ctx: dict[str, Any], status: str, code: str) -> None:
    job = _get(f"/jobs/{ctx['job']}")
    assert job["status"] == status
    assert job["error"] is not None
    assert job["error"]["code"] == code
