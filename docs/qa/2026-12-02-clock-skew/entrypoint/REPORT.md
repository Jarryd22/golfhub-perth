# 2 December real-main clock-skew QA evidence

Publication packaging: complete raw case directories described below are in the per-run ZIPs, with summary JSON and selected images directly browsable. See [packaging](PACKAGING.md); no raw output was edited.

The same frozen ten-case harness reproduces a saved future observation overriding a later successful live result on exact PR37, then passes with the focused desktop live-save adapter repair. **Definitive baseline: 152/186 passed, 34 failed. Repaired: 186/186 passed, zero failed.** Both completed all ten cases with **zero execution errors and zero Qt callback errors**.

## Source and harness integrity

- Baseline: clean `/workspace/golfhub-20261201`, PR37 `b800958434d72f4c0107b4750fdda0eda5382ce8`.
- Repair: `/workspace/golfhub-20261202`, local app patch on that commit. These are local exact-source results, not remote exact-head CI evidence.
- Frozen definitive harness: `run-entrypoint.py`, SHA256 `b8dc26e46954d07843c81221beebd4dc4231721df3b0a7b022390b77f29f0717`.
- Run command: `/workspace/golfhub-perth/.venv/bin/python run-entrypoint.py --root <source> --output <fresh-directory>`.
- All per-case app Python and runtime archive hashes match before/after; baseline hashes equal PR37 and repaired hashes equal the current repaired app at the audit. Every individual result equals the summary copy. Cache key sets are identical before/after in all cases, with no extra files. See `baseline-final-integrity.json` and `repaired-integrity.json`.
- Only `app/shared_cache.py` differs between baseline and repaired app sources. This agent changed only scratch QA files.

## Results

| Case | Baseline pass/total | Repaired pass/total |
| --- | --- | --- |
| `two_live_empty_b` | 15/20 | 20/20 |
| `empty_b` | 14/19 | 19/19 |
| `positive_b` | 14/18 | 18/18 |
| `provider_error_b` | 19/19 | 19/19 |
| `omitted_b` | 17/17 | 17/17 |
| `cancel_b` | 17/17 | 17/17 |
| `other_date` | 14/19 | 19/19 |
| `other_holes` | 14/19 | 19/19 |
| `envelope_empty_b` | 14/19 | 19/19 |
| `pending_empty_b` | 14/19 | 19/19 |

Each run recorded **20 intercepted shared-cache reads** forced offline and **11 synthetic provider-boundary calls**. No guarded socket, browser, BOOK handoff, booking-assist or unexpected modal path was invoked. This pass performs no BOOK clicks.

## Confirmed behavior

- `two_live_empty_b` demonstrates reachability through app writes: the actual main window runs a first successful B live query while only `shared_cache.datetime` is two hours ahead. The real save callback writes B's future timestamp. The clock returns to actual current time; a second real live query returns checked-empty B with no fabricated timestamp metadata. Baseline live UI correctly shows no times, but persistence retains the earlier 9am row and offline Find restores it with a future-time warning. The repair persists the current empty result and the later offline screen remains empty.
- `empty_b`, `envelope_empty_b` cover prior time explicitly on B and inherited only from the snapshot. `positive_b` verifies that the new 9am row and dated source URL replace the prior 8am row. Current successful observations have current timestamps, not the prior future timestamp.
- Failed B keeps its original future time and good saved row, marked stale; its live UI still explicitly reports the failure. The later offline card reads `Saved result - Check time is in the future`.
- A-only refresh preserves omitted B's exact future timestamp and row without inventing failed-attempt metadata. Its future-time warning remains.
- Cancellation leaves every original cache byte unchanged. Separate date and round updates affect only the submitted key. Pending controls change while the synthetic provider is gated; actual worker inputs, submitted context, saved key and subsequent offline lookup retain the submitted course/date/round/four players/morning bounds.

The baseline's 34 failed assertions are six empty-result cases with five failures each and one positive-result case with four failures. Failure, omission and cancellation cases already passed. Failed assertion names and actual values are retained per case; no failure is hidden by the process exit status.

## Harness correction and preserved historical run

The initial frozen v1 harness and first baseline are retained as `run-entrypoint.v1.py`, `frozen-harness.v1.json`, `baseline/` and `baseline-integrity.json`. V1 SHA256 is `82fd93fb74a7edd158510c47e42eb4f3d4da2c9ed71ecab34dd02826c215f565`; that run also completed **152/186 passed, 34 failed, zero execution/callback errors**.

Before any repaired execution, source inspection found that ordinary checked-empty Maylands intentionally renders the existing generic empty panel, not a course card. Therefore the empty-only offline observation oracle was corrected from demanding a visible current-age card to checking the offline result's current timestamp and absence of a visible future warning. Positive-result age-label assertions are unchanged. All persistence, row, timestamp, isolation and live-result checks remain. The definitive harness was frozen again, then rerun on clean PR37 and on the repair with identical bytes. The failure counts did not change.

An independent read-only harness review found no material safety or reachability blocker. It noted that existing-file assertions alone do not reject additional files; the recorded complete before/after key sets were separately audited and match for every baseline and repaired case without changing the harness.

## Visual review and boundaries

Reviewed the definitive before/after `two_live_empty_b/offline-find.png` screenshots, plus repaired `positive_b/offline-find.png` and `provider_error_b/offline-find.png`. They show the resurrected future 9am row disappearing after repair, a legitimate current 9am row displaying the current check label, and failed fallback retaining the explicit future/stale warning. The initial baseline's live-empty screenshot was also inspected. This is focused offscreen desktop inspection, not comprehensive UI or native-device testing.

The harness calls actual `app.qt_golfhub_app.main()` with real Qt widgets, worker threads, callbacks, refresh/search/stop controls and isolated disk. Fixture hooks replace the external cache/provider boundaries, control the shared-cache clock and Perth booking date, wrap GolfHub.show to attach the driver and set initial controls, and guard or intercept browser, booking-assist and modal-dialog entry points; sys.excepthook records callback errors. The application main function, Qt event loop and worker threads, signal/callback processing, rendering and cache persistence remain real. Each child has a fresh temporary runtime, a 20-second driver deadline and 30-second subprocess timeout. Sockets/DNS, browser, `open_tee_time`, booking-assist creation, and unexpected modal messages are guarded. The runtime archive is hashed but not executed. Raw stderr retains existing Qt style warnings.

No native Windows/Android, live provider, browser, booking/holds, notification delivery, production workflow or deployment was exercised. The historical Windows `cache_close` timeout and canonical-source gap remain unresolved. Root owns aggregate tests, remote verification and publication; this report makes no claim about them.

## Evidence paths

- `baseline-final/summary.json` and each case directory: definitive failing baseline, raw results, stdout/stderr, before-files JSON and screenshots.
- `repaired/summary.json` and each case directory: same definitive harness on repaired source and matching artifacts.
- `frozen-harness.json`: definitive freeze and v1 correction provenance.
- `baseline-final-integrity.json`, `repaired-integrity.json`: source/script/result/key-set audits and boundary counts.
- `baseline/`, `run-entrypoint.v1.py`, `frozen-harness.v1.json`, `baseline-integrity.json`: untouched first attempt.

No delegated blocker or uncertain action remains. No app, test module, workflow, remote branch or previous evidence was changed by this agent.
