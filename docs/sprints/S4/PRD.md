# S4: Chapter export

Release `v0.4.0` · Branch `feature/s4-chapter-export` · Tasks: [TODO.md](TODO.md)
Plan: [ROADMAP.md](../../ROADMAP.md#sprints) · Workflow: [CLAUDE.md](../../../CLAUDE.md#21-project-mark2audio)

## Goal

Deliver FR-10: download each chapter as an MP3, and all chapters as one ZIP with a manifest. Built on the chapter boundaries stored in S3 ([D-027](../../DECISION.md#d-027--chapters-table-and-stored-durations)).

## In scope

- S4-R1 Chapter cut: each chapter is cut from the published book MP3 with stream copy (`-c copy`). No re-encode.
- S4-R2 Export runs in the worker. After the book MP3 is validated and before the job becomes `completed`, the worker writes `NN.mp3` per chapter, `manifest.json` and `chapters.zip` ([D-029](../../DECISION.md#d-029--chapter-export-built-by-the-worker-during-conversion)).
- S4-R3 Files for each job go to `data/chapters/{book_id}/{job_id}/`. The directory is built in temp space and published by rename. The latest completed job defines the current files. Older job directories are removed after completion.
- S4-R4 If export fails, the job fails with `CHAPTER_EXPORT_FAILED`. Nothing is published, and previously published files stay.
- S4-R5 API: `GET /books/{book_id}/chapters/{number}.mp3` (`audio/mpeg`) and `GET /books/{book_id}/chapters.zip` (`application/zip`). Book detail gains `chapter_files_ready` (boolean).
- S4-R6 UI: a download link per chapter, a ZIP link, and the text "Reconvert this book to create chapter files." when files are not ready.
- S4-R7 Delete removes the book's chapter directories.
- S4-R8 Docs: ARCHITECTURE (storage, endpoints, pipeline, error codes), DESIGN, README, ROADMAP (FR-10 Built, S4 Done), STRUCTURE via `make tree`.

### Manifest

`manifest.json` holds `book_title`, `total_duration_seconds` and `chapters`. Each chapter entry has `number`, `title`, `file` (`NN.mp3`), `start_seconds` and `duration_seconds`. Titles are display metadata only. File names are numeric (ARCHITECTURE file-safety rule 2).

### ZIP

Stored, not compressed. Entries: `NN.mp3` for each chapter, plus `manifest.json`.

## Out of scope

- Export on request, or as a separate job type. That needs a schema change and breaks API rule 10.
- Chapter player or navigation UI.
- Per-chapter download links in the web UI. S4 shows the ZIP link only; per-chapter links move to S5.
- A manifest endpoint. The manifest is inside the ZIP.
- ZIP compression. Formats other than MP3.
- Chapter files for books converted before S4 without a reconversion.
- Retention, cleanup beyond delete, and retry as a new job (S7).
- Changes to job states or to the schema.

## Decisions

- [D-029](../../DECISION.md#d-029--chapter-export-built-by-the-worker-during-conversion): export is built by the worker during conversion. Refines D-027.
- Cuts snap to MP3 frame boundaries. Chapter durations stay the sample-based values from D-027, so a cut can differ from its stored duration by up to about one MP3 frame at each boundary.

## Behaviour

- A chapter number that is not in the book returns 404 `CHAPTER_NOT_FOUND`.
- A book without ready files (never reconverted, or no completed job) returns 404 `CHAPTER_FILES_MISSING` on both endpoints.
- A job cancelled during export publishes nothing and keeps previous files.
- A crash after publish but before `complete_job` leaves an orphan directory. It is removed at the next completion or when the book is deleted.

## Acceptance

- Every behaviour above has a test that fails without it.
- A real-model conversion of a book with at least 3 chapters: every chapter MP3 probes valid, the ZIP lists every entry, and manifest durations sum to the book duration within 0.1 s per chapter.
- Manual check in Compose: play one chapter file and open the ZIP.
- Reconversion replaces the files. Delete removes them.
- A book converted before S4 shows the hint. Reconversion clears it.
- `make lint typecheck test` and `make ci` pass. Coverage stays at or above 80%.
- Docs match behaviour. No fact appears in two docs.

## Risks

- Disk: about 3 times the book MP3 size per book (chapter MP3s plus ZIP). Retention is S7. If this is too large before S7, dropping the per-chapter files needs a new decision.
- Conversion takes longer by the copy time of all chapters. Measured in T8.
- Export failure fails the whole conversion. This is intentional: `completed` means all output exists.
- FFmpeg tests need `ffmpeg` in CI. Check `ci.yml` in T1. If it is missing, install it in CI rather than skipping the tests.
- Chapter sums can differ slightly from the book length (MP3 padding).
- Free plan: no branch protection ([D-007](../../DECISION.md#d-007--branching-and-releases)).
