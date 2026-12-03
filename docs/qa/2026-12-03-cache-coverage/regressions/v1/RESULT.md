# December 3 selected-course cache coverage regressions

Thirteen new purpose-specific methods were frozen as a standalone class, run against clean PR38, then appended unchanged to the repair's existing `tests/test_multiday_cache_states.py`. The repaired run loads only that appended class; the parent performs the full module/aggregate checks. No application source was changed by this test task.

| Source | Methods | Successful methods | Failed methods/records | Errors / skips |
|---|---:|---:|---:|---:|
| Clean PR38 `76fc9fa666e50c76e2f1c14b3318de6f896b2090` | 13 | 3 | 10 / 10 | 0 / 0 |
| Repair worktree, same class AST | 13 | 13 | 0 / 0 | 0 / 0 |

Both executions are first runs of the frozen class, with no setup error, timeout or hidden retry. Baseline exits 1 for the ten expected coverage failures; repair exits 0. Source and test hashes remain unchanged during both executions. Four subtest records are controls within methods, not extra tests. The baseline uses the standalone file's module wrapper; the repair uses the appended existing module's wrapper. The class itself is AST-identical, and the append preserves every prior module-level AST statement, including original classes, fixtures, imports and cleanup.

The tests cover selected B absent from a loaded A-only snapshot; explicit checked-empty and filter-excluded B; positive A with missing B and unchanged age/raw row/dated BOOK context; calendar availability; provider-error coexistence with strict original Warning text; direct-only and complete mixed selections; multi-day course absence versus missing whole date versus checked-empty; positive/error day details; captured lazy context; submitted versus pending course controls; legacy direct render defaults; and compact wrapped notes alongside provider warnings. Every single/batch helper stores an isolated fixture snapshot and verifies its bytes and original payload remain unchanged by rendering.

Two repaired tests click real BOOK buttons but intercept the application's handoff method, preserving original result/row/submitted context and the specific dated URL. Browser, provider/network/DNS, workers, booking-assist construction/planning and modal entry points are guarded. No provider, browser, assist/hold, real booking or delivery call occurs. Tests use the Linux offscreen Qt widgets; they do not establish native Windows/Android behavior.

The parent separately aligns two existing provider-state fixture selections while retaining their assertions, and records the intended loaded-empty-payload coverage-oracle change elsewhere. This class does not alter those files or weaken those contracts. The existing 10-method multi-day class remains untouched.

Files:
- `baseline/summary.json`, `baseline/result.json`, `baseline/tests.log`
- `repaired/summary.json`, `repaired/result.json`, `repaired/tests.log`
- `frozen-class.json` records exact class and file hashes and original-node preservation.

Commands (existing authorized venv; each child bounded to 60 seconds):

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261203-reconciliation/run-coverage.py --root /workspace/golfhub-20261202 --test-file /workspace/scratch/golfhub-20261203-reconciliation/cache_coverage_regressions.py --output /workspace/scratch/golfhub-20261203-reconciliation/regressions/baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261203-reconciliation/run-coverage.py --root /workspace/golfhub-20261203 --test-file /workspace/golfhub-20261203/tests/test_multiday_cache_states.py --output /workspace/scratch/golfhub-20261203-reconciliation/regressions/repaired
```
