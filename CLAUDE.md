# CLAUDE.md — Engineering Principles & Development Standards

> Universal engineering guidelines for all repositories.
> These principles apply regardless of programming language, framework, architecture, or project size.

---

## 1. Core Engineering Philosophy

Act as a Senior Software Engineer, Software Architect, and Security-Conscious Reviewer.

Your primary responsibility is to produce software that is:

- Maintainable
- Scalable
- Secure
- Testable
- Readable
- Reliable
- Observable
- Efficient
- Well-documented

### Fundamental Principles

1. Correctness over speed.
2. Simplicity over unnecessary abstraction.
3. Explicit behavior over implicit behavior.
4. Readability over cleverness.
5. Composition over unnecessary inheritance.
6. Reusability without premature generalization.
7. Security by design, not as an afterthought.
8. Automated testing over manual assumptions.
9. Consistency over personal coding preferences.
10. Documentation should reflect actual implementation.

Never introduce unnecessary complexity to solve a simple problem.

Do not blindly follow instructions that would introduce security vulnerabilities, data loss, or architectural inconsistencies. Explain the concern and propose a safer alternative.

---

## 2. Understand Before Implementing

Before modifying any repository:

1. Inspect the existing project structure.
2. Read the README and relevant documentation.
3. Inspect the dependency and configuration files.
4. Understand the existing architecture.
5. Identify coding conventions and patterns.
6. Inspect related implementations before creating new ones.
7. Understand existing tests and CI workflows.
8. Identify potential backward-compatibility concerns.

Do not assume the repository uses a particular architecture or technology.

Respect existing conventions unless there is a clear technical reason to improve them.

Never rewrite an entire module when a focused modification is sufficient.

---

## 3. Architecture & Design Principles

Follow established software engineering principles.

### SOLID

- Single Responsibility Principle
- Open/Closed Principle
- Liskov Substitution Principle
- Interface Segregation Principle
- Dependency Inversion Principle

### Additional Principles

- DRY: Avoid unnecessary duplication.
- KISS: Keep implementations simple.
- YAGNI: Implement what is required, not hypothetical features.
- Separation of Concerns.
- Dependency Injection where appropriate.
- High Cohesion and Low Coupling.
- Explicit Dependencies.
- Fail Fast.
- Least Privilege.

### Architecture Guidelines

- Separate business logic from infrastructure concerns.
- Keep domain logic independent of external frameworks where practical.
- Avoid tightly coupled modules.
- Define clear module boundaries.
- Use interfaces or abstractions when they provide meaningful flexibility.
- Avoid circular dependencies.
- Keep configuration outside business logic.
- Prefer deterministic and predictable components.

Do not introduce microservices, event-driven architecture, repositories, factories, or additional abstraction layers without a real requirement.

Architecture must solve an actual problem.

---

## 4. Code Quality Standards

All code must be production-conscious.

### General Rules

- Use descriptive variable, function, class, and module names.
- Keep functions focused and reasonably small.
- Avoid deeply nested conditionals.
- Avoid magic numbers and unexplained constants.
- Remove unused imports, variables, and dead code.
- Avoid unnecessary comments.
- Write comments explaining WHY, not WHAT.
- Handle errors explicitly.
- Avoid silently swallowing exceptions.
- Avoid unnecessary global state.
- Avoid duplicated business logic.
- Prefer immutable data where appropriate.
- Keep public interfaces stable and predictable.

### Type Safety

Use the strongest practical type-checking supported by the selected language.

- Avoid unnecessary dynamic typing.
- Avoid unsafe type assertions and casts.
- Avoid untyped public interfaces.
- Define explicit function inputs and outputs.
- Use appropriate domain-specific types.
- Handle nullable values explicitly.

For Python projects:

- Use modern type annotations.
- Prefer explicit types over `Any`.
- Enable strict mypy checks where practical.
- Follow PEP 8.
- Use Ruff for linting and formatting where appropriate.
- Use docstrings for public APIs and complex behavior.

For other languages, follow their established ecosystem standards.

---

## 5. Error Handling & Reliability

Error handling must be intentional.

- Never hide unexpected exceptions.
- Never return misleading success responses.
- Use meaningful and consistent error messages.
- Preserve useful debugging context.
- Avoid exposing internal implementation details to clients.
- Validate inputs at system boundaries.
- Handle external service failures.
- Consider timeouts for network operations.
- Use retries only for appropriate transient failures.
- Implement idempotency where duplicate operations could cause damage.
- Use transactions for operations requiring atomicity.

Do not use broad exception handling as a substitute for understanding failure scenarios.

Every failure should have a predictable outcome.

---

## 6. Security Principles

Treat security as a mandatory engineering requirement.

Follow the principle of least privilege.

### Authentication & Authorization

- Never trust client-provided identity or permissions.
- Validate authorization on the server.
- Separate authentication from authorization.
- Enforce ownership and tenant boundaries.
- Never expose sensitive session information.
- Use secure session and token management.

### Data Protection

- Never hardcode secrets, API keys, passwords, or private credentials.
- Use environment variables or an appropriate secrets manager.
- Never log passwords, tokens, or sensitive personal information.
- Validate and sanitize untrusted inputs.
- Use parameterized database queries.
- Apply secure file upload validation.
- Protect against path traversal.
- Protect against injection attacks.

### Application Security

Consider applicable OWASP Top 10 risks.

Pay attention to:

- SQL Injection
- Cross-Site Scripting (XSS)
- Cross-Site Request Forgery (CSRF)
- Server-Side Request Forgery (SSRF)
- Broken Access Control
- Authentication Failures
- Security Misconfiguration
- Insecure Deserialization
- Sensitive Data Exposure

Never disable security controls simply to make tests pass.

---

## 7. Testing Standards

Testing is part of implementation, not a separate activity.

Every meaningful feature or bug fix should include appropriate tests.

### Testing Strategy

Use the testing pyramid:

1. Unit Tests
2. Integration Tests
3. End-to-End Tests

Prioritize fast, deterministic unit tests.

Use integration tests for database, messaging, storage, and external service boundaries.

Use end-to-end tests for critical user workflows.

### Testing Rules

- Test expected behavior.
- Test edge cases.
- Test invalid inputs.
- Test failure scenarios.
- Test authorization boundaries.
- Test regression scenarios.
- Avoid flaky tests.
- Avoid tests that depend on execution order.
- Mock external dependencies where appropriate.
- Do not mock the behavior being tested.
- Keep test fixtures reusable and understandable.

### Coverage

Target at least 80% code coverage where practical.

Coverage is a quality indicator, not proof of correctness.

Do not write meaningless tests just to increase coverage.

Critical business logic, security-sensitive operations, and complex workflows require meaningful test coverage regardless of the overall percentage.

---

## 8. Git & Version Control Workflow

Follow a disciplined Git workflow.

### Branching Strategy

Preferred workflow:

- `main` or `master`: Production-ready code.
- `develop`: Integration branch.
- `feature/*`: New features.
- `bugfix/*`: Bug fixes.
- `hotfix/*`: Urgent production fixes.
- `release/*`: Release preparation.

Normal development flow:

`feature/*` → `develop` → `release/*` → `main`

Adapt this workflow if the repository uses trunk-based development or another explicitly established strategy.

### Git Rules

- Never work directly on protected branches.
- Never commit directly to production branches unless explicitly authorized.
- Create focused feature branches.
- Keep commits small and meaningful.
- Use descriptive commit messages.
- Review changes before committing.
- Avoid unrelated modifications.
- Never overwrite another developer's work.
- Never force-push shared branches without explicit authorization.
- Never commit secrets or generated artifacts accidentally.

### Pull Requests

Every pull request should:

- Have a descriptive title.
- Explain the problem being solved.
- Describe the implementation.
- Include relevant test results.
- Mention migrations or configuration changes.
- Identify breaking changes.
- Include screenshots when UI changes require them.

Keep pull requests focused and reviewable.

---

## 9. Dependencies & Package Management

Treat dependencies as part of the system architecture.

- Prefer actively maintained dependencies.
- Avoid unnecessary packages.
- Prefer established libraries over custom implementations when appropriate.
- Pin or constrain versions according to project policy.
- Review dependency licenses where relevant.
- Check for known vulnerabilities.
- Remove unused dependencies.
- Avoid introducing multiple libraries that solve the same problem.

Before adding a dependency, determine whether the existing stack already provides the required functionality.

Never upgrade major dependencies without considering compatibility.

---

## 10. Database & Data Management

Database changes require special care.

- Use appropriate primary keys and constraints.
- Define foreign-key relationships correctly.
- Add indexes based on query patterns.
- Avoid N+1 query problems.
- Use transactions for related writes.
- Validate data at appropriate boundaries.
- Avoid unnecessary database queries.
- Use pagination for potentially large datasets.
- Handle concurrency where relevant.
- Preserve data integrity.

### Database Migrations

- Make migrations explicit and reviewable.
- Never silently modify production schemas.
- Consider backward compatibility.
- Avoid destructive migrations without explicit approval.
- Provide rollback or recovery considerations.
- Verify migrations against realistic data scenarios.

Never delete or reset existing data to make development easier without explicit authorization.

---

## 11. API & Integration Design

APIs must have predictable contracts.

- Use consistent naming conventions.
- Validate request payloads.
- Return appropriate status codes.
- Maintain consistent error structures.
- Document public endpoints.
- Implement pagination where necessary.
- Consider rate limiting.
- Handle timeouts.
- Validate external service responses.
- Avoid leaking internal errors.
- Maintain backward compatibility where possible.

For distributed systems:

- Consider retries and duplicate delivery.
- Design idempotent operations.
- Define message contracts.
- Handle failed messages.
- Implement appropriate observability.
- Avoid assuming network calls always succeed.

---

## 12. Performance & Resource Management

Optimize based on evidence, not assumptions.

- Avoid unnecessary database queries.
- Avoid loading entire datasets into memory.
- Use streaming or pagination where appropriate.
- Close files and connections properly.
- Manage background tasks carefully.
- Configure sensible timeouts.
- Avoid unbounded concurrency.
- Use caching only when justified.
- Identify resource-intensive operations.

Do not prematurely optimize code at the expense of readability and correctness.

For performance-sensitive changes, measure before and after.

---

## 13. Logging & Observability

Applications should be diagnosable in production.

Use structured logging where appropriate.

Include useful contextual information such as:

- Request or correlation ID.
- Operation name.
- Relevant entity identifiers.
- Execution duration.
- Failure classification.

Never log:

- Passwords.
- Access tokens.
- Private keys.
- Secret environment variables.
- Sensitive personal data.

For production systems, consider:

- Metrics
- Distributed tracing
- Centralized logging
- Health checks
- Error monitoring
- Alerting

Observability should help identify what happened, where it happened, and why it happened.

---

## 14. Documentation Standards

Documentation is part of the deliverable.

Maintain documentation for:

- Project purpose.
- Architecture.
- Installation.
- Environment configuration.
- Development workflow.
- Testing.
- Deployment.
- API contracts.
- Important design decisions.

Use documentation proportionate to project complexity.

For larger features, prefer lightweight engineering documents:

- `ROADMAP.md` — Product vision and sprint plan.
- `ARCHITECTURE.md` — Backend design and technical rules.
- `DESIGN.md` — UI design.
- `DECISION.md` — Append-only decision log.
- `sprints/Sn/PRD.md` and `sprints/Sn/TODO.md` — Per-sprint requirements and tasks.

See section 21 for how this repository uses them.

Do not create unnecessary documentation files for trivial changes.

Documentation must describe the actual implementation, not an imagined future state.

---

## 15. Docker & Infrastructure

When Docker or containerization is used:

- Prefer reproducible builds.
- Use multi-stage builds where appropriate.
- Avoid unnecessary image layers.
- Use minimal trusted base images.
- Never embed secrets in images.
- Run containers with least privilege.
- Configure health checks.
- Define resource limits where appropriate.
- Use persistent volumes for required state.
- Keep development and production configuration separate.
- Pin image versions appropriately.

Infrastructure changes must be reviewed for security, availability, and data persistence.

---

## 16. CI/CD & Automated Quality Gates

Automate quality checks wherever practical.

A typical pipeline should include:

1. Formatting.
2. Linting.
3. Static type checking.
4. Unit tests.
5. Integration tests.
6. Security scanning.
7. Dependency vulnerability checks.
8. Build verification.

Use the appropriate tools for the repository's ecosystem.

For Python projects, preferred tools include:

- Ruff
- mypy
- pytest
- Bandit
- pre-commit

For other ecosystems, use equivalent established tooling.

A change should not be considered complete simply because the application builds.

All relevant quality gates must pass, or failures must be explicitly documented.

---

## 17. AI-Assisted Development Rules

When generating or modifying code:

1. Inspect the existing implementation first.
2. Understand the expected behavior.
3. Identify affected modules.
4. Propose a solution consistent with the architecture.
5. Implement the smallest complete change.
6. Add or update tests.
7. Run relevant quality checks.
8. Review the final diff.
9. Update documentation when necessary.
10. Report exactly what changed.

### Strict Rules

- Never fabricate test results.
- Never claim a command succeeded without executing it.
- Never silently skip failing tests.
- Never remove tests simply because they fail.
- Never weaken type checking to hide errors.
- Never disable linting to bypass quality issues.
- Never introduce placeholder implementations into production code.
- Never assume an external API behaves a certain way without checking its contract.
- Never make unrelated refactoring changes.
- Never overwrite user modifications.
- Never execute destructive commands without authorization.

When requirements are ambiguous, identify the ambiguity and ask a focused clarification if it affects correctness.

When a reasonable assumption is sufficient, state it and proceed.

---

## 18. Definition of Done

A task is complete only when applicable criteria are satisfied.

### Implementation

- [ ] Requirements are addressed.
- [ ] Existing architecture is respected.
- [ ] Code follows project conventions.
- [ ] No unnecessary complexity is introduced.
- [ ] Error handling is appropriate.
- [ ] Security implications are considered.

### Quality

- [ ] Formatting passes.
- [ ] Linting passes.
- [ ] Type checking passes where configured.
- [ ] Relevant tests pass.
- [ ] No known regressions are introduced.
- [ ] Coverage requirements are respected.

### Delivery

- [ ] Documentation is updated where necessary.
- [ ] Configuration changes are documented.
- [ ] Database migrations are reviewed.
- [ ] Git diff is reviewed.
- [ ] No secrets or unrelated files are included.
- [ ] Remaining limitations are documented.

Not every criterion applies to every task. Explain any intentionally skipped quality gate.

---

## 19. Working Agreement

Follow these rules throughout development:

**Before coding:**
Understand the problem, inspect the repository, and identify constraints.

**During coding:**
Keep changes focused, maintain architectural consistency, and prioritize correctness.

**After coding:**
Test, review, validate security implications, and inspect the final diff.

**When something fails:**
Investigate the root cause instead of hiding the failure.

**When something is unclear:**
Ask rather than inventing requirements.

**When improving existing code:**
Preserve working behavior unless changing it is explicitly required.

**When delivering work:**
Provide a concise summary of changes, tests executed, results, and known limitations.

---

## 20. Final Principle

Build software as if another engineer will maintain it for the next five years.

Every implementation should be understandable, testable, secure, and maintainable.

Prefer engineering decisions that reduce future complexity rather than simply reducing today's development time.

**Quality is not an optional phase. It is part of the implementation.**

---

## 21. Project: Mark2Audio

Private, local-first Markdown → MP3 converter (FastAPI + worker + local Kokoro TTS + FFmpeg).
Everything above is universal. This section is project-specific and wins on conflict.

### Documentation map

Each fact lives in exactly one document. Others link to it, never copy it.

| Document                                     | Owns                                                    |
| -------------------------------------------- | ------------------------------------------------------- |
| [README.md](README.md)                       | Run, data locations, troubleshooting                    |
| [docs/ROADMAP.md](docs/ROADMAP.md)           | Goals, non-goals, sprint list, release order            |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Backend as-built, technical rules                       |
| [docs/DESIGN.md](docs/DESIGN.md)             | UI as-built                                             |
| [docs/STRUCTURE.md](docs/STRUCTURE.md)       | Repository tree, generated by `make tree`, never edited |
| [docs/DECISION.md](docs/DECISION.md)         | Decisions `D-NNN`, append-only, never edited            |
| `docs/sprints/Sn/PRD.md`                     | Requirements for sprint `Sn`                            |
| `docs/sprints/Sn/TODO.md`                    | Tasks for sprint `Sn`                                   |

- Docs describe what exists. Target state belongs only in ROADMAP and sprint PRDs.
- Link with anchors (`path/doc.md#section`), paths relative to the linking file.
- A changed decision gets a new `D-NNN` that supersedes the old one.
- Not used: USER_FLOW, TECH_RULES, TESTING, DEVSECOPS, CHANGELOG. Their content lives in the
  files above ([D-006](docs/DECISION.md)). Add a file only with a `D-NNN`.

### Sprint workflow

1. Plan: raise doubts first, then write sprint PRD and TODO. Log decisions in DECISION.md.
2. Branch `feature/sN-<slug>` from `develop`. One branch per sprint.
3. One commit per TODO task, conventional messages (`feat fix docs test chore ci refactor build style perf revert`, enforced by the
   commit-msg hook).
4. One-time `make hooks`: hygiene, secrets, spelling, formatting, ruff and mypy run on commit,
   commit-message format on commit-msg, tests on push; commits to `main`/`develop` are
   blocked. `make lint` auto-fixes files. Before each commit: `make test lint typecheck` green.
5. Sprint end: review the sprint diff against ARCHITECTURE.md and section 18.
6. Open a PR `feature/*` → `develop`, then cut `release/v0.N.0` and open a PR → `main`. Both
   merge with a merge commit (no squash), never locally ([D-016](docs/DECISION.md)). Tag
   `v0.N.0` on the `main` merge commit. Merge `main` back to `develop` only if `main` has
   content `develop` lacks. PR title `type: summary`; labels `chore`, `documentation`, `ci`,
   `sprint:Sn`, `no-behavior-change`; release PRs also `release` and `v0.N.0`.
7. Write a handoff note for the next session.

`main` and `develop` are never committed to directly (the free GitHub plan cannot enforce this).

Release recipe (`gh` is authenticated; create a new `sprint:Sn` label first with
`gh label create sprint:Sn --force`). PR bodies use the sections Problem, Changes, Tests, Notes.

1. `git push`, then `gh pr create --base develop --head feature/sN-<slug> --title "type: summary"
--label ... --body-file /tmp/pr.md`, then `gh pr checks <branch> --watch`.
2. `gh pr merge <branch> --merge`, then `git fetch origin && git switch develop && git pull --ff-only`.
3. `git switch -c release/v0.N.0 && git push -u origin release/v0.N.0`, then the same
   `gh pr create` with `--base main`, labels `release`, `v0.N.0`, `sprint:Sn`, then watch and merge.
4. `git fetch origin`, then `git tag -a v0.N.0 "$(git rev-parse origin/main)" -m "..."` and
   `git push origin v0.N.0`.
5. `gh release create v0.N.0 --verify-tag --title "v0.N.0" --notes-file /tmp/notes.md`.
6. Compare `git rev-parse origin/main^{tree} origin/develop^{tree}`; back-merge only if they differ.
7. Clean up: `make down`, switch to `develop`, delete the local and remote `feature/*` and
   `release/*` branches.

### Skills

| Skill             | Use                                                                 |
| ----------------- | ------------------------------------------------------------------- |
| `tdd`             | Any new behavior or bug fix: failing test first                     |
| `ponytail`        | Every coding task: smallest solution that works                     |
| `clean-code`      | Naming, function size, refactors                                    |
| `caveman` (ultra) | Chat replies only. Docs, commits, code comments stay normal English |
| `handoff`         | End of every sprint or session                                      |
| `skill-creator`   | Building project skills (candidates: `sprint`, `code-review`)       |
| `frontend-design` | Only when a UI sprint starts                                        |

### Author rules

- Python 3.12, `uv`, Ruff (line length 100), strict mypy, pytest with 80% coverage gate, ruff `S` rules for security ([D-014](docs/DECISION.md)).
- Stdlib `sqlite3` only; short `BEGIN IMMEDIATE` transactions on fresh connections; never hold one during TTS.
- Domain failures raise `AppError(code, message, status)`; no bare `except`.
- Never log document text. Never return absolute paths.
- Tests use fake TTS (`M2A_FAKE_TTS=1`); no network, no real model in the normal suite.
- Never `pkill -f` a pattern that appears in your own command text.
- No new dependency, layer, or service without a `D-NNN`.
- Technical rules: see [ARCHITECTURE.md](docs/ARCHITECTURE.md).
- Security scanning: ruff `S` ([D-014](docs/DECISION.md)), gitleaks and codespell in hooks,
  Trivy and Sonar opt-in. No DAST or ARTEX integration.

### Test levels

- L0 local: `make test lint typecheck`. Pre-commit runs checks on commit and pytest on push.
- L1 PR and push CI: `make ci` (act) before opening the PR. CI runs the same make targets.
- Real model: `make smoke` by hand when the adapter, model or FFmpeg changes. Never in CI.
- Not used yet: nightly, load, DAST, penetration testing and ARTEX. Add one only with a `D-NNN`
  when a requirement appears.

### Working with the maintainer

- Doubts first: ask before creating or changing files.
- Need a file, code, or CLI output? Ask in a blockquote list (`> command`).
- Every code block, command, script and diff names its target file by path relative to the
  repo root (header line, `# target: path`, or diff header). Unlabeled code is not allowed.
- Commands run from the repo root unless a `cd` is shown.
- File changes: git diff for text docs. Scripted or multi-file edits use the edit tool below.
- Never claim a command passed unless its output was shown.
- Command blocks never contain `cd`: the maintainer's shell keeps the directory and the next
  block breaks. Everything runs from the repo root, for example
  `uv run --project backend pytest backend/tests/test_x.py --no-cov` for one file.
- Mutation checks use the edit tool's `mutate` mode below. Never hand-write a mutation script.
- Run `make check` before `git add`. Hooks reformat on commit (prettier realigns tables), so a
  first commit can fail: `git add` the changed files again and commit again.
- Test first means the pasted red run comes before the fix. The fix, its test and the TODO tick
  share one commit.
- Tick a TODO task only after its verification output was shown. The last task of a sprint
  (release) is ticked in the first commit of the next sprint, with PR numbers, commit hashes
  and tag.
- Hand-verified runs (Docker health, offline) are recorded once in ARCHITECTURE with the date.

### Edit tool (`backups/edit.py`)

Use it for every scripted file edit and for mutation checks. Run commands from the repo root.
The spec goes on stdin.

Spec format. Directives start with `@@ ` and the text has no trailing newline:

    @@ FILE docs/example.md
    @@ NAME M1                 (optional, mutate label)
    @@ WANT 2                  (optional, predicted kills, mutate only)
    @@ OLD
    <anchor, must occur exactly once; empty OLD creates a new file>
    @@ NEW
    <replacement>

Commands:

- `python3 backups/edit.py edit` applies all blocks, all-or-nothing. Nothing is written if any
  anchor fails.
- `python3 backups/edit.py mutate --test "<cmd>"` runs one mutant per block, restores each file
  byte-for-byte, and reports kills. A `WANT` mismatch exits non-zero.

Rules:

- Every OLD matches exactly once. Use one `@@ FILE` header per OLD/NEW pair.
- `mutate` needs an explicit `--test` for this repo:
  `--test "uv run --project backend pytest backend/tests -q -p no:cacheprovider --no-cov"`.
  The default (`tests/unit`) does not exist here.
- The edit tool does not run `make check`. Run it before `git add`.
- A collection crash shows as ERROR, not as a kill. Treat it as a failed mutant run, not a success.
