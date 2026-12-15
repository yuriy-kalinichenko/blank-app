# Work log · exclude the selected store from its own competitor set

Date: 2026-12-15

## Confirmed defect

On unchanged `main` `0857bca5b139cccbb7395ea6b55ab6be735bca57`, a
synthetic retail provider returned the selected store itself at the geocoded
coordinates. The analysis then drew the target twice and reported it as the
nearest direct competitor at `0.00 km`, increasing both the 1 km and 3 km
competitor counts.

The open draft PRs were reviewed first. None covers target/competitor identity;
the existing map PR fits the viewport, while the competition fix here changes
only which provider row is treated as the selected site itself.

## Change

- Exclude a retail row only when its normalized name exactly matches the search
  label or the leading geocoder label and it lies within 50 metres of the
  selected coordinates.
- Apply the filtered rows to the map, competitor counts and competition
  pressure calculation.
- Preserve a same-named store farther away as a real competitor.
- Document the rule in the location-intelligence safeguards.

All regression data is synthetic. No real project library, database row,
permission, key, tariff or schedule was changed.

## Verification

- Before the fix, the focused regression failed with one competitor inside
  1 km instead of zero.
- After the fix, the target-duplicate regression and the same-name/different-
  location guard both pass.
- The remaining full-suite and build checks are recorded in the draft pull
  request.

## Supabase availability check

Checked on 2026-12-15 at approximately 16:00 EET:

- project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`;
- read-only `SELECT 1 AS connectivity_check`: successful, result `1`;
- the existing publishable Data API endpoint was reachable, but anonymous
  `project_libraries?select=revision&limit=0` correctly returned HTTP 401 under
  the current grants and RLS policy;
- no authorized application-user session was available, so no authenticated
  project-library read was attempted and no user project content was returned;
- no data, permissions, keys, plan or schedule were changed.

The SQL result confirms availability only at the time of the check. It does not
guarantee that automatic pausing is disabled.

## Next step

Review the draft alongside the existing map and competition work, then rebase
and rerun the suite before any merge. Do not merge or deploy automatically.
