This initial baseline report is preserved below. See [REPAIRED-FOLLOWUP.md](REPAIRED-FOLLOWUP.md) for the identical-harness rerun after the separate cache-coverage patch and [independent-code-review.md](independent-code-review.md) for its source review.

# 3 December unknown-age cache restart probe

**Primary hypothesis not reproduced.** Unknown-age B remains available after a successful A-only live refresh, normal application close, and a new offline application process. B's age remains explicitly unavailable. The known conservative-save limitation is also confirmed: fresh A is usable in the writer's live screen but is not persisted when retained B has no usable observation time.

The single frozen execution passed **130/130 assertions across four cases and eight independent actual-main processes**, with **zero execution errors and zero Qt callback errors**. No product repair or unknown-age representation change is justified by this primary probe.

## Results by case

| Case | Writer | Reader | Cross-process checks | B after restart | Fresh A after restart |
| --- | --- | --- | --- | --- | --- |
| `unknown_b` | 13/13 | 15/15 | 3/3 | Saved 8am row; `Snapshot time unavailable` | No: prior 8am A retained; current 9am A was visible before close |
| `known_b` | 14/14 | 16/16 | 3/3 | Saved 8am row; `Last checked 2 hours ago` | Yes: current 9am A |
| `malformed_b` | 14/14 | 16/16 | 3/3 | Saved 8am row; `Check time unavailable` | Yes: current 9am A |
| `cancel_unknown_b` | 14/14 | 16/16 | 3/3 | Saved 8am row; `Snapshot time unavailable` | No: cancellation preserves prior bytes |

`unknown_b` specifically seeds missing B `checked_at` and `stale_since`, with a null snapshot `generated_at`; it does not enumerate every falsy timestamp combination. A has a valid older per-course timestamp. The malformed control uses the truthy string `truthy-but-not-a-timestamp`, preserves it exactly and confirms the UI does not label it fresh.

All four cases retain B's dated row URI rather than its deliberately different generic course URL. Nonexecuting widget inspection verifies the actual TeeTimeCard URL, accessible name (`Book: Maylands, 8:00 am, 18 holes, 4 December 2026`) and captured date/round/four-player/morning handler context. These remain intact after changing pending controls to a different date, nine holes, Any players and Afternoon. No BOOK click or booking handoff was executed.

## Real restart and isolation

The orchestrator owns one temporary runtime/cache directory per case. The writer process alone seeds it, calls actual `app.qt_golfhub_app.main()`, performs a real live worker/callback/save path with a synthetic provider response, and closes the idle visible window normally. The window close is accepted, the Qt event loop exits normally, and the process exits with code zero. There is no forced QApplication.quit call. Only after that subprocess completes does a different reader process call actual main against the same runtime directory. The reader never seeds or rewrites the cache. Both child stages also read harness metadata containing the expected old timestamp and case name; application-state continuity comes from the isolated cache, while this metadata supports the test assertions.

Each writer's final cache hash sample is taken immediately before close. It matches the new reader's initial cache hash sample exactly, proving the intervening close/restart preserved those bytes; no separate after-close hash sample is claimed. All pair process IDs differ. The reader performs actual offline startup and Find Tee Times through the cache worker. All reader cache bytes remain unchanged, all case key sets remain unchanged, and unrelated date/round files remain byte-identical.

The run recorded **12 intercepted shared-cache reads**, each forced offline, and **four synthetic provider-boundary calls**, all in writer processes. No guarded socket, browser, BOOK, assist or unexpected modal path was invoked. Every worker owner was released before window close.

## Source and harness integrity

- Source: `/workspace/golfhub-20261203`, exact clean PR38 `76fc9fa666e50c76e2f1c14b3318de6f896b2090`.
- Frozen harness: `run-restart.py`, SHA256 `19e3766fb6346327166c480a5b28a48f95b547738fd52ecbb117b2a4b4adbdff`.
- Command: `/workspace/golfhub-perth/.venv/bin/python run-restart.py --root /workspace/golfhub-20261203 --output <fresh-directory>`.
- Every stage's application Python and alerts archive hashes equal PR38 before/after and match the current checkout at audit. Every raw result equals its summary copy and uses the same frozen harness. Git status remained clean. See `integrity.json`.
- This agent wrote only scratch harness/evidence; previous worktrees and all prior evidence remain untouched.

## Visual review and exact fixture scope

Visually inspected `unknown_b/reader/offline-b.png`, `unknown_b/reader/pending-controls.png`, `known_b/reader/offline-b.png` and `malformed_b/reader/offline-b.png`. The visible Maylands row and unknown/known age wording match the assertions. The pending-controls image still shows the saved 18-hole result after controls change to nine holes; the captured row context/accessibility checks confirm its original date and round. This is focused offscreen inspection, not comprehensive device or UI QA.

Fixture hooks replace external provider and shared-cache boundaries, set the Perth booking date, wrap GolfHub.show to attach the driver/set initial controls, intercept unexpected dialogs, guard sockets/DNS/browser/BOOK/assist entry points, and record callback errors through sys.excepthook. The application main function, Qt event loop, widgets, worker threads, callbacks, rendering, cache writes/reads and normal close remain real. Observation time uses the actual clock. Every stage has a 20-second driver deadline and a 30-second subprocess timeout. The archived runtime bundle is hashed but never executed. Existing Qt style warnings remain in stderr.

No native Windows/Android, real providers/network/browser, live booking or holds, notification delivery, production workflows or deployment were tested. The historical Windows `cache_close` timeout and canonical-source reconciliation remain unresolved. Aggregate tests and any fallback candidate investigation are root-owned work outside this report.

## Historical executions and artifact packaging

This primary harness had one frozen execution, no failed assertion, no failed process, no oracle correction and no rerun. The fresh-A durability limitation is deliberately recorded separately rather than mislabeled as a newly reproduced primary defect. Earlier daily failures and limitations remain in their original reports and are not cleared by this result.

- `baseline/summary.json` and per-case writer/reader directories retain original result JSON, stdout/stderr, before-files JSON and screenshots.
- `baseline-artifacts.zip` packages every file beneath `baseline/` without changing its bytes. `compact-archive.json` records member SHA256s and verifies decompressed bytes against the original files. The original directory remains intact.
- `frozen-harness.json`, `integrity.json` and `evidence-manifest.json` retain harness/source/artifact provenance.

No delegated blocker remains. No rerun is planned unless a later source change makes it relevant.
