# 1 December real-main subset-cache evidence

The same frozen 11-case harness reproduced loss of unqueried saved courses on exact PR36 and passes after the focused save adapter change. Definitive baseline: **139/174 assertions passed, 35 failed**. Repaired: **174/174 passed, 0 failed**. Both runs completed all cases with **0 execution errors and 0 Qt callback errors**.

## Reproducibility

- Baseline source: `/workspace/golfhub-20261130`, exact PR36 `305523bffe8d92cb74258269757b8c59e48fc091`.
- Repaired source: `/workspace/golfhub-20261201`, working app patch on that same commit. This is local repaired source evidence, not an exact-head remote CI claim.
- Frozen harness: `run-entrypoint.py`, SHA256 `fd621a01d59aba8307c081cc738172fddbe411474a12a85c2a06edb13b023f70`.
- Commands: `/workspace/golfhub-perth/.venv/bin/python run-entrypoint.py --root <source> --output <new-evidence-directory>`.
- Sources were hashed before and after each case; each run's app Python and alerts archive bytes stayed unchanged. Baseline hashes match clean PR36; repaired hashes match current repaired source at integrity check. Every individual result matches its summary copy. See `baseline-integrity.json` and `repaired-integrity.json`.

## Counts

| Case | Baseline pass/total | Repaired pass/total |
| --- | --- | --- |
| `subset_fresh_a` | 11/16 | 16/16 |
| `subset_empty_a` | 11/16 | 16/16 |
| `refresh_b` | 14/15 | 15/15 |
| `empty_b` | 13/14 | 14/14 |
| `provider_error_b` | 11/18 | 18/18 |
| `cancel_a` | 16/16 | 16/16 |
| `scan_failure_a` | 15/15 | 15/15 |
| `other_date` | 11/16 | 16/16 |
| `other_holes` | 11/16 | 16/16 |
| `cold_a` | 15/15 | 15/15 |
| `unknown_carried_b` | 11/17 | 17/17 |

The repaired cases produced **10 actual BOOK-button clicks reaching an intercepted application handoff**, and **22 intercepted shared-cache reads**, each forced offline. Empty B correctly offered no BOOK row. No socket, browser, assist plan, or assist dialog was invoked. One intended whole-scan failure produced the expected intercepted error message; it was not an execution error.

## Before and after

- Refreshing A alone (including checked-empty A) previously replaced the full date/round snapshot and removed B. Offline Find B then had no row or BOOK action. Repaired disk retains B's dated row and original observation timestamp. Its visible card says `Last checked 2 hours ago`, although the combined snapshot envelope was just updated.
- Refreshing B with a valid result replaces B; checked-empty B removes its obsolete row. Both now retain unqueried A and its original timestamp.
- A failed B provider previously overwrote the saved good B row with an error. Repaired persistence retains the old good row, marked stale with its old check time. The current live screen still explicitly reports B could not be checked and shows no live row. A later offline lookup displays `Saved result - Last checked 2 hours ago` with the saved row.
- Cancellation and whole-scan setup failure leave prior cache bytes unchanged. Those checks passed before and after.
- Separate date and hole-count snapshots stay isolated. A subset update retains other courses only within the requested snapshot; unrelated files stay byte-identical.
- Cold cache without a prior valid snapshot retains the existing raw snapshot contract; it gains no invented per-course metadata.
- A carried B row with no usable observation time leaves original disk bytes untouched, while the current successful A live result remains visible. Offline B still says its check time is unavailable.
- Offline BOOK handoffs retain the dated row's `source_url` over the deliberately different generic result URL, plus the submitted date, round, four players and morning time bounds even after pending controls change.

## Real boundaries and limits

The harness calls actual `app.qt_golfhub_app.main()` and uses real offscreen Qt widgets, startup/cache/live worker lifecycles, signals, callbacks, buttons and isolated disk persistence. Synthetic fixtures replace provider and shared-cache network boundaries. Each fresh subprocess has an isolated temporary runtime, a 20-second driver deadline and a 30-second outer timeout. Socket/DNS, browser and booking-assist boundaries are guarded. The archived helper bundle is hashed but never executed.

BOOK coverage ends at the intercepted `open_tee_time` handoff; it does not execute a browser, booking-assist plan, hold, transaction or real provider. No native Windows/Android, live booking, notification delivery or production behavior was tested. The historical Windows `cache_close` timeout and canonical-source reconciliation remain unresolved. Aggregate regression suites and remote exact-head CI are root-owned checks, outside this harness.

Visual inspection covered the before/after `subset_fresh_a/offline-find.png` screenshots and repaired `provider_error_b/after-live.png` and `provider_error_b/offline-find.png`. They confirm the missing versus retained row and live-error versus saved-stale distinction. This does not constitute comprehensive device or UI QA. Existing Qt `Unknown property cursor` warnings remain in raw stderr logs.

## Retained historical execution

The first harness version is preserved as `run-entrypoint.v1.py` (SHA256 `cafbfde9ccd52328640f0d68a32c0c8823b79c8ae279300438d406a20e0ba648`) and its complete `baseline/` run remains intact: **138/174 passed, 36 failed, 0 execution/callback errors**. One extra failure was an incorrect harness wording oracle: it expected `Availability incomplete` in the short status, while the existing status correctly said `Availability could not be checked`. Only that predicate was corrected before freezing and rerunning the definitive baseline on clean PR36. The current error card was already correct; no application assertion was weakened. All other predicates were unchanged.

The older November 27 harness and evidence remain untouched. Earlier daily-pass failures and limitations should continue to be reported from their original reports; this run does not retrospectively clear them.

## Raw artifacts

- `baseline/summary.json`: retained first attempt.
- `baseline-final/summary.json`: definitive baseline, with each case's `result.json`, stdout/stderr, before-files snapshot and screenshots.
- `repaired/summary.json`: same definitive harness on repaired app, with matching per-case artifacts.
- `frozen-harness.json`: harness freeze and oracle-correction provenance.
- `baseline-integrity.json`, `repaired-integrity.json`: counts, source integrity, individual/summary equality and handoff totals.

No blocker or uncertain operation remains for this delegated probe. No app, test, workflow or remote repository changes were made by this agent.
