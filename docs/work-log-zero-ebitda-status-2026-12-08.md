# Zero-EBITDA status correction — 2026-12-08

## Base and coordination

- Base: `main` at `0857bca5b139cccbb7395ea6b55ab6be735bca57`.
- Reviewed the current source, recent history, remote branches and open draft
  pull requests #29–#49 before choosing the task.
- This change does not overlap the active persistence, Golden Spot, map,
  catchment, logistics-card or portfolio-ranking branches.

## Confirmed defect

The commercial scenario correctly calculated an exact zero EBITDA, but the
status message described every value below or equal to zero as “negative”.
That statement is false at the break-even boundary and can mislead a financial
review even though the displayed amount is correct.

The regression uses the built-in synthetic Karavan assumptions and sets annual
sales so that gross profit exactly equals fixed OPEX. It first failed on
`main`: the metric displayed `€0`, while the status still said “negative”.

## Change

- The non-positive branch now says that EBITDA is “non-positive”.
- Positive EBITDA, payback calculations, saved project data and ranking logic
  are unchanged.
- No project, database row, permission, key, tariff or deployment was changed.

## Verification

Tests use the isolated Streamlit AppTest project library only.

- Regression reproduced before the fix: the metric displayed `€0` while the
  expected non-positive status was absent.
- Focused Streamlit AppTest: **1 passed**.
- Full Python 3.14 suite: **103 passed**.
- `uv lock --check --offline`: passed.
- Python compilation: passed.
- `git diff --check`: passed.
- Bounded headless Streamlit smoke: the server started and stopped cleanly at
  the timeout.

The existing `anyio` warning about pytest 10 is unrelated to this change.

## Supabase availability — 2026-12-08 15:44 EET

- Project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`.
- Minimal read-only `SELECT 1`: returned `1`.
- The existing publishable Data API path
  `project_libraries?select=revision&limit=0` returned HTTP 401.
- No authorized app-user session was available, so no authenticated project
  read was attempted and no project contents were returned.

No database data, permissions, keys, tariff or schedule changed. The successful
SQL query confirms availability only at the check time and does not guarantee
that automatic pausing is disabled.

## Next

Review this draft alongside the existing financial PRs, then rebase and rerun
the full suite after the chosen merge order. Do not merge or publish
automatically.
