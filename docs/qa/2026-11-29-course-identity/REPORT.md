# Desktop cache course-identity validation — 29 November 2026

The desktop accepts malformed course identities that can stop its initial shared-cache check or replace a valid saved cache before rendering fails. Reusing the existing runtime contract's string-identity condition at the desktop snapshot boundary fixes this confirmed gap. The production change is one condition in `app/shared_cache.py`; it leaves the existing recovery paths in charge.

This is a controlled Linux source/offscreen reproduction, not an observed production incident or an installed-device test. The repair is stacked directly on PR34, `0966d186d70a70313697293174010ebb58eff789`, on `fix/desktop-cache-course-identity-20261129`. The tested working-tree hashes below identify the exact repaired code before its publication commit. Remote head, all-event CI and checkout-tree verification are recorded after publication in the draft PR; they are not inferred from local passes.

## Selection and reconciliation

[Current repository audit](repository-audit/context-audit.json) at 08:16–08:18 Perth found main `25de15b65af6f9dcad4a4d13788fb87ab976df31`, 39 branches, 32 open drafts #3–34 and no non-PR issues. All 37 source heads and all draft heads/bases were unchanged; only cache/news data heads moved. Both update repositories remain README-only on main. Designated releases remain Windows 5.1.17 and Android 0.1.19; the older Android 0.1.8 appears first in a list but is not the designated latest. These are repository/release metadata observations, not updater or device checks. No hourly cache audit or denied production-history route was repeated.

[Targeted duplicate audit](repository-audit/identity-validator-duplicates.json) inspected validators across 37 current source refs and 28 known local files with no read/parse errors. None has a desktop string-identity guard. The exact unchanged runtime ZIP already has `isinstance(result.get("site_name"), str)` in `app/cache_schema.py`. This repair reuses that requirement, without importing the module, replacing the validator or adapting the public search response. PR19's row-shape checks, PR30's save-failure recovery and PR34's unknown-age handling are retained and regression-tested.

[Reconciliation review](reconciliation/FINDINGS.md) keeps desktop raw snapshots and public schema-1 search DTOs distinct. Sharing a schema number does not make `results/decorated_rows/source_url` interchangeable with `days/courses/times/booking_url`. Missing/null row collections stay supported by the desktop, and nested non-object rows stay rejected. The two identity acceptance differences from November 28 are deliberately closed; the two row-shape differences remain. No whole-bundle transplant, timestamp/expiry policy, subset merge, coverage counter or booking URI change is included.

Prior local-only evidence remains preserved separately:

- November 27, `934ef94cd422616d12800be79e3539598b9404de` on `qa/local-verification-20261127`: 85 regressions passed; ten actual-main journeys had 102/117 assertions passing, with 15 failures confirming subset overwrite and missing stale-age warnings. Earlier incorrect Morning expectations and their failed run remain in that report. Full local report: `/workspace/golfhub-20261127/docs/qa/2026-11-27-subset-freshness/REPORT.md`.
- November 28, `35b35d797c24d37174f272870209f4efbbdd5eac` on `qa/local-verification-20261128`: 27 bundle diagnostics passed; seven validation cases had four differences; four premerged desktop cases passed 82/86 assertions with four known stale-warning failures; 11 dated BOOK handoffs were intercepted. Full local report: `/workspace/golfhub-20261128/docs/qa/2026-11-28-bundle-parity/REPORT.md`.

Those historical checks were inspected, not rerun or counted as new passes today. Their full local-only documentation chains are not republished in this repair. The original dirty checkout and all 14 dirty/untracked file hashes remain preserved, along with both clean local QA commits; see [preservation evidence](final-preservation.json). No applicable checkout AGENTS or local skill files were found; the parent's earlier resolution of the two unavailable named guides remains in force.

## Before and after

The unchanged PR34 validator accepts `site_name=[]` and `{}`. On startup, `show_initial_cache → render_snapshot → add_direct_results` reaches membership in the selected-name set and raises `TypeError` before the normal 100 ms shared-cache timer is started. A malformed shared download is also accepted and persisted before its UI callback fails, damaging usable saved bytes and leaving a checking-cache header.

The guard rejects an invalid course result before render/save. An invalid local snapshot follows the existing cache-miss recovery and fetches the healthy synthetic shared response. An invalid shared response leaves the previous valid saved file byte-for-byte intact and restores the existing saved-data presentation. The whole malformed payload is rejected, consistent with existing invalid-row handling; valid rows are not silently salvaged from it.

| Evidence | Exact PR34 application | Repaired application |
|---|---|---|
| Ten new pure regression methods | 4 pass / 6 fail; 29 failed subtests among 54; no errors/skips; exit 1 | 10/10 methods and 54/54 subtests pass; exit 0 |
| Startup module with identical added regression | 20 pass / 1 errored method; two list/object TypeError subcases; exit 1 | 21/21 methods pass; exit 0 |
| Same real-main probe, five cases | 19/35 assertions pass, 16 fail; four Qt callback TypeErrors | 35/35 assertions pass; zero callback/driver errors |
| Final applicable aggregate | Not rerun on baseline | 377/377 methods pass; 28 processes; zero failures/errors/skips |

The actual-main probes all completed and child/launcher processes exited zero in both versions. Their exit criterion is completion, not assertion success. Baseline `execution_errors: 0` excludes the four separately recorded callback errors; it must not be reported as an error-free run. Raw failures remain in [main-baseline](main-baseline/summary.json), [pure baseline](regressions/baseline/summary.json) and [startup baseline log](startup-baseline.log). Final counterparts are [main-repaired](main-repaired/summary.json), [pure repaired](regressions/repaired/summary.json), [startup repaired log](startup-repaired.log) and [aggregate](final-aggregate/summary.json).

The malformed identity corpus includes missing, null, bool, integer, float, list and object names. Only list/object values reproduce the unhashable crash; the other non-string forms were previously hashable and silently unmatched. All now follow the existing string-identity contract. Empty and unknown string names remain accepted; no catalog-membership or nonempty-name rule is introduced. Compatibility tests retain optional/null rows, custom metadata, nested-row rejection, unknown age and valid downloads after write failure. Mixed valid/invalid records are tested first, middle and last. Invalid downloads cannot create a new cache or replace an existing one.

All 43 pre-existing startup class methods/helpers are AST-identical; the sole startup addition has two subcases. The pure regression file is new and runs under the existing `test_cache*.py` CI discovery pattern without Qt dependencies. Existing tests and timeouts were not loosened.

## Execution and visual evidence

Python 3.12.14, PySide6/Qt 6.11.2, Linux, `QT_QPA_PLATFORM=offscreen`, isolated application/cache/temp directories. The actual-main harness uses a fixed Perth calendar date of November 29, a November 30 / 18-hole / four-player Araluen selection, and real initial timers, event loop, CacheWorker/QThreads, JSON parsing and disk persistence. Only the external HTTP transport returns in-memory fixture JSON. Socket/DNS, browser, live-provider fetch and booking-dialog boundaries are blocked; no blocked call was attempted. Each child has an unchanged 20-second driver deadline and 30-second process bound. The unit startup helper intercepts scheduling; real-worker evidence comes from the separate main probe, not that unit test.

The five main cases are healthy control, malformed local list/object identities, and valid saved data followed by malformed shared list/object identities. Screenshots and per-case input/output JSON accompany each. Visual inspection of the [baseline local case](main-baseline/local_list/terminal.png) and [repaired local case](main-repaired/local_list/terminal.png) confirms the empty initial screen becomes the normal 9:00 am shared-result card. Invalid shared cases retain the earlier 8:00 am saved row after repair. Known date-punctuation corruption and Qt `Unknown property cursor` warnings remain visible/preserved; this repair does not claim to fix those or establish native visual/accessibility quality.

Commands executed (from the repair root unless `--root` selects baseline):

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261129-course-identity/run-main-probe.py --root /workspace/golfhub-20261129 --output /workspace/scratch/golfhub-20261129-course-identity/main-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261129-course-identity/run-main-probe.py --root /workspace/golfhub-20261129 --output /workspace/scratch/golfhub-20261129-course-identity/main-repaired
python -B /workspace/scratch/golfhub-20261129-course-identity/regressions/run-regressions.py --root /workspace/golfhub-20261121 --test-file /workspace/scratch/golfhub-20261129-course-identity/regressions/test_cache_course_identity.py --output /workspace/scratch/golfhub-20261129-course-identity/regressions/baseline
python -B /workspace/scratch/golfhub-20261129-course-identity/regressions/run-regressions.py --root /workspace/golfhub-20261129 --test-file /workspace/scratch/golfhub-20261129-course-identity/regressions/test_cache_course_identity.py --output /workspace/scratch/golfhub-20261129-course-identity/regressions/repaired
QT_QPA_PLATFORM=offscreen /workspace/golfhub-perth/.venv/bin/python -m unittest discover -s tests -p test_startup_cache.py -v
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261129-course-identity/run-aggregate.py --root /workspace/golfhub-20261129 --output /workspace/scratch/golfhub-20261129-course-identity/final-aggregate
/workspace/golfhub-perth/.venv/bin/python -m py_compile app/shared_cache.py tests/test_cache_course_identity.py tests/test_startup_cache.py
/workspace/scratch/actionlint-1.7.12/actionlint
git -c core.whitespace=cr-at-eol diff --check
```

Main-baseline ran before the application patch; main-repaired after it, using the same probe bytes. The startup command ran once before and once after with the same test bytes and separate retained logs. The aggregate runner uses `python -X faulthandler -c <retained guarded runner> <pattern>` per module; its complete code, module list, logs and source/test hashes are retained here. Aggregate breakdown is **235 desktop CI methods + 105 cache/integrity methods + 37 additional methods = 377**. This includes prior date, round/course/player/time controls, saved context, empty/error/offline, booking guards, cache/provider/weather fixture and lifecycle regressions. It is not a new exhaustive 50-combination smoke pass or live service/alert execution. The ordinary lifecycle module ran once; no historical Linux timeout diagnosis was repeated.

Compilation, actionlint and whitespace checks passed; [static record](static-checks.json). [Independent review](review.md) found no code/evidence blocker. An initial draft probe's boolean aggregation was corrected before its first execution, not hidden as a failed run. The first whole-staged-patch whitespace check exited 2 on six trailing spaces in the raw pure baseline log; exact bytes are retained as `regressions/baseline/tests.log.gz` (decompression matches the recorded raw hash). Final staged verification follows this packaging-only correction. No Nov29 executed test harness was retried or timed out. Expected baseline failures and prior failed executions remain retained rather than replaced by passing results.

## Provenance, publication and limits

| File | Tested SHA-256 |
|---|---|
| Repaired `app/shared_cache.py` | `550cf1022e2d298a6121d4e37568b00ba0aa87ffb00c2f770ad30ec661f74eb2` |
| Unchanged `app/qt_golfhub_app.py` | `bbf50a775cfbfbe8e126fac8b0fd958545d7455567fc76d72e9aac5ff0cc7403` |
| New `tests/test_cache_course_identity.py` | `e31dc62bda83a03b209574363b23e8e49b2fd3838533148896192ba72c2b60ce` |
| Final `tests/test_startup_cache.py` | `b509038bc5d39f518b053cd96a23dafe0dc61d233d9b5fd988f7e2b2f6897289` |
| Unchanged runtime ZIP | `63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30` |

The artifact manifest records retained evidence hashes; local logs recorded the dirty working-tree state honestly. Publication uses a new normal-push repair branch stacked on `fix/desktop-cache-age-metadata-20261121`, with no combined unrelated branch. Workflow source inspection confirms this change can run ordinary desktop push/PR and cache PR CI; production workflows require other branches/events. No workflow edit or manual dispatch is needed. Postpublication evidence stays outside the checkout to avoid changing the tested head; the PR records exact commit/run/attempt/checkout results, including any failed/cancelled runs.

**Still failed/unresolved:** the separately reproduced desktop subset overwrite and missing per-course stale warnings; desktop/mobile/runtime canonical integration; the historical Windows `cache_close` failure (code `9ed31ad463e00637732162e0592442ae3f66668a`, run `39524383636`, job `118975503438`, 76 pass/1 fail at the unchanged 30-second bound). Later green checks and 40 Linux non-reproductions do not resolve it. See the retained [historical follow-up](../2026-10-21-midnight/ci-followup/REPORT.md).

**Inspection only:** archive identity contract and differing row/DTO shapes, workflow triggers, branch/PR/release metadata, existing forecast request/absence wording. The weather horizon check found generic unavailable presentation, but no new reproduced defect was established; last-in-range/beyond-range/in-range-missing/Perth-rollover wording scenarios were deferred. Existing weather/provider/Wembley repairs are not duplicated.

**Not performed:** installed Windows or Android, actual release-candidate/source reconciliation, native screen-reader/focus/scaling/resume, real browser/clipboard, live cache/provider/weather/availability/booking/holds, notification delivery, alert-worker main, updater/signature/asset checks, performance benchmarking or competitor research. No new published-data freshness claim is made. No merge, deployment, release, production trigger, credential/security change, force push, spending or outreach occurs. Previously denied production-history/assets/restricted-path/docs-only actions were not retried. No new action was denied or left uncertain during local repair/testing.
