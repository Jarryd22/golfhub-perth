# November 30 scoped desktop observation adapter review

**Recommendation: proceed with the chosen display-only adapter, subject to the new regression and UI checks.** It is a compatible integration of preserved observation-time behavior into a consumer that currently omits it. The four November 28 carried-course age assertions are an existing before oracle, not a newly discovered defect. The parent explicitly chose to keep subset persistence open rather than combine saving changes with this first adapter.

This is a design/source review of exact PR35 `8198afad08f4cf6297c2a143d37484d44387d09f` at `/workspace/golfhub-20261129`. No candidate code was implemented or executed by this reviewer. The parent owns reproduction, implementation, regressions, screenshots, remote verification and CI.

## What changed since the earlier reconciliation discussion

PR35 adopts the bundled string course-identity requirement in the desktop validator. It leaves null/missing row-list compatibility, nested row-object checks, persistence-error recovery and unknown snapshot-age handling intact. That closes one concrete compatibility prerequisite; it does not itself fix subset replacement or age presentation.

The preserved `app/cache_schema.py` member remains SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`. Its `timestamp` and `dated_results` functions were source-read again through ZIP bytes only. November 28 already executed the exact pure helpers in isolation: 27 diagnostic methods passed. Its four real-main prepared-snapshot UI cases retained dated BOOK handoffs but failed the four carried-course age assertions (82/86 passed). Those historical runs were read, not rerun here.

The missing older Windows desktop integration remains a provenance limitation. It is not an automatic veto against a deliberately scoped draft adapter on PR35. The adapter must be described as reuse of verified behavior, not a competing merge implementation or proof that this source matches the installed release.

## Accepted adapter boundary

The parent's proposed small `app/cache_observations.py` can carry the exact vetted `timestamp` and `dated_results` functions with source provenance. A narrow wrapper decorates copies of cache result dictionaries for presentation. It should never import the ZIP at application runtime, copy its validator, use public-search DTOs, or execute any service worker.

At `GolfHub.render_snapshot` (1596) and `render_snapshot_batch` (1603), apply the wrapper to cached raw results before existing course selection/direct-link handling. Preserve the original payload and all row/URL data. Record a private display kind based on the original truthy `checked_at` or `stale_since`; if neither is truthy, the time comes from `generated_at` and the kind is snapshot. Overwrite that private display kind on the copied record rather than trusting a pre-existing field from the input.

Only annotated cached, non-direct records should get an observation label in ResultCard. Existing live results continue their current presentation. Existing card eligibility, sorting, row/group/time filters, counts, date headings, accessible booking context, BOOK targets, calendar classification, weather data, timers and persistence remain untouched.

This uses `dated_results` without confusing an envelope fallback with an independently recorded course observation. Both are supported by the preserved helper but deserve different factual labels.

## Minimal label contract

| Input/provenance | Suggested factual label | Important condition |
| --- | --- | --- |
| Explicit valid past `checked_at` or `stale_since` | `Last checked … ago` | Do not claim this was necessarily the last successful check when the record reports an error. |
| Only valid past envelope time | `Snapshot updated … ago` | Avoid presenting publication time as an independently recorded course check. |
| Explicit unparseable/non-string/naive time | `Check time unavailable` | Preserve precedence; do not replace a truthy malformed course timestamp with a fresh envelope value. |
| Only unparseable/non-string/naive envelope time | `Snapshot time unavailable` | Continue rendering otherwise valid rows, including PR34 metadata cases. |
| Explicit future check time | `Check time is in the future` | Do not pass it through the existing age formatter's zero-age clamp. |
| Future envelope fallback | `Snapshot time is in the future` | Use the correct source kind; no new stale cutoff or filtering rule. |
| Existing `stale=True` | Add a visible `Saved result` marker alongside the factual time | A stale marker by itself is not proof of a specific failure cause. |
| Direct official-course link | No observation/check-time label | A link does not imply checked availability. |

Use existing label styling and wrapping. The label should qualify availability observation time, not imply independent verification of the weather badge. Do not echo arbitrary `stale_reason` text or invent a latest-refresh timestamp. Existing error cards already explain failed availability; keep that message and add the factual age/unknown line without claiming a last successful observation.

`timestamp` deliberately rejects naive and invalid inputs. Its aware datetime conversion can also overflow at extreme year/timezone boundaries. The presentation wrapper should safely return the matching unknown-time text if the exact parser raises OverflowError, keeping the preserved parser itself unchanged. This is a display-boundary robustness case to test, not a claim of natural malformed-cache incidence.

No 15-minute expiry, freshness classification, booking cutoff, automatic refresh or deletion policy is needed. A future label simply describes the supplied timestamp; it does not change whether a record is returned or a booking button is enabled.

## Boundary cases and test oracles

1. Preserve the helper's truthy precedence exactly: `checked_at`, then `stale_since`, then envelope time. A truthy malformed scalar/container stays unknown; falsy values follow the existing fallback. Test both explicitly.
2. Test explicit known/unknown/naive/future check times separately from equivalent envelope cases. Include timezone-aware values, Z suffix, extreme conversion overflow and a fixed clock so assertions are deterministic.
3. Combine old check time with a fresh envelope and `stale=True`; the same card must expose saved/old observation context. Repeat for a failed-record card and for a stale record with unknown time. Do not suppress otherwise valid rows.
4. Check legacy snapshots with only envelope time. Labeling them `Snapshot updated` preserves useful information without manufacturing per-course provenance.
5. Check direct links with fabricated timestamp/stale metadata: they still must not be described as checked availability. Existing direct-link destinations remain intact.
6. Verify single-date and lazy multi-date ResultCards after pending controls change. Per-day age context must remain bound to the rendered result; use the original November 28 carried-B age assertion unchanged where possible.
7. Keep all original payloads, nested row values, snapshot files and intercepted dated BOOK URLs unchanged. The helper may add only private presentation annotations on copies; these must not be written back to disk.
8. Recheck existing PR34 unknown-age startup and PR35 identity/row-shape behavior along with captured booking context, offline links, provider errors and relevant live/saved views. The prior full aggregate and native checks are not implied by this design review.

The existing four-case UI oracle accepts `last checked`, `2 hours`, `stale`, or `older observation` on B's own card. The proposed label meets that intended visibility requirement without changing the oracle. A heading or an unrelated course's text is not sufficient evidence.

## What intentionally remains unresolved

A course with no displayed ResultCard receives no new per-course line. Successful checked-empty courses, absent courses and other records hidden by current card rules therefore keep their existing summary/coverage behavior. Do not add empty cards, change counts, or claim complete course-coverage reconciliation in this adapter. Existing provider-error and missing-date repairs remain separate.

Subset loss also remains: `scan_finished` (1680 onward) currently serializes only the just-completed live results into the same date/round file. Saving A alone still removes unqueried B. The display adapter must not claim to preserve B, and the cumulative backlog should retain the existing actual-main before evidence.

A future scoped save adapter is technically feasible once the age presentation is accepted: reuse exact `merge_snapshots` at the successful, noncancelled live-save call site using the same-key prior snapshot. Keep shared-download replacement and the generic atomic writer unchanged; preserve successful empty replacement, failed-refresh fallback metadata, prior-newer observation preference, date/round isolation, cancellation and persistence-failure behavior. Review real same-file write ordering in the existing UI before asserting concurrency safety. This is deferred integration work, not a reason to implement another algorithm now.

## Review scope and status

Only local source, prior evidence and ZIP member bytes were read. Only this scratch review directory was written. No tests, application/runtime imports, source edits, remote actions, providers, browser/booking/notification actions or denied-route retries occurred. No action was denied or left uncertain.

Historical Windows cache_close, native Windows/Android/UI/accessibility behavior, canonical installed-source reconciliation, actual producer incidence and notification delivery remain unresolved. None is claimed fixed by the display adapter. Its justification is the already reproduced offscreen omission, with final correctness still to be demonstrated by the parent-owned candidate tests and UI evidence.
