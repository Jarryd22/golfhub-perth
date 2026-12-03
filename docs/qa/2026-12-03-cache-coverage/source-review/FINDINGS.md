# December 3 source/design review

Reviewed clean PR38 `76fc9fa666e50c76e2f1c14b3318de6f896b2090` at `/workspace/golfhub-20261202`. [Metadata](metadata.json) records reviewed files and hashes. This is source inspection, not a new runtime/UI verification. The parent is separately responsible for unchanged actual-main reproduction and nonduplication audit.

## Primary hypothesis: B already survives

An omitted saved B with a wholly falsy effective observation time is preserved today. PR37's guard remains in PR38: after the merge, any result with falsy checked_at raises ValueError. The successful noncancelled scan_finished callback catches that best-effort save exception and renders the raw new A result. Because save_local_snapshot is never reached, old cache bytes—including B's rows and unknown metadata—remain unchanged. Restart or offline Find therefore still has B; it reloads old A or no A instead of the newly fetched A.

The actual remaining limitation is **fresh A durability**, not disappearance of B or relabelling B as newly checked. This distinction is already explicit in the December 1 and 2 reports and in existing pure/Qt tests. Falsy timestamp cases include None, false, zero, empty strings/containers when no truthy fallback time exists. Truthy malformed or naive per-course times already survive as unknown without this guard refusing the save. The current timestamp helper, dated_results and archived merge have no separate explicit-unknown marker; dated_results falls back from falsy course metadata to envelope time.

No representation redesign is recommended for this pass. The parent's latest direction is to retain the disproved B-loss/fabricated-age hypothesis and move to a distinct coverage candidate if actual restart behavior confirms source reasoning. Adding sentinel metadata or changing envelope policy solely to force a new PR would exceed that bounded goal. Global merge/dated_results, generic shared replacement, native/canonical integration and existing evidence remain unchanged.

## Alternative candidate: a loaded snapshot can omit selected courses

The current cached-render path does not calculate selected integrated-course coverage. render_snapshot passes its payload through add_direct_results; that helper retains selected existing results and supplies configured direct-link fallbacks only. It does not invent records for missing integrated courses. render_results then computes matches, feed count, provider errors and no-match count only from present visible records. With selected B absent, it shows zero matching times and filter-relaxation advice; when all visible results are absent, it also appends the existing no-results-returned panel. No warning identifies B's missing cached observation.

For multiple dates, render_snapshot_batch marks any valid payload as available regardless of selected course coverage. A loaded A-only payload with selected B is therefore a loaded day. render_multi_results reports No matching live times, and its expanded body repeats that no times matched. Missing whole-date snapshots already take the separate not-checked path; explicit B errors already produce provider-incomplete wording. These safeguards do not cover an absent B identity inside a present valid payload.

This distinction is reachable without malformed data: a cold A-only live refresh legitimately creates an A-only snapshot through make_live_snapshot's cold passthrough. A later offline Find after selecting B or A+B loads that valid snapshot while B remains unobserved. The parent should reproduce this exact path before choosing a fix, with genuine B checked-empty and explicit B-error controls. No natural deployed occurrence is established by this source trace.

## Nonduplication and existing contracts

- PR16 addresses missing complete date payloads, including loaded-date counts and lazy unavailable guidance. Its direct-render compatibility test deliberately assumes loaded behavior when no coverage metadata is supplied.
- PR17 counts courses which actually have matching rows; those counts are not a claim that all selected courses were checked and must not be inflated with missing courses.
- PR18 identifies explicit result.error and distinguishes errors from checked-empty/filter-empty responses. An absent result has no error record, so that repair cannot detect it.
- PR23 retains configured direct links for missing date caches; direct-only selections should remain outside missing integrated-availability counts.
- PR36 presents age for actual course cards. It does not create cards for absent or ordinary checked-empty integrated courses. PR37/38 persistence and clock guards do not add missing-course coverage semantics.
- The earlier November 28 preserved runtime trace already distinguishes raw=None as not_loaded from a present checked-empty exact result, which can contribute exact coverage. That supplies useful semantics, not a reason to transplant its public DTO/validator into the desktop.

Existing fully-loaded-empty tests use an explicit result for their selected course, so their no-match behavior is appropriate. Existing direct render_multi_results calls without coverage metadata should retain their contract. Nullable/missing decorated_rows on a present result is a separate validation/availability nuance; this candidate should not silently broaden into a schema rewrite.

## Bounded recommendation if actual-main reproduction confirms it

Compute optional coverage metadata only at the cached-render boundary from the **submitted** selected integrated-course names minus names present in the valid payload. Keep direct-link providers excluded, preserve original dictionaries and timestamps, and retain the real error/empty distinctions. Do not synthesize error records, empty rows, check times or availability data for missing courses. No save/merge/provider changes are needed.

Use factual wording such as "Cached availability is missing for N selected courses" with existing retry or single-day Refresh Live guidance. On an all-unobserved cached view, avoid unqualified zero-match/filter-relaxation advice. With real positive matches, keep exact match/course counts and add the coverage warning. With provider errors as well, distinguish missing cached coverage from failed checks rather than attributing absence to provider failure. For multiple dates, keep loaded-date counts (the snapshot really loaded) while qualifying affected day headings, summary and expanded body. Preserve captured date/group/time/round context, lazy rendering and BOOK targets. No additional course cards or visual redesign is required.

Regression expectations should cover all-absent and partially absent integrated selections; successful checked-empty and filter-excluded rows; explicit error; direct-only/mixed selection; missing entire dates; loaded dates with mixed coverage; pending control edits versus submitted context; and unaffected raw rows, saved bytes, links and normal direct render callers. These are recommendations only—no new checks were run here.

The source evidence supports investigating this small truthful-coverage repair. It does not yet establish a new implemented fix. Historical Windows cache_close, native device/delivery testing, canonical release integration, unknown-age new-subset durability and idle aging remain unresolved. No denied route or restricted directory was revisited, and no action is blocked or uncertain in this read-only review.
