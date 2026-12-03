# Work log — exact financial priority ordering (2026-12-03)

## Scope and coordination

- Started from current `main` commit `0857bca5b139cccbb7395ea6b55ab6be735bca57`.
- Reviewed the current source, remote branches and all open draft pull requests #29–#45 before changing code.
- This change does not duplicate PR #29: that draft prevents nominal sales density and EBITDA from being compared across currencies. This change fixes precision loss inside the existing single-currency ordering. The two drafts touch the same comparison function, so they must be coordinated and rebased before either is merged.
- No deployment or merge was performed. Tests use only synthetic project dictionaries; no real project library or database row was read or changed.

## Confirmed defect

`build_project_comparison()` rounded payback, EBITDA margin, EBITDA and sales density for display, then reused those rounded values as sorting keys. Projects with different exact payback periods could therefore display the same one-decimal value and be ordered by a lower-priority metric. A regression with exact paybacks of 1.040 and 1.049 years reproduced the inversion on `main`: the slower project was ranked first because it had higher sales density.

## Change

- Preserve full-precision EBITDA, payback, EBITDA margin and sales density as internal sorting keys.
- Keep the public table and its existing rounded display values unchanged.
- Remove the internal keys before returning the comparison table.
- Add a regression proving that exact payback remains the higher-priority criterion when displayed values tie after rounding.

## Verification

- Regression failed on unchanged `main` and passes after the fix.
- `uv run --with pytest pytest -q`: **103 passed**.
- `uv lock --check`: passed.
- Python compilation of changed code and regression: passed.
- `git diff --check`: passed.
- Headless Streamlit smoke: server started on `127.0.0.1:8513` and stopped normally at the test timeout.
- The existing `anyio` warning about the future pytest 10 `CallSpec2` removal is unrelated to this change.

## Supabase availability — 2026-12-03 15:44 EET

- Project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`.
- Minimal read-only `SELECT 1`: succeeded.
- The application has an authenticated Data API path, but this isolated run has no signed-in app-user access token, so an authorized user-library read was not attempted.
- A zero-row publishable Data API request (`project_libraries?select=revision&limit=0`) timed out after 15 seconds; no response body or user-project content was read or printed.
- No data, permissions, keys, tariff or schedule was changed.

The successful SQL query confirms availability only at the time of the check and does not guarantee that automatic pausing is disabled.

## Next step

Review this draft alongside PR #29, choose the merge order, rebase the later draft, and rerun the full suite. Do not merge or publish automatically.
