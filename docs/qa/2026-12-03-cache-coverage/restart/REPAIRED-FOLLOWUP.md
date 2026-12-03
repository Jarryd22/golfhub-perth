# Primary restart regression after cache-coverage patch

The exact frozen restart harness remains **130/130 passing across four cases and eight application processes** after the separate cache-coverage presentation repair. Baseline and repaired runs each have zero execution errors, zero callback errors, 12 intercepted offline cache reads and four synthetic provider-boundary calls. No harness bytes or assertions changed.

| Scenario | PR38 baseline | Cache-coverage patch |
| --- | --- | --- |
| Unknown B row survives restart, age unavailable | Pass | Pass |
| Fresh A persists when B has no usable time | No: known limitation | No: same known limitation |
| Known B permits A persistence | Pass | Pass |
| Truthy malformed B stays unknown and permits A persistence | Pass | Pass |
| Cancellation preserves prior cache bytes | Pass | Pass |
| Dated B URI, captured group/time/date/round and accessible context survive pending edits | Pass | Pass |

The first primary hypothesis remains unconfirmed. This rerun verifies that the root's separate no-card/partial-cache fix does not alter the already safe restart behavior or disguise the known durability limitation. It is not a new before-failure/after-pass claim for the primary hypothesis.

## Exact source and evidence

- Same harness SHA256: `19e3766fb6346327166c480a5b28a48f95b547738fd52ecbb117b2a4b4adbdff`.
- Base commit: PR38 `76fc9fa666e50c76e2f1c14b3318de6f896b2090`.
- Sole application file changed: `app/qt_golfhub_app.py`, baseline SHA256 `da766e05e7b636f8746efb50566a5f936b20bf9267df3ac8466aa11537c8312f`, patched SHA256 `01b6900169c12d2917664995eb85394d37d0d3b9c8a1dcf17944a064080da7ce`.
- All patched-run source hashes remain unchanged before/after every child and match the current patched app at audit. Every raw result equals its summary copy. Reader initial cache bytes equal writer pre-close bytes, each close is accepted normally, and the reader process follows the writer's successful exit. All cache key sets remain unchanged.
- The primary baseline artifacts and their 53-file byte-exact ZIP remain untouched. `repaired-artifacts.zip` separately packages all 53 repaired-run files, verified byte-for-byte by `repaired-compact-archive.json`.
- `repaired/summary.json`, `repaired-integrity.json` and individual process logs/results/screenshots retain the complete passing rerun. `independent-code-review.md` and `reviewed-app.diff` record the read-only source review.

The repaired unknown-B and known-B offline screenshots were visually inspected. They retain `Snapshot time unavailable` and `Last checked 2 hours ago`, respectively, with the saved 8am Maylands row. The same no-BOOK-execution, offscreen-only and synthetic-boundary limitations from the initial report apply. The harness guards browser/network/BOOK/assist/dialog paths, patches the booking date and driver hook, and shares test metadata for the expected old timestamp; real Qt main/event loop/workers/render/persistence/normal close and restart are retained.

No repaired-run assertion or process failed. A plain whitespace check reported preserved CRLF endings; the CRLF-aware repository check passed, as recorded in the independent review. Root-owned alternate-probe failures, focused-test development runs and aggregate results must be reported from their separate evidence. No historical Windows timeout or canonical-source issue is claimed fixed.

No blocker or uncertain operation remains for this delegated rerun/review. No app/test/workflow edits or external actions were performed by this agent.
