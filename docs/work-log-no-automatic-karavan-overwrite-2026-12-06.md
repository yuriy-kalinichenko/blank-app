# Preserve explicit Karavan assumptions — 2026-12-06

Base: `main` at `0857bca5b139cccbb7395ea6b55ab6be735bca57`.

## Confirmed defect

After an authenticated library loaded, the app treated any project whose name
or location contained `Karavan` and any zero core commercial field as a damaged
sample. It replaced all commercial assumptions with the built-in example and
immediately saved that replacement. A legitimate feasibility draft with empty
assumptions was therefore changed without a user save action.

The regression uses a fake cloud account and a synthetic project. On unchanged
`main`, signing in changed the stored revision from 1 to 2 and replaced the
zero assumptions with the sample values.

## Change

Removed the name-based automatic recovery write. The built-in example remains
available from the normal default library, while loaded projects remain
authoritative until the user explicitly edits and saves them.

No production project rows, permissions, keys, plans or schedules were changed.

## Verification

- Focused fake-cloud regression: the stored revision and project remain unchanged after sign-in.
- Full Python 3.14 suite: `102 passed` (the existing `anyio` warning about pytest 10 remains unchanged).
- `uv lock --check --offline`, Python compilation and `git diff --check`: passed.
- Headless Streamlit smoke: the server started successfully and was stopped by the bounded timeout.
- Supabase project `rixvdctqqbmobfvazxay` was `ACTIVE_HEALTHY` and read-only `SELECT 1` returned `1` at 2026-12-06 15:24 Europe/Kyiv. This point-in-time check does not guarantee prevention of automatic pausing.
- The existing publishable Data API path was checked with `limit=0` and returned HTTP 401 without requesting project rows; no authenticated app-user session was available in this isolated run.

## Next

Review this focused draft with the existing persistence and Karavan-baseline
PRs, choose a merge order, rebase if needed and repeat the full checks. Do not
merge or deploy automatically.
