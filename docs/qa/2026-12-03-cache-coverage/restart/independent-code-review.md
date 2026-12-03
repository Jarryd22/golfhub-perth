# Independent review of 3 December cache-coverage presentation change

No correctness or scope blocker found in the reviewed application diff. Review is read-only and covers `app/qt_golfhub_app.py` only. The reviewed file SHA256 is `01b6900169c12d2917664995eb85394d37d0d3b9c8a1dcf17944a064080da7ce`; the saved diff is `reviewed-app.diff` (SHA256 `fac23b9d7974c73d61e2cac8182feb212018a6d9762fc8360bd6e52e3b305e75`). It adds 55 lines and removes 13, confined to cache-coverage detection and presentation.

## Correctness and data scope

- `_missing_cached_course_count` compares selected non-direct course names against the raw snapshot's course names. A present checked-empty/error/calendar result is still present coverage, so absence is distinguished from zero matching rows. Unselected cached courses cannot mask a selected missing course.
- Missing counts are presentation arguments/day metadata. The change adds no placeholder result, error flag, timestamp, cache write, provider call or network request. Existing raw result dictionaries, row contents, observation identity mapping and `last_results` selection retain their prior data paths.
- A successful cache envelope that omits selected courses now adds an explicit missing-cache note and recovery guidance. It suppresses the generic checked-empty explanation only when coverage is missing. Existing genuine checked-empty results still use their original zero-result presentation.
- `render_results` and `_populate_day_section` default to zero missing courses, so existing live/direct render callers retain their previous behavior unless the cache-specific caller supplies coverage metadata.

## Dates, pending controls and direct/calendar semantics

- Single-date detection uses the submitted `self.context` already restored by `cache_finished`; the change does not read pending form widgets.
- Batch detection is computed separately for each requested date. A wholly absent payload remains the existing unavailable-date path, with missing-course count zero, so it is not mislabeled as merely partial course coverage.
- Every lazy day builder captures its scalar missing count alongside the existing date, results, observations and copied context. Expanding later cannot substitute another day's missing count or the user's subsequently edited controls.
- The direct-provider exclusion exactly matches the existing `add_direct_results` provider predicate. Official links are still synthesized/deduplicated by the existing paths and do not create false missing-availability warnings. Present calendar availability/error rows continue through their existing card/headline paths. Missing-course notes coexist with available rows/calendar options rather than removing them.
- Booking row URL selection, date/round context capture, accessibility names and direct link construction are unchanged.

## Verification and limitations

The identical frozen primary restart probe passes 130/130 on the patched source, matching 130/130 on exact PR38. Unknown B remains available with unknown age; the known fresh-A durability limitation remains unchanged; known/malformed-age and cancellation controls retain prior outcomes. This regression does not itself exercise the new missing-course presentation: that is covered by the root's alternate entrypoint probe and newly added focused tests, whose completion is not asserted here.

Plain `git diff --check -- app` reports the added preserved CRLF line endings as trailing whitespace. The repository-compatible `git -c core.whitespace=cr-at-eol diff --check -- app` passes. Both results are retained in `whitespace-checks.json`; no source normalization or test relaxation was performed by this reviewer.

No native-device, real provider/browser/booking, delivery, remote CI or production validation is claimed. The unresolved historical Windows cache_close and canonical-source gaps are outside this change. This review edited no application, test or workflow file.
