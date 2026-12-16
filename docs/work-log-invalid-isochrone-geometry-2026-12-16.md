# Work log · reject unsupported isochrone geometry

Date: 2026-12-16

## Confirmed defect

On unchanged `main` `0857bca5b139cccbb7395ea6b55ab6be735bca57`, the
Valhalla normalizer accepted any non-empty GeoJSON geometry. A synthetic
response containing a `Point` for each requested contour therefore passed the
minute-completeness check even though the population and children calculations
support only `Polygon` and `MultiPolygon` catchments.

This could make malformed routing output look complete before the downstream
geometry lookup failed. The open 10/20/30-minute PR changes the requested
interval contract; it does not validate geometry types, so this change remains
separate and keeps the current interval values untouched.

## Change

- Keep only non-empty `Polygon` and `MultiPolygon` contour geometries during
  normalization.
- Let the existing missing-contour error activate the established proxy
  fallback instead of treating unsupported geometry as live routing.
- Add synthetic regression coverage for mixed valid/invalid geometry and for a
  provider response containing only invalid contour shapes.
- Document the safeguard without changing calculations or provider settings.

No real projects, provider records, database rows, permissions, keys, tariff or
schedule were changed.

## Verification

- Before the fix, the focused regression failed because the `Point` feature
  remained in the normalized collection.
- After the fix, both targeted geometry checks pass.
- Full-suite, lock, compilation, diff, Streamlit startup and remote-tree checks
  are recorded in the draft pull request.

## Supabase availability check

Checked on 2026-12-16 at approximately 15:05 EET:

- project `rixvdctqqbmobfvazxay`: `ACTIVE_HEALTHY`;
- read-only `SELECT 1 AS connectivity_check`: successful, result `1`;
- the existing publishable Data API request
  `project_libraries?select=revision&limit=0` returned HTTP 401 without an
  application-user access token, consistent with the current grants and RLS;
- no authorized user session was available, so no authenticated project read
  was attempted and no user project content was returned;
- no data, permissions, keys, plan or schedule were changed.

The current official Supabase changelog was checked; no recent change affects
this routing-only fix. The successful SQL result confirms availability only at
the time of the check and does not guarantee that automatic pausing is disabled.

## Next step

Review the draft alongside the active 10/20/30-minute catchment PR, select a
merge order, rebase and rerun the full suite before any merge. Do not merge or
deploy automatically.
