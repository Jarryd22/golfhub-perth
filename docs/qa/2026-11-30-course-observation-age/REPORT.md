# Course observation age — 30 November 2026

Cached course cards now distinguish their recorded observation time from the containing snapshot's publication time. A two-hour-old carried course is visibly labelled “Saved result - Last checked 2 hours ago” even under a newly published snapshot. This is a focused display adaptation of the already verified runtime timestamp helpers. It does not implement subset-cache preservation, merge snapshots, expire rows or change booking behavior.

The repair is based directly on PR35, `8198afad08f4cf6297c2a143d37484d44387d09f`, in isolated branch `fix/desktop-course-observation-age-20261130`. Source/test hashes in this report identify the tested uncommitted candidate; the later remote commit and terminal CI are recorded in the draft PR. No prior failure is relabelled as a new discovery or fixed by unrelated tests.

## Existing work and selection

[Current audit](repository-audit/context-audit.json), observed 08:07 Perth, found main unchanged at `25de15b65af6f9dcad4a4d13788fb87ab976df31`, 40 branches, 38 non-data source refs, 33 open drafts #3–35 and zero non-PR issues. All earlier source heads/draft identities were unchanged; PR35 is the only expected addition. Its course-identity guard does not resolve observation age or subset saving. [Coverage inspection](repository-audit/subset-age-coverage.json) found no competing desktop adapter. Both update repositories remain unchanged and README-only on main; designated latest releases are Windows 5.1.17 and Android 0.1.19. The older Android 0.1.8 is list-first only. These are metadata observations, not installed-client/updater or asset checks. Cache/news head movement is not evidence of healthy course data; the separate hourly watch was not duplicated.

The original dirty checkout and all 14 recorded dirty/untracked files remain preserved. November 27–29 worktrees retain their exact clean heads; no checkout, reset, prune or source-stack combination was used. Relevant repository/local instruction inventory is unchanged; no applicable AGENTS or local skill files were found. The parent previously resolved the two unavailable named guides, so that prerequisite was not reopened.

The November 27 subset/age failure and November 28 bundle/desktop parity evidence remain preserved in local QA commits `934ef94cd422616d12800be79e3539598b9404de` and `35b35d797c24d37174f272870209f4efbbdd5eac`. November 29 [PR35 evidence](../2026-11-29-course-identity/REPORT.md) is part of this branch's ancestry. Today's baseline replay checks the known age presentation gap on PR35; it is not an assertion that subset loss was newly discovered. Existing weather/provider/Wembley repairs and the historical Windows timeout investigation are not duplicated.

## Narrow adapter and compatibility

New `app/cache_observations.py` reuses the exact ASTs of `timestamp` and `dated_results` from the preserved runtime `app/cache_schema.py` member, SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`. Whole ZIP SHA256 remains `63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30`. No service module, public search DTO, validator or merge implementation is transplanted. Desktop raw snapshot fields and nullable/nested-row validation retain their own contract.

The preserved precedence is truthy `checked_at`, then truthy `stale_since`, then envelope `generated_at`. A truthy malformed course time remains unknown instead of falling back to a fresh publication. The wrapper records the time's source on copies. Explicit course time says **Last checked**; envelope-only time says **Snapshot updated**, without claiming an independently recorded course check. Unknown/naive values say **Check time unavailable** or **Snapshot time unavailable**. Future timestamps are explicitly identified instead of being clamped to a fresh-looking age. Extreme aware-date UTC conversion overflow is caught at the display boundary. Existing `stale` adds a generic **Saved result** prefix; it does not invent a failure cause or expose raw provider errors. Direct course links and unannotated live results receive no observation-time claim. There is no 15-minute cutoff or new refresh/expiry policy.

Single-date and batch renderers pass a separate lookup of copied observation metadata into each ResultCard. Each lazy day captures its own lookup alongside the submitted date/filter context. Raw result dictionaries, rows, `last_results`, BOOK arguments, counts, card eligibility and persistence remain unchanged. This separation was chosen during review before application changes, because the established result/booking equality tests are part of the compatibility contract. All 44 prior startup class methods/helpers remain AST-identical; no assertions were weakened.

## Before and after

| Check | Exact PR35 application | Repaired application |
|---|---|---|
| Same actual-main premerged-cache harness, four journeys | 82/86 assertions pass; four known age-distinction failures | 86/86 assertions pass; zero callback/execution errors |
| Same frozen startup module, seven added methods | 22/28 methods pass; six fail, 20 assertion/subcase records; exit 1 | 28/28 pass; exit 0 |
| New pure observation adapter suite | No artificial missing-module baseline import attempted | 13/13 methods; 84/84 subtests; exit 0 |
| Final applicable aggregate | Not rerun as a baseline aggregate | 397/397 methods; 28 isolated processes; zero failures/errors/skips |

The real-main probe uses exactly the preserved November 28 script, unchanged for baseline and repair. It runs `ui.main()`, real initial timers, Qt event loop, cache workers, real isolated saved files and normal ownership release. The HTTP boundary raises a controlled offline error; socket/DNS/live-provider/booking-dialog/hold paths are blocked. Only the previously vetted stdlib archive member executes to prepare premerged fixture files before the app starts. **This is not desktop merge/save integration.** Each child has the existing 20-second driver deadline and 30-second process bound. All eight child processes (four per run) and both launchers exit zero; launcher success alone is not baseline assertion success.

The four cases cover single/two dates, 9/18 holes, Any/four players, fresh/checked-empty/failed-refresh-fallback A and a carried B. Find, lazy expansion and pending date/round/group/time/course edits preserve submitted result context. Eleven actual BOOK mouse clicks per run retain their exact dated row URL; five existing Open Normally modal choices build navigation-only plans, with no hold scripts or real browser access. Saved bytes remain identical during read-only Find and BOOK. Historical fixture calendar dates November 29–30 with fake Perth today November 28 are intentionally retained; this is controlled replay, not a live-date availability observation.

New Qt regressions additionally exercise actual rendered labels for malformed/naive/future course times, timestamp precedence, snapshot-only wording, stale prefixes, direct/live exclusions, saved startup without byte changes, and lazy dated BOOK context with untouched raw dictionaries. The pure suite covers grammar boundaries and old ages without expiry; equivalent aware offsets around Perth midnight; future time by one microsecond; invalid, naive, falsy and overflow values; spoofed private-kind overwrite; direct/live suppression; and copy/metadata preservation. Two subtests use a Python-only truthy tuple; the other 82 payload cases are JSON-representable. These counts are subcases, not 84 additional test methods. The pure suite imports only the new stdlib adapter, not Qt, providers or workers.

Visual inspection at 1000×730 confirms the new text is readable in existing Muted/Warning styling: [before](main-baseline/single9_four_empty/pending-controls-retained-results.png) and [after](main-repaired/single9_four_empty/pending-controls-retained-results.png). The Maylands card now shows its saved two-hour-old observation separately from the snapshot badge. Existing date-punctuation corruption and Qt stylesheet warnings remain; no native accessibility or user-feedback claim is made. Lazy cards compute their age when built; there is no new idle update timer.

## Commands and evidence

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261130-observation-age/run-premerged-ui.py --root /workspace/golfhub-20261130 --output /workspace/scratch/golfhub-20261130-observation-age/main-baseline
QT_QPA_PLATFORM=offscreen /workspace/golfhub-perth/.venv/bin/python -m unittest discover -s tests -p test_startup_cache.py -v
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261130-observation-age/run-premerged-ui.py --root /workspace/golfhub-20261130 --output /workspace/scratch/golfhub-20261130-observation-age/main-repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261130-observation-age/run-aggregate.py --root /workspace/golfhub-20261130 --output /workspace/scratch/golfhub-20261130-observation-age/final-aggregate
/workspace/golfhub-perth/.venv/bin/python -m py_compile app/cache_observations.py app/qt_golfhub_app.py tests/test_cache_observation_age.py tests/test_startup_cache.py
/workspace/scratch/actionlint-1.7.12/actionlint
git -c core.whitespace=cr-at-eol diff --check
```

The startup command ran once before and once after the application change, retaining [baseline log](qt-baseline.log) and [repaired log](qt-repaired.log). [Root verification](root-verification.json) records commands, exits, source hashes and baseline failure methods. [Pure-suite report](regressions/RESULT.md) records its exact guarded-runner command and first execution. [Main baseline](main-baseline/summary.json), [main repaired](main-repaired/summary.json) and [aggregate](final-aggregate/summary.json) retain all per-case/module logs and outcomes. Raw logs are retained unchanged; [packaging record](log-packaging.json) confirms none required compression for trailing whitespace. Original scratch logs remain intact.

Python 3.12.14 / Qt 6.11.2, Linux offscreen; isolated application/cache/temp directories and blocked sockets/browser. Aggregate breakdown is **242 desktop CI + 118 cache/integrity + 37 additional = 397 methods**, including earlier startup/date/calendar/round/course/player/time/context/error/offline/link, provider/weather fixture and lifecycle regressions. The unchanged lifecycle suite ran once as ordinary regression coverage, not a repeated Linux diagnosis of the historical Windows failure. New pure tests are included by the existing cache discovery glob; no workflow changes are required. No new 50-combination smoke pass or full-window exhaustive run is claimed.

Compilation, actionlint and source whitespace checks pass. [Independent review](reconciliation/final-review.md) checks the final implementation, tests, counts and screenshot; [preservation audit](final-preservation.json) checks worktrees, final hashes and unchanged workflow triggers. Final whole-staged-patch and artifact checks are completed before publishing. Draft push selects ordinary Windows desktop push/PR and Linux cache PR CI only. All-event/attempt exact-head checks and remote/merge-tree verification are recorded after publication in the PR, with raw publication evidence outside the checkout to keep the tested head unchanged.

## Remaining gaps and failures

Expected baseline failures remain retained: four actual-main assertions and six new Qt methods/20 failure records. All existing Qt methods passed; the separate direct/live exclusion control also passed baseline. No executed Nov30 test timed out or needed a corrected retry. Two premature scratch-file lookups returned ENOENT while a delegated file was still being prepared; they are recorded in root verification and were not access denials. The independent final audit also initially used an incorrect core filename, corrected it from the runner mapping, and retained that ENOENT lookup in its failed-actions record. Historical failed executions remain in their earlier reports, including November 29 packaging/local-tracking recovery. No denied route or docs-only publication was retried.

**Still open:** selected-subset live saves still overwrite unqueried saved courses; absence/checked-empty courses without existing cards do not gain a per-course age label; label aging while idle; canonical desktop/mobile/runtime/release-candidate integration. The old Windows `cache_close` failure at code `9ed31ad463e00637732162e0592442ae3f66668a`, run `39524383636`, job `118975503438` remains unresolved (76 passed/one 30-second timeout). Later green checks and Linux non-reproductions do not resolve it; [historical follow-up](../2026-10-21-midnight/ci-followup/REPORT.md). The next supported integration can evaluate the already verified merge helper at the live-save boundary, preserving cancellation/date/round/empty semantics and keeping shared-download replacement separate. This pass does not implement that next step or declare a canonical release candidate.

**Inspection only / not performed:** branch/PR/release metadata and workflow source were inspected; no new live published-cache/course freshness claim is made. Installed Windows/Android, native screen-reader/focus/scaling/resume, idle-age updates, live provider/weather/bookability, real browser/booking/holds, notifications/alert worker delivery, updater/signatures/assets, performance benchmarks and competitor research were not tested. Forecast-horizon wording remains deferred; the synthetic Perth-boundary coverage here is observation timestamp interpretation only. No merge, deployment, release, production/manual dispatch, credentials/security change, force push, spending or outreach occurs. No new action was denied or left uncertain during local repair/testing.

## Tested source hashes

| File | SHA-256 |
|---|---|
| `app/cache_observations.py` | `5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e` |
| `app/qt_golfhub_app.py` | `c62ca6fe6cfaf409e49c387a456dd2ffb333b167de249ffc22178a79414a8b78` |
| `app/shared_cache.py` | `550cf1022e2d298a6121d4e37568b00ba0aa87ffb00c2f770ad30ec661f74eb2` |
| `tests/test_startup_cache.py` | `0a81ce53b916cbac8abdf3f5683971cf06edefdbfddcd357d44ee235470ac38b` |
| `tests/test_cache_observation_age.py` | `58a1055f736af1622ddf49eb822d4c7a0006f6504e50d6d3b9869acd19506cbf` |
