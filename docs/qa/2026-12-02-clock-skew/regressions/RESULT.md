The frozen targeted regression suites pass on the repair: **24/24 cache methods (65/65 subtests)** and **32/32 startup methods**, zero failures, errors, skips or timeouts. This is 56 tested methods, including the existing relevant coverage; nine methods were added today. No aggregate or CI claim is made here.

Identical test files were first run against clean PR37 source `/workspace/golfhub-20261201`, exact commit `b800958434d72f4c0107b4750fdda0eda5382ce8`. The cache baseline had **21 passing methods and three failing methods, with nine failed subtests**. The startup baseline had **30 passing methods and two failing methods**. There were no baseline execution errors, callback errors reported by startup assertions, skips or timeouts. Complete first baseline and first repaired executions are preserved; no test edits or reruns were needed after freezing.

| Suite | Baseline | Repaired |
|---|---|---|
| Cache subset/clock-skew | 24 methods: 21 pass, three fail; 56/65 subtests pass | 24 methods and 65 subtests pass |
| Startup/offline | 32 methods: 30 pass, two fail | 32 methods pass |

The startup failures independently reproduce the persistent behavior: current live empty results leave future-dated cached rows available for a later offline reload, and a current successful retry cannot replace the future-dated record kept after an earlier failed refresh. Both failures occur at the new saved-result assertions. The parent's separate actual-entrypoint harness owns its broader baseline evidence.

The repaired checkout `/workspace/golfhub-20261202` remained based on PR37 plus the parent's uncommitted source change during these runs. Tested source and test hashes:

| File | SHA256 |
|---|---|
| Baseline `app/shared_cache.py` | `ea75f88fb03832c891a54d93b083211a2fff7ddd8b6b3a0ba59fbdd9ab58b4b4` |
| Repaired `app/shared_cache.py` | `f06a0fcaec318dd223013de7bee6d9328d0df3131899a82f9b5b15bf707652ac` |
| Unchanged `app/qt_golfhub_app.py` | `da766e05e7b636f8746efb50566a5f936b20bf9267df3ac8466aa11537c8312f` |
| Unchanged `app/cache_observations.py` | `5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e` |
| Final `tests/test_cache_subset_merge.py` | `c361e8c00fa0fb363142a5e25ace139a9f8cb4b69179df6828aa7a39573765dc` |
| Final `tests/test_startup_cache.py` | `8fdaea5aa4ee0225a10f820af2bc75ae44aa4c9300240e4dab6e49daf5c408ad` |

Exact commands:

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-pure.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261202/tests/test_cache_subset_merge.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/pure-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-startup.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261202/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/startup-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-pure.py --root /workspace/golfhub-20261202 --test-file /workspace/golfhub-20261202/tests/test_cache_subset_merge.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/pure-repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261202-clock-skew/regressions/run-startup.py --root /workspace/golfhub-20261202 --test-file /workspace/golfhub-20261202/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261202-clock-skew/regressions/startup-repaired
```

Each run directory preserves its `summary.json` with exact subprocess argv, environment, source/test hashes, outcomes, exit code and source status. Pure stdout/stderr is `tests.log`; startup stdout/stderr is `test_startup_cache.log`. Baseline exits were 1 from the recorded test failures; repaired exits were 0. Source hashes remained unchanged during every execution. The final test files match [freeze-before-runs.json](freeze-before-runs.json), written before any tests ran.

New coverage is deliberately limited to the desktop save policy:

- A successful current exact observation, with either an empty or nonempty row list, replaces only its matching future-dated prior course. Prior time can originate from `checked_at`, `stale_since` or the envelope. An omitted second course retains all original data and its future timestamp. Building the merged result does not write the prior file or mutate incoming values.
- Omitted and failed queries retain original future-dated rows and observation time. Failed queries still receive the original stale/failure metadata, and their future warning remains visible.
- Invalid, naive or future incoming observations retain the existing global ordering behavior. A later future timestamp may still replace an earlier future timestamp through that unchanged global contract; it is not treated as proof of a current observation.
- With current time `12:00:00.900000`, prior observations at `.800000` and exactly `.900000` remain valid and win against an older rounded envelope timestamp. A prior observation at `.900001` is future-dated and can be replaced by a current exact result. These assertions prevent comparing against second-truncated `generated_at` instead of full-precision current UTC.
- Explicit prior and incoming course times take precedence over future envelope times. Null/missing row collections, stale results, direct-booking links, not-configured records, calendar metadata (including a present null key) and provider errors cannot qualify as exact successful observations.
- An omitted course with either extreme aware timestamp remains untouched without introducing a new UTC-conversion failure. Existing overlapping extreme-timestamp fail-closed tests still pass.
- Actual Linux offscreen `scan_finished` writes and simulated offline cache misses verify that checked-empty rows stay empty after reload, and that a failed refresh retains the warning until a successful current retry saves the replacement rows. Files are real isolated temporary files; providers and live workers are not invoked.

The prior future-ordering regression was preserved as a direct contract test of `cache.merge_snapshots`. Its two original assertion ASTs are identical, as recorded in [future-contract-assertions.json](future-contract-assertions.json); only fixture wiring changed from the desktop wrapper to the unchanged global merge function. New desktop tests cover the narrow policy exception separately. [existing-tests-before.json](existing-tests-before.json) and the two `.before` source copies preserve the original 40-module test state. [existing-tests-after.json](existing-tests-after.json) confirms no existing function was removed, every other existing function remains AST-identical, and seven cache plus two startup methods were added. No timeout or assertion was relaxed.

This child edited only the two authorized test files in the Dec2 repair checkout and this scratch evidence directory. It did not edit application code, the dirty original checkout or older worktrees. The runners set isolated LOCALAPPDATA/temp/cache paths before imports and blocked networking, DNS and browser access. Clock values were mocked locally; the host clock was not changed. No providers, live booking, notification delivery, native Windows/Android device, remote write, workflow dispatch or publication was exercised. All four runs used the existing supported `/workspace/golfhub-perth/.venv/bin/python`; there was no interpreter/setup failure or access denial today.

No blocker remains within this delegated scope. The parent owns final aggregate checks, independent review, publication and exact-head CI. Historical Windows cache-close diagnosis and canonical-source integration remain unresolved by this evidence.
