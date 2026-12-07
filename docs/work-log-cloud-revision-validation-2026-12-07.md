# Cloud revision validation — 2026-12-07

Base: `main` at `0857bca5b139cccbb7395ea6b55ab6be735bca57`.

## Coordination

Reviewed the current source, recent commit history, remote branches and all open
draft PRs #29–#48 before changing code. None of those branches validates the
Supabase optimistic-lock revision at the client boundary. This task is separate
from the open atomic-save, rollback, import and empty-library fixes.

## Confirmed defect

`CloudClient.load_library()` accepted `True` and negative integers as valid
revisions because `bool` is an `int` subclass in Python and only the broad type
was checked. `save_library()` accepted any revision value and interpolated it
into the Data API filter, so invalid strings, floats or null values could reach
a network write instead of being rejected locally. An invalid revision returned
after a save was also reused by the caller.

The focused regression failed on the base commit before the implementation.
All test values and HTTP responses are synthetic.

## Change

- accept only exact, non-negative integer revision tokens;
- reject an invalid save token before any Data API write;
- reject malformed revision values loaded from or returned by cloud storage
  with a safe error that does not expose response contents;
- preserve the existing optimistic-lock behavior for valid revisions.

No database schema, row, user project, permission, key, tariff or schedule was
changed.

## Verification

- focused cloud storage suite: `20 passed`;
- complete test suite: `117 passed`;
- `uv lock --check --offline`;
- Python compilation of the application modules;
- `git diff --check`;
- bounded headless Streamlit startup (server reached ready state and was then
  stopped by the expected timeout).

The existing `anyio` warning about a future pytest 10 rename is unrelated.

## Supabase availability — 2026-12-07 15:12 EET

- project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`;
- minimal read-only `SELECT 1 AS connectivity_check`: returned `1`;
- zero-row publishable Data API request
  `project_libraries?select=revision&limit=0`: HTTP 401;
- no authenticated app-user session was available, so an authorized library
  read was not attempted and no user project content was returned.

The successful SQL check confirms availability only at that moment and does not
guarantee that automatic project pausing is disabled.

## Next step

Review this draft alongside the existing persistence PRs. Before merge, rebase
the selected persistence changes in an agreed order and rerun the full suite.
Do not merge, deploy or publish automatically.
