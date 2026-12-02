# Desktop clock-skew recovery — 2 December 2026

A saved course observation ahead of the desktop clock no longer overrides a successful current exact tee-time response. After a clock correction, a genuinely checked-empty response stays empty on later offline Find instead of resurrecting the previous BOOK row. Failed and omitted courses keep their original observations and future-time warnings.

This is a 19-line desktop save-policy change over PR37 `b800958434d72f4c0107b4750fdda0eda5382ce8`, on isolated branch `fix/desktop-future-observation-20261202`. It does not change the preserved global merge function, shared-download ordering, provider behavior or age presentation. The prior subset repair remains intact. Exact remote head and CI are pending at this prepublication report commit and will be recorded in the draft PR after publication without changing the tested source.

## Current state and selection

The [fresh audit](repository-audit/context-audit.json) confirms 42 branches, 40 non-data source refs, 35 open drafts #3–37 and zero non-PR issues. Main remains `25de15b65af6f9dcad4a4d13788fb87ab976df31`. All earlier source/draft identities are unchanged; PR37 is the only expected addition. Its existing test and cumulative backlog explicitly leave future-prior ordering open. [Source coverage](repository-audit/future-prior-coverage.json) found no competing repair, so this is a continuation of that known edge, not a newly discovered production incident.

[Update repository metadata](repository-audit/update-repos.json), observed 08:13 Perth, remains unchanged: Windows main `b53909b8edac42055071e01914aff7d1921a8305`, designated release 5.1.17; Android main `cfec2bbd6205edae0f733f6931e0e535db284e48`, designated release 0.1.19. Both main trees are README-only. Android 0.1.8 is list-first, not designated latest. No release assets, installed updater or device checks are claimed.

The original dirty checkout and 14 dirty/untracked files, plus five clean November 27–December 1 worktrees, remain preserved. Prior reports, cumulative checklist/backlog and local runtime/desktop work were inspected. No applicable new AGENTS/SKILL files were found; the parent previously resolved the unavailable named guides. The hourly public-cache/weather watch was not duplicated, and no denied history/asset/docs-only publication route was retried.

## Reproduction and narrow policy

The actual app entry point first saves a successful B result with the isolated cache clock two hours ahead. That write is made by the real live-save callback; provider fixtures supply no observation timestamps. The clock is then restored, and a second live query genuinely returns no B rows. PR37's live UI correctly shows empty results, but its merge trusts the earlier future timestamp and saves the old 9am row. Offline Find restores that row and its BOOK button, with the existing future-time warning. This demonstrates reachability through normal app writes under controlled clock skew, not natural incidence or real provider bookability.

`make_live_snapshot` now prepares a copy of prior results before calling the unchanged merge. It removes a prior record from that comparison only when all these conditions hold:

- There is a matching successful exact response: `decorated_rows` is a list; error, stale, direct-booking and not-configured flags are not truthy; no `calendar_availability` key is present.
- Its effective observation timestamp is valid, aware and no later than the current full-precision UTC clock.
- The prior effective observation timestamp is later than that clock.

The ordinary merge then accepts the incoming exact result, including an intentionally empty list. “Future” means relative to this desktop clock; timestamps alone do not prove which clock was wrong. This is a replacement rule for a completed local exact response, not a new expiry threshold or global freshness policy.

Timestamp precedence stays `checked_at`, then `stale_since`, then the containing snapshot time. A future publication timestamp cannot invalidate a genuine past per-course timestamp. Comparing against the full clock rather than second-rounded `generated_at` preserves legitimate newer prior observations within the same second. Valid newer history at or before now still wins over older incoming observations under the existing merge. Surviving raw records are retained without timestamp rewriting. Only eligible matched records reach timestamp parsing, so unrelated extreme timestamps do not introduce new save failures.

Failure, omission, cancellation, cold-cache shape, independent date/round files, unknown-age save refusal and existing validation remain intact. Calendar-only, direct-link, stale, unsupported, null/missing-row and invalid/future incoming observation cases keep the original merge behavior; they are not silently treated as verified exact emptiness. The runtime ZIP and global merge AST remain unchanged, as do the Qt application, providers, shared downloads, date/filter logic, BOOK code and all five workflows. No second general merge implementation is introduced.

## Before and after

| Verification | Exact PR37 application | Repaired application |
|---|---|---|
| Same frozen real-main harness, ten cases | 152/186 assertions pass; 34 fail | 186/186 pass |
| Same cache regression file | 21/24 methods pass; three fail across nine subtests | 24/24 methods; 65/65 subtests pass |
| Same startup regression file | 30/32 methods pass; two fail | 32/32 pass |
| Final applicable aggregate | Not repeated as a baseline aggregate | 425/425 methods, 28 isolated processes; zero failures/errors/skips |

The [entry-point report](entrypoint/REPORT.md), [baseline summary](entrypoint/baseline-final/summary.json) and [repaired summary](entrypoint/repaired/summary.json) retain each assertion and actual value. The corrected frozen script has SHA256 `b8dc26e46954d07843c81221beebd4dc4231721df3b0a7b022390b77f29f0717`. All ten cases and both launchers complete with zero execution/callback errors; baseline assertion failures are not hidden by successful process exits.

The cases cover the two-live-save clock correction, explicit and envelope-only future times, fresh positive replacement, error fallback, omission, cancellation, separate date/9-hole keys, and controls changed while a worker is gated. The two-live-save case improves 15/20 to 20/20 assertions. Error, omission and cancellation controls pass before and after. Each run records 20 intercepted offline cache reads and 11 synthetic provider-boundary calls, with identical before/after cache key sets and no unexpected files. Dated source URLs, full rows and submitted group/time/date/round context remain correct.

`main()` runs real Qt widgets, timers, worker threads, callbacks, Find/Refresh/Stop controls and temporary disk files. Fixtures wrap show to attach a driver/set initial controls, set the booking-day clock, temporarily shift only the cache clock, intercept expected dialogs, and stub external cache/provider boundaries. Sockets/DNS, browser, BOOK handoff, assist creation and unexpected dialogs are guarded. Each child has a 20-second driver deadline and 30-second process bound. This new probe performs no BOOK clicks; existing booking/context regressions run in the aggregate. The runtime archive is hashed, not executed.

The [regression report](regressions/RESULT.md) records seven new pure methods and two new Qt methods. Existing future-ordering assertions remain intact, now explicitly testing the unchanged global merge; new desktop assertions establish the narrower override. No other prior test function changes. Boundary controls include same-second before/equal/one-microsecond-after comparisons, valid same-second newer data, equivalent aware offsets, per-course versus envelope precedence, non-exact exclusions, malformed incoming times and omitted extreme timestamps. Subtests are not additional test methods.

Offscreen inspection at 1000×730 compares [before](entrypoint/baseline-final/two_live_empty_b/offline-find.png) and [after](entrypoint/repaired/two_live_empty_b/offline-find.png). The resurrected future 9am BOOK row is replaced by the existing checked-empty panel with one observed feed. Successful positive replacement displays its current observation; failed fallback retains the stale/future warning. Ordinary empty integrated results have no course card or age label; this pass does not add hidden-course/empty-card presentation. Existing date punctuation and style warnings remain. No user feedback, native accessibility or performance gain is invented.

## Commands and evidence

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/entrypoint/run-entrypoint.py --root /workspace/golfhub-20261201 --output /workspace/scratch/golfhub-20261202-clock-skew/entrypoint/baseline-final
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/entrypoint/run-entrypoint.py --root /workspace/golfhub-20261202 --output /workspace/scratch/golfhub-20261202-clock-skew/entrypoint/repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-pure.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261202/tests/test_cache_subset_merge.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/pure-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-pure.py --root /workspace/golfhub-20261202 --test-file /workspace/golfhub-20261202/tests/test_cache_subset_merge.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/pure-repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-startup.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261202/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/startup-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-startup.py --root /workspace/golfhub-20261202 --test-file /workspace/golfhub-20261202/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/startup-repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/run-aggregate.py --root /workspace/golfhub-20261202 --output /workspace/scratch/golfhub-20261202-clock-skew/final-aggregate
/workspace/golfhub-perth/.venv/bin/python -m py_compile app/shared_cache.py tests/test_cache_subset_merge.py tests/test_startup_cache.py
/workspace/scratch/actionlint-1.7.12/actionlint
git -c core.whitespace=cr-at-eol diff --check
```

Python 3.12.14 / Qt 6.11.2, Linux offscreen with isolated runtime/cache directories. [Final aggregate](final-aggregate/summary.json): **246 desktop + 142 cache/integrity + 37 additional = 425 methods**, all passing. Existing startup/search/date/round/course/group/time/booking-link/error/offline and synthetic provider/weather regressions run. Lifecycle coverage is one ordinary regression pass, not a new Linux diagnosis of the historical Windows issue. Alert coverage is offline integrity/source-contract coverage, not worker or delivery execution. No exhaustive smoke matrix, live cache audit or current forecast claim is made.

Compile, actionlint and source whitespace checks pass. [Independent review](reconciliation/final-review.md) verifies the policy and evidence; [preservation audit](repository-audit/final-preservation.json) reconciles all 37 tested files, five unique source files, raw counts, protected worktrees and unchanged workflow/archive bytes. [Workflow preflight](repository-audit/workflow-preflight.json) selects ordinary Windows desktop push/PR and Linux cache PR CI only. Exact remote/all-event/all-attempt CI and merge-tree verification will be recorded after publication outside this checkout and in the draft PR.

Complete raw main-run directories are preserved byte-for-byte in [per-run ZIPs](entrypoint/PACKAGING.md), with summary JSON and selected images directly browsable. [Packaging records](raw-artifact-packaging.json) hash every archive member against untouched scratch files. This avoids duplicating all per-case JSON and screenshots in the review diff; no raw logs or failed evidence are edited. The [packaging record](log-packaging.json) also records gzip preservation of a baseline log and both frozen harness scripts; decompress them to recover their exact tested bytes. Other evidence remains directly readable.

## Failed attempts and remaining limits

The first frozen harness and preimplementation baseline remain preserved (also 152/186, zero execution/callback errors). Before any repaired run, source inspection caught an empty-only oracle that incorrectly demanded a course age card where the existing UI intentionally has only an empty panel. It was corrected to inspect the saved observation time and absence of a future warning; positive-card assertions are unchanged. The final script was frozen before the definitive baseline/repaired comparison. Both scripts, freeze records and the original run remain; no application change was made to satisfy that incorrect UI assumption. A review also corrected the final freeze record's timing description; the v1 record remains untouched.

An independent read-only hash check initially omitted a tests/ filename prefix, returned FileNotFoundError before writing, then succeeded with the corrected path; this is recorded in review metadata, not a product/test failure or denial. The first whole-staged whitespace check rejected an extra EOF blank line in each frozen diagnostic harness script. Both are retained byte-exact in gzip; the final whole-staged whitespace check passes. No tested script or application behavior was changed. There were no unexpected repaired test failures, timeouts or environment/setup failures today. Baseline failures are retained. December 1 fixture/setup/packaging failures and earlier historical failures remain in their prior reports. The Windows `cache_close` failure at code `9ed31ad463e00637732162e0592442ae3f66668a`, run `39524383636`, job `118975503438` is still unresolved: 76 passed and one 30-second timeout. Later green checks do not prove a fix; [historical follow-up](../2026-10-21-midnight/ci-followup/REPORT.md).

Still open: canonical desktop/mobile/runtime/release integration; missing-course/no-card coverage and idle aging; inability to persist a fresh subset when a carried observation has wholly unknown age; non-exact/future-incoming ordering outside this narrow policy; multi-process/external-writer coordination. Clock skew is simulated, not measured on installed devices. The repair does not assert that all future timestamps are corrupt, and it does not guarantee live availability or bookability.

Not performed: installed Windows/Android UI, native focus/screen-reader/scaling/resume, live provider/weather/bookability, real browser/booking/holds, notification delivery, updater/assets/signatures, performance benchmarks or competitor research. No merge, deployment, release, production/manual dispatch, credentials/security change, force push, spending, outreach or denied-route retry occurs. No new action is denied or left uncertain during local work.
