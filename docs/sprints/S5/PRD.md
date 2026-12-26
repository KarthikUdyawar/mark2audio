# S5: Crash and failure recovery

Release `v0.5.0` · Branch `feature/s5-crash-recovery` (docs on `docs/s5-plan`) · Tasks: [TODO.md](TODO.md)
Plan: [ROADMAP.md](../../ROADMAP.md#sprints) · Workflow: [CLAUDE.md](../../../CLAUDE.md#21-project-mark2audio)

## Goal

A crash or failure never leaves a job, or the audio and chapter files it serves, in an inconsistent state. Whether a job fails, is cancelled, or the worker is killed, the database describes the job accurately, the previously published audio stays intact, and incomplete output is never served.

## Root cause

The worker publishes into fixed paths (`audiobook.mp3`, `chapters/{book}/{job}`) before `complete_job` commits. Any crash or cancel in that window leaves the files ahead of the database. Atomic `os.replace` protects each file, not the pair.

Two windows today:

- Crash after `os.replace(part, audiobook.mp3)` and before `complete_job`: the file is new, the DB still says the old job is completed.
- Cancel after the swap: `_unless_cancelled` swallows the `INVALID_TRANSITION`, so the job ends `cancelled` while the new file is served.

## Design

Never overwrite a served file. Each job writes its own files. The served output is whichever job `Store.latest_completed_job(book_id)` returns. No schema change.

```mermaid
sequenceDiagram
    participant W as Worker
    participant FS as Disk
    participant DB as SQLite
    W->>FS: encode into temp, then rename to audio/{book}/{job}.mp3
    W->>FS: export chapters to chapters/{book}/{job}/
    W->>DB: complete_job (the commit point)
    W->>FS: remove files of older jobs
    Note over W,DB: A crash before the commit leaves only unreferenced files, which the startup sweep removes.
```

- Served audio and chapter files are located through the latest completed job.
- A crash or cancel before the commit leaves the previous output as the served one.
- Files of older jobs are removed only after the commit.
- The startup sweep removes files that no completed job references, and stale `.part` files.

## In scope

- S5-R1 Per-job audio path `audio/{book}/{job}.mp3`. The worker encodes to `{job}.mp3.part` beside it and renames into place, so the rename stays on one filesystem.
- S5-R2 Audio and chapter endpoints resolve files through `latest_completed_job`.
- S5-R3 A failed FFmpeg run, a failed export or a cancel keeps the previous served output unchanged. While the latest job is failed, `/books/{id}/audio` still serves the last completed audio, and book detail reports `audio_ready`.
- S5-R4 Worker start removes `.part` files and any job file or chapter directory that no completed job references. Stale `processing` jobs still fail with `WORKER_RESTARTED` (existing `fail_stale`).
- S5-R5 On completion, the worker removes older job files and chapter directories. Delete removes all of a book's output.
- S5-R6 Books converted before S5 keep playing. The endpoint falls back to legacy `audiobook.mp3` when the latest completed job has no file. The startup sweep never removes a legacy file. A completed job removes it as superseded.
- S5-R7 Docs: ARCHITECTURE (publish order, sweep, error paths), DECISION D-030, ROADMAP (S5 Done, scope moved), README troubleshooting for orphan files.

## Out of scope

- Malformed or huge Markdown, `phonemizer` warnings, the `HEAD /books/{id}/audio` 404: S6 or later.
- Host header check, CSP, upload and path review: separate security sprint.
- Per-chapter download links in the UI: unscheduled.
- Retention policy and retry as a new job: S7.
- SQLite backup procedure: S7.
- Makefile and CI housekeeping (`edit.py` default test, `make ci` docker auth, `backups/`): separate chore branch.

## Decisions

- [D-030](../../DECISION.md#d-030--per-job-output-files-with-the-latest-completed-job-as-pointer): per-job files, with the latest completed job as the pointer. Refines D-029.

## Behaviour

- A kill during encode leaves no `.part` file after the next worker start, and the job is `failed` with `WORKER_RESTARTED`.
- A non-zero FFmpeg exit fails the job with its existing code. The served audio and chapters are byte-identical to before.
- A cancel at any point publishes nothing that is served. The served output stays the previous one.
- A crash after the file is written and before the commit leaves an orphan file. It is removed at the next worker start.
- After a successful reconversion, only the new job's files exist.
- Delete removes all output for the book.

## Acceptance

- Every behaviour above has a test that fails without the fix.
- Failure tests use real FFmpeg fixtures where the code path touches FFmpeg. The kill test runs the worker in a subprocess and kills it during encode.
- `make e2e` passes against the Compose stack with the real model: a kill during a reconversion leaves the first audio downloadable and unchanged, with no partial file.
- Pre-S5 book plays through the legacy fallback. Reconversion creates the per-job file.
- `make lint typecheck test` and `make ci` pass. Coverage stays at or above 80%.
- Docs match behaviour. No fact appears in two docs.

## Risks

- Disk: a failed or cancelled job can leave a file until the next worker start. Bounded by one file per book until then.
- Legacy fallback adds a code path. Remove it when S7 retention lands.
- `fail_stale` runs only at worker start, so a dead worker's `processing` job stays `processing` until restart. Documented, not changed here.
- Kill tests are timing-sensitive. Use a fixture that encodes long enough, and wait for the `.part` file to appear before killing.
