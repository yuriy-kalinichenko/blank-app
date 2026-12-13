# Work log · reject malformed project schema versions

Date: 2026-12-13

## Confirmed defect

On unchanged `main` `0857bca5b139cccbb7395ea6b55ab6be735bca57`, a JSON
backup whose project record contained an object in `schema_version` raised an
uncaught `TypeError` from `int(...)`. The import UI catches validation errors,
but not this type error, so a damaged backup could interrupt the import flow
instead of being rejected cleanly.

This is separate from the open backup PRs: they cover damaged project records,
commercial values, normalized-name collisions and merge behaviour, not the
project schema-version conversion.

## Change

- Convert a malformed project `schema_version` into a project-specific
  `ValueError` that the existing import UI can display safely.
- Keep the existing default and conversion behaviour for compatible backups.
- Add a synthetic regression using no real project data.

## Verification

- The regression failed on the original `main` with the uncaught `TypeError`.
- The project-library tests pass after the fix.
- Full suite, lock, compilation, diff and bounded Streamlit checks are recorded
  in the draft pull request.

## Supabase availability check

Checked on 2026-12-13 at approximately 15:20–15:30 EET:

- project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`;
- read-only `SELECT 1 AS availability_check`: successful, result `1`;
- existing publishable Data API path requested only
  `project_libraries?select=revision&limit=0`: HTTP 401 without a user access
  token; no project rows or response body were read;
- no data, permissions, keys, plan or schedule were changed.

The successful SQL query confirms availability only at the time of the check;
it does not guarantee that automatic pausing is disabled.

The current official Supabase changelog was also checked. Its recent Data API
JWT-verification improvement requires no application change; the already
effective default-exposure and TLS changes do not alter this validation fix.

## Next step

Review this draft with the existing import PRs, choose a merge order, rebase and
rerun the full suite before merge. Do not merge or deploy automatically.
