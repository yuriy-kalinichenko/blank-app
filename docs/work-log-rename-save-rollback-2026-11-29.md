# Work log — rename persistence rollback (2026-11-29)

## Result

- Confirmed on `main` `0857bca5b139cccbb7395ea6b55ab6be735bca57`: a failed cloud rename removed the original name from the in-session library even though persistent storage was unchanged.
- Rename now builds a separate candidate library and persists it before replacing session state.
- Local or cloud persistence failure leaves the original project and active selection unchanged and shows a retryable warning.
- A synthetic regression covers failure, unchanged remote/session libraries, and a successful retry. No real project rows were read or changed.

## Verification

- `uv run --with pytest pytest -q tests` — **103 passed**.
- `python -m py_compile streamlit_app.py tests/test_cloud_workflows.py` — passed.
- `uv lock --check` — passed.
- `git diff --check` — passed.
- Headless Streamlit smoke — server started and stopped normally under the timeout.
- Existing dependency warning: `anyio` uses a pytest alias scheduled for removal in pytest 10.

## Supabase availability — 2026-11-29 15:10 EET (13:10 UTC)

- Project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`.
- Minimal read-only `SELECT 1`: successful.
- Existing publishable Data API path `project_libraries?select=revision&limit=0`: HTTP 401 without a user session; no response body or project rows were read.
- The application requires a signed-in user's access token for an authorized Data API read, and no user session was available in this isolated run.
- No data, permissions, keys, billing, schedules, or deployment were changed. A successful SQL check only confirms availability at that moment and does not guarantee prevention of automatic pausing.

## Next

- Review and coordinate merge order with the other persistence draft PRs, then rebase and rerun the full suite if `main` changes.
- Do not merge or deploy automatically.
