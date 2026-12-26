# S5: Tasks

One commit per task. Goal and acceptance: [PRD.md](PRD.md). "Test first" means the red run is pasted before the fix. Commit only after the user says go.

- [x] T0 Docs: this PRD and TODO, D-030, ROADMAP S5 "In progress" and the scope moved out, first commit on this branch
- [x] T1 Per-job audio path: worker encodes to temp and renames to `audio/{book}/{job}.mp3`. Test: a completed job leaves no `audiobook.mp3` (test first)
- [x] T2 Serve through the pointer: audio and chapter endpoints resolve files via `latest_completed_job`. Legacy fallback to `audiobook.mp3`. Test: a new running job does not change what is served (test first)
- [x] T3 Failed and cancelled jobs keep output: FFmpeg non-zero exit, export failure and cancel after encode each leave the served file byte-identical. Test: cancel after encode publishes nothing served (test first)
- [x] T4 Kill during encode: worker subprocess killed mid-encode. Next start removes the `.part` file and the job is `failed` with `WORKER_RESTARTED`. Test: real kill, real FFmpeg fixture (test first)
- [x] T5 Startup sweep and cleanup: remove unreferenced job files and chapter dirs at worker start. On completion remove older job files. Delete removes all book output. Legacy file never removed. Test: orphan from a crashed commit is removed (test first)
- [x] T6 Review sprint diff (CLAUDE section 18), fix findings
- [ ] T7 Browser and chaos e2e test (`make e2e`) replaces the manual Compose check and passes. Docs: ARCHITECTURE and D-030 done; README and ROADMAP S5 Done pending. PR to `develop`, release PR to `main`, tag `v0.5.0`, GitHub release, handoff

Cut line: if the sprint runs long, T4 stays and the sweep is limited to `.part` files. The orphan-file sweep moves to S6 with its own test. The pointer work (T1, T2) is not cut.

## Next actions

- [ ] Push `feature/s5-crash-recovery` and open the PR to `develop`
- [ ] Finish README and ROADMAP S5 Done, then the release PR to `main`, tag `v0.5.0`, GitHub release, handoff
