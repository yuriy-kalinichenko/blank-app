# Jumbo Location Analyzer — 2026-12-28

- Base: fresh `main` at `0857bca5b139cccbb7395ea6b55ab6be735bca57`. Reviewed remote branches, 30 open PRs and recent work logs. #43 changes save-failure handling, #51 changes priority eligibility, and #29 separates currencies; none changes pipeline row identity.
- Reproduced on unchanged application code: `QA North` and `QA_North` received the same widget key, as did `Київ` and `Львів`. Streamlit stopped rendering the portfolio with a duplicate-key exception even though both names were valid and distinct.
- Pipeline widgets now use an exact, ASCII representation of the full project name. Row keys stay stable if the comparison order changes. Project names, stored records and commercial formulas are unchanged.
- Both regression cases now render the portfolio and save the intended row without changing the other one. All 104 tests passed on isolated data, along with dependency-lock validation, Python compilation, `git diff --check` and the local Streamlit health endpoint.
- Supabase, Kyiv time: 15:18:01 status `ACTIVE_HEALTHY`; 15:18:15 `SELECT 1` returned `1`. At 15:18:39 a zero-row Data API GET using the existing published client configuration returned HTTP 401. No application user session was available and no response body was read. No data, keys, access, plan or schedule changed. SQL availability does not guarantee prevention of automatic pausing.
- Next: review the draft alongside #43 if both fixes are accepted, and verify the Data API when an authorized app session is available. No merge or deployment in this run.
