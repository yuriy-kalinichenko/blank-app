# Cancelled portfolio priority — 2026-12-12

## Scope and coordination

- Based on `main` commit `0857bca5b139cccbb7395ea6b55ab6be735bca57`.
- Reviewed the current source, recent `main` history, remote branches and open pull requests before changing code.
- Existing draft PRs already cover atomic/local/cloud persistence, import validation, currency comparison, display-rounding-safe financial ranking, logistics visibility, map fitting, catchment intervals, and Golden Spot name normalization. This change does not duplicate those tasks.
- No production deployment, merge, database write, user project access, permission change or billing change was performed.

## Confirmed defect

A project in the `Cancelled` stage could still become `Commercial priority #1` when its saved financial assumptions were stronger than active candidates. That contradicted the pipeline guidance that cancelled projects remain only in decision history.

The regression test reproduced this on the base commit: the cancelled synthetic project ranked first and the test failed.

## Change

- Keep cancelled projects visible in the comparison and pipeline history.
- Sort them after actionable projects and leave their commercial-priority value blank.
- Do not show a leading-project recommendation when every saved project is cancelled.
- Explain the exclusion next to the portfolio ranking.

## Verification

- Regression before the fix: failed as expected because the cancelled project ranked first.
- Focused regression and UI checks after the fix: `3 passed`.
- Tests use only isolated synthetic project data.
- Full Python 3.14 test suite: `105 passed` (the existing `anyio` warning about pytest 10 remains unrelated).
- `uv lock --check --offline`: passed.
- Python compilation: passed.
- `git diff --check`: passed.
- Bounded headless Streamlit health check: passed.

## Supabase availability check

Checked project `rixvdctqqbmobfvazxay` on 2026-12-12 at approximately 15:42–15:45 EET:

- Project status: `ACTIVE_HEALTHY`.
- Minimal read-only SQL `SELECT 1 AS availability_check`: succeeded and returned `1`.
- Existing application Data API path, zero-row request `project_libraries?select=revision&limit=0`: HTTP `401` using the configured publishable key without an end-user access token.
- No authorized user session was available, so no user-project rows or contents were requested or displayed.
- A successful SQL check confirms availability only at that moment; it does not guarantee prevention of automatic pause.

## Next step

Review this change together with the open portfolio-ranking PR, choose merge order, then rebase and rerun the full suite before any approved publication. Do not merge or deploy automatically.
