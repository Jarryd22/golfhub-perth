# December 2 independent design and reachability review

Reviewed exact PR37 source `b800958434d72f4c0107b4750fdda0eda5382ce8` in `/workspace/golfhub-20261201`. Source hashes and inspection limits are in `metadata.json`. This review did not execute application modules, tests, the archived worker, or any remote/provider/device action.

## Recommendation

A narrow desktop live-save correction is defensible if the parent's unchanged-app reproduction confirms the known future-prior/checked-empty behavior through actual persistence and offline Find. This is an explicit previously documented PR37 limitation, not a newly discovered production occurrence. The existing archived merge must remain unchanged; generic shared downloads must retain their existing replacement behavior.

In `make_live_snapshot`, after loading the validated same-date/round prior snapshot, sample one aware **full-precision** UTC current time. For an eligible successful incoming observation whose effective aware timestamp is no later than this sample, exclude a matching prior course from a copied prior-results list only if its effective aware timestamp is later than this sample. Pass that copied prior snapshot and unchanged incoming snapshot to the existing exact merge. Do not rewrite any prior or incoming timestamp. Leave cold-cache, final validation and the falsy-carried-time save guard intact.

Full precision matters: `make_snapshot` rounds `generated_at` to seconds, while a legitimate prior per-course observation may be newer than that envelope but still no later than the current clock. Such a prior must retain ordinary newer-observation priority. Compare against the sampled current time, not just the newly constructed envelope. Evaluate per-course precedence exactly as `dated_results`: `checked_at`, then `stale_since`, then envelope. A known past course time overrides a future publication envelope.

Use the description "future relative to the desktop clock." Timestamp values alone cannot establish that the old data are corrupt rather than that either system clock is wrong. This policy chooses a completed local observation over history dated beyond the local current clock; it does not validate clock synchronization. The archived service's 60-second future freshness tolerance and 15-minute expiry threshold serve a different purpose and need not be imported into this bounded replacement policy.

## Reachability and compatibility

`ScanWorker` calls `fetch_site_result` once for each selected course and emits completed results. Current exact success dictionaries have `error=None`, `not_configured=False`, and the complete `decorated_rows` list, including a real empty list when no rows were found. They do not supply `checked_at` or `stale_since`; the desktop snapshot envelope records completion time. Player/time preferences do not truncate the persisted decorated rows. Exceptions become explicit errors, whole-scan failure does not reach `scan_finished`, and cancellation returns before saving.

`scan_finished` saves the successful noncancelled attempt through `make_live_snapshot` before rendering raw live results. A future prior currently wins inside `merge_snapshots` through `old_time > new_time`, even against a successfully checked empty list. The immediate live screen may therefore be empty while a later offline Find resurrects prior rows. PR37 already has a pure regression deliberately recording that ordering limitation. PR36 correctly labels a future observation but does not prevent its persistence priority.

PR34 handles malformed display-age metadata without losing rows. PR35 validates string course identity and row shape, deliberately retaining nullable row compatibility. PR36 presents per-course age separately from raw results and BOOK arguments. The proposed policy should change none of those contracts. `merge_snapshots` remains AST-identical to the archived function at review time.

Omitted courses must never enter the exception; preserve their rows, time and stale markers. Failed matching responses must keep the existing good-history fallback, original observation time and stale/reason/attempt metadata. Unknown/naive/malformed or future incoming timestamps do not establish a trustworthy current observation and must retain existing ordering/unknown behavior. Only parse a prior timestamp after finding an eligible matching incoming observation: eagerly parsing omitted history would introduce new overflow failures for records the existing merge does not compare. Extreme matched aware-time conversion overflow should retain the existing fail-closed save behavior.

## Agreed eligibility boundary

Non-error alone is wider than checked tee-time availability. Actual direct-link and Wembley calendar responses also have empty lists and no error; unsupported-round responses use `not_configured=True`. Current exact producers do not emit `stale=True`, but the adapter accepts dictionaries rather than a distinct live-only DTO.

The parent and reviewer agreed to require an incoming list of decorated rows, exclude truthy error/stale/not_configured/direct_booking flags, and exclude any record containing a calendar_availability key. Calendar responses remain on existing ordering: they are observations of calendar status rather than exact tee-time checked-empty results. Collier's `show_when_empty`/official-calendar guidance supplements an actual exact empty response and should not by itself disqualify that response. Do not add broader schema changes, expiry policy, URL rewriting, new empty-course summaries or runtime helper rewrites to this repair.

## Required verification

- Real unchanged-main current checked-empty response versus future saved prior; later offline Find must expose the old row before a fix. Preserve submitted date, round, player/time filters and original file evidence.
- Positive and empty successful replacements for effective future prior values from checked_at, stale_since and envelope; retain untouched original age/URI/metadata for omitted courses.
- Valid newer prior observations, including microseconds within the incoming envelope's second and equivalent aware offsets, remain preferred when no later than sampled now.
- Explicit past per-course time with a future envelope follows per-course time; exact-now prior stays on normal ordering.
- Failed/omitted/non-exact/unknown or future incoming cases retain defined previous behavior and never fabricate checked-empty/freshness.
- Cold cache, other date/round files, cancellation, whole-scan failure and extreme/falsy time fail-closed guards remain intact.
- Global merge function parity, generic shared-download replacement, raw live result/BOOK arguments and dated URLs remain unchanged. Update the one deliberate PR37 future-limit oracle transparently rather than weakening unrelated tests.

No implementation blocker is established by this source review. The eligibility boundary is agreed; the parent must still complete the unchanged actual-main reproduction before coding. A small private prior-filter helper used only by make_live_snapshot is appropriate. It should pair raw previous records with dated copies and return raw survivors, avoiding metadata rewrites. Native Windows scheduling, the historical cache_close timeout, canonical release integration, provider behavior and notification delivery remain unresolved and outside this review.
