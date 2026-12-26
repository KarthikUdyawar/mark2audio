# S4: Tasks

One commit per task. Goal and acceptance: [PRD.md](PRD.md). "Test first" means the red run is pasted before the fix.

- [x] T0 Docs: this PRD and TODO, D-029, ROADMAP S4 "In progress", S3 T13 ticked (PRs #7 and #8, merge `bf53269`, tag `v0.3.0`, GitHub release), CLAUDE.md release step 5 and test levels
- [x] T1 Chapter cut: `cut_mp3(src, dst, start_seconds, duration_seconds)` builds an FFmpeg argument list with `-c copy`. Real-FFmpeg test cuts a fixture and probes the result (test first)
- [x] T2 Manifest and ZIP: `build_manifest(...)` returns the JSON object. `write_chapter_zip(...)` stores `NN.mp3` and `manifest.json` uncompressed (test first)
- [x] T3 Export pipeline: `export_chapters(...)` writes all chapter files and the manifest into a temp directory and validates each file with `probe_mp3`. It fails on the first bad file (test first)
- [x] T4 Worker: call export before `complete_job`. Publish one directory per job. `CHAPTER_EXPORT_FAILED` on failure. Cancel check before publish. Remove older job directories after completion. Test: a failed export keeps previous files (test first)
- [x] T5 Storage and delete: `storage.chapter_dir(book_id, job_id)` with UUID checks and containment. `Store.latest_completed_job(book_id)`. Delete removes `data/chapters/{book_id}` (test first)
- [x] T6 API: two endpoints, `chapter_files_ready` on book detail, error codes, typed OpenAPI (test first)
- [x] T7 UI: ZIP link and reconvert hint (per-chapter links cut to S5)
- [x] T8 Real-model check through Compose: convert a multi-chapter book, probe each file, open the ZIP, play one chapter, reconvert (files replaced), delete (files removed). Measure the time added per conversion. Record in ARCHITECTURE with the date
  - Done 2026-12-05 (real Kokoro, Compose): 3-chapter convert, ZIP with 01-03.mp3 and manifest.json, probes match manifest within MP3 frame snap; reconvert completed 6/6 in 4 s wall time with files replaced; delete returned 204 and the chapter folder is gone from disk.
  - Listened to 01.mp3 with ffplay (2026-12-05). Added cost is total reconvert time only; export share not isolated. ARCHITECTURE record goes in T9.
- [x] T9 Docs: ARCHITECTURE, DESIGN, ROADMAP (FR-10 Built), `make tree`. README needed no change. S4 Done moves to T11.
- [x] T10 Review sprint diff (CLAUDE section 18), fix findings. Fixed: publish order (0b02f0c), FFmpeg out-of-space to DISK_FULL (c4b709c). Known, not fixed: export does not beat the worker heartbeat; cut_mp3 argument list is hand-formatted.
- [x] T11 PR to `develop` (#9), release PR to `main` (#10), tag `v0.4.0` on `ac3c9af`, GitHub release. Handoff: S5 is next (ROADMAP Planned scope).

Cut line: if the sprint runs long, T7 shows the ZIP link only, and per-chapter links move to S5. The API stays.

## Next actions

- [ ] T0 docs commit first. Check `ci.yml` for FFmpeg before T1.
