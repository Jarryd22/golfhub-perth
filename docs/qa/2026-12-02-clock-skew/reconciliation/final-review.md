# December 2 independent implementation and evidence review

No material correctness or scope blocker found. The 19-line desktop adapter implements the agreed policy and is supported by an unchanged-source actual-main reproduction, focused regression failures, and repaired results. This is a correction to PR37's documented future-history limitation, not evidence of a newly observed production incident.

Reviewed `/workspace/golfhub-20261202` with base PR37 `b800958434d72f4c0107b4750fdda0eda5382ce8` and uncommitted candidate bytes. Final `app/shared_cache.py` SHA256 is `f06a0fcaec318dd223013de7bee6d9328d0df3131899a82f9b5b15bf707652ac`. [Metadata](final-review-metadata.json) records source/test hashes, static comparisons and evidence counts. The reviewer ran no application, test, provider, browser, booking, notification or remote action; conclusions below come from source and recorded evidence inspection.

## Implementation

`make_live_snapshot` remains the only changed existing application function. It samples full-precision aware UTC time after reading the validated same-date/round previous file and applies a small private filter before the unchanged global merge. Only a matching non-error, non-stale, non-direct, supported exact result with a decorated-row list and no calendar_availability key can trigger the exception. Its effective timestamp must be aware and no later than now, while the prior effective timestamp must be later than now.

The filter preserves raw surviving dictionaries, not the dated copies used for comparison. It does not fabricate or clamp timestamps, change schema/URLs/rows, or rewrite the original payload. Effective-time precedence remains checked_at → stale_since → generated_at. An explicit past course time remains authoritative despite a future envelope. A valid newer prior observation within the same rounded envelope second remains preferred if no later than the full-precision current sample. Omitted records are not parsed for comparisons, avoiding a new overflow failure for carried extreme timestamps.

Cold-cache passthrough, unknown-carried-time rejection and the existing atomic writer remain intact. Failed matching results still use the unchanged stale good-history fallback. The current live screen continues to render the raw attempt, and cancellation/whole-scan failure still avoids saving. Non-exact, malformed/naive or future incoming observations retain existing global ordering; this does not imply that a still-newer future incoming timestamp can never replace history. Matched conversion overflow remains fail-closed through the existing save exception guard.

Static checks confirm that every other existing shared-cache function is unchanged, all other app modules and workflow files are byte-identical, and merge_snapshots/timestamp/dated_results retain exact archived AST parity. The ZIP is unchanged. No native lifecycle, generic shared-download ordering, freshness expiry threshold or canonical DTO integration was added.

## Reachability and tests

Current exact live producers emit full decorated-row lists, including genuine empty lists, without per-course timestamps. The snapshot envelope records completion. The two-live application case creates future-dated history through the real live-save path under an injected ahead clock, restores the normal clock, completes another empty live check, and then performs offline Find. Thus the reproduced inconsistency does not depend only on inserting an impossible producer-only field. Clock adjustment is scoped to a fixture datetime class; no system clock was changed.

The frozen focused files contain seven new pure methods and two new Qt methods. All previous startup methods/helpers are AST-identical. The one deliberately updated prior pure test still asserts the same global newer-time/future-label behavior; it now calls merge_snapshots directly. New desktop tests independently establish the intended exception. No unrelated assertion was weakened and no test method was removed.

| Recorded run | Baseline | Repair |
|---|---:|---:|
| Pure merge suite, 24 methods | 21 passed, 3 failed; 9 failed subtests of 65 | 24 passed; 65/65 subtests |
| Startup suite, 32 methods | 30 passed, 2 failed | 32 passed |
| Frozen actual-main harness, 10 cases | 152/186 checks passed; 34 failed | 186/186 passed |
| Final aggregate, 28 isolated module processes | Not rerun as a baseline aggregate | 425/425; zero failures/errors/skips |

The aggregate sum is 246 desktop-selected + 142 cache/integrity + 37 additional methods. Every aggregate process exits zero. The focused comparisons have zero errors/skips/timeouts. Per-case main evidence confirms all ten child processes complete and exit zero, no callback/execution errors or attempted blocked external calls occur, and source hashes remain stable. A zero baseline process exit is harness completion, not a pass for its 34 failed behavioral checks.

Tests cover positive/empty replacement, all three effective-time sources, full-precision boundary equality, explicit per-course precedence, omissions, errors, unknown/naive/future/extreme values, non-exact exclusions, payload immutability, real isolated persistence and offline reload. Existing independent-date/round, cancellation, generic/shared replacement, validation and unknown-age regressions remain selected. The main harness also exercises pending control changes and independent date/round files without changing submitted context.

I inspected the paired two-live offline screenshots. Baseline shows the resurrected Maylands 9:00 am row and future-time warning; repair shows zero matching times and no tee-time card. JSON/file assertions establish the persisted timestamp and empty list; the empty screenshot does not display a per-course age label. Existing date-text encoding and broader no-card coverage limitations are not new repairs here.

## Retained history and limits

The initial v1 actual-main baseline (152/186, 34 failures) was completed before implementation and remains preserved. Before repaired replay, source review found that the initial empty-only age oracle expected a ResultCard which the existing UI does not create for an ordinary checked-empty course. The final oracle checks the stored current observation and absence of a visible future warning while retaining exact row/persistence assertions; the positive-result age-label check is unchanged. The corrected final script repeats the baseline against untouched exact PR37 before the matched repaired replay. Final frozen-harness metadata now accurately distinguishes that timing from the original preimplementation freeze; its prior metadata is preserved.

The real-main diagnostic uses actual QApplication entry/event loop, timers, QThreads, thread pools and isolated file persistence. Fixtures substitute provider/shared-cache responses, the cache/booking-day clock, initial controls/show driver and forbidden external paths. BOOK is blocked rather than invoked in these new cases; dated URLs and original BOOK arguments are preserved by source inspection and existing aggregate regressions. No native Windows/Android, deployed-provider, live bookability, notification delivery or clock-synchronization verification is claimed.

The ordinary unchanged Linux lifecycle module passes within the aggregate; it does not diagnose or resolve the historical Windows cache_close timeout. Future metadata is interpreted relative to the desktop clock, not proven corrupt. Unknown-time durable-save refusal, generic shared replacement, native scheduling and broader canonical release integration retain their documented limits. Remote publication and exact-head CI are the parent's remaining completion steps; this review has not performed them.
