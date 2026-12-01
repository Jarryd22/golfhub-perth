The final targeted repair checks passed: **30/30 startup methods** and **17/17 pure cache methods (33/33 subtests)**. Neither repaired suite had failures, errors, skips or timeouts. These are targeted checks, not the parent's aggregate or CI results.

The identical final startup test file was run first against unchanged PR36 source at `/workspace/golfhub-20261130`, commit `305523bffe8d92cb74258269757b8c59e48fc091`. Baseline results were **26 passed, 3 failed, 1 errored**, zero skips. The two newly added methods expose actual behavior: the unqueried Maylands record disappears (`StopIteration` when inspecting the saved result), and an unknown-age prior record is overwritten rather than left intact. Two other failures are the intentionally updated existing save assertion, used by the before/after-startup live-search methods; the old code does not persist the newly required course `checked_at` field. They are an additive saved-metadata contract change, not two additional UI defects. Complete results are retained in [startup-baseline-final/](startup-baseline-final/).

The parent implemented the app repair. This child edited only `tests/test_cache_subset_merge.py` and `tests/test_startup_cache.py` in the Dec1 repair checkout, plus scratch evidence. The repaired checks used the same base commit with uncommitted changes, identified by source hashes:

| File | Tested repaired SHA256 |
|---|---|
| `app/shared_cache.py` | `ea75f88fb03832c891a54d93b083211a2fff7ddd8b6b3a0ba59fbdd9ab58b4b4` |
| `app/qt_golfhub_app.py` | `da766e05e7b636f8746efb50566a5f936b20bf9267df3ac8466aa11537c8312f` |
| `app/cache_observations.py` | `5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e` |
| `tests/test_startup_cache.py` | `f46da3374f25f8605267cfe67f61efb5f92262db295fc5ab138abf6537f2f82a` |
| `tests/test_cache_subset_merge.py` | `98c4f8386681dbab646ed7fd5c73a2f16612183fdc112c345fa077f76c14eed5` |

Exact successful and baseline test commands:

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261201-subset-merge/regressions/run-startup.py --root /workspace/golfhub-20261130 --test-file /workspace/golfhub-20261201/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261201-subset-merge/regressions/startup-baseline-final
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261201-subset-merge/regressions/run-startup.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261201/tests/test_startup_cache.py --output /workspace/scratch/golfhub-20261201-subset-merge/regressions/startup-repaired
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261201-subset-merge/regressions/run-pure.py --root /workspace/golfhub-20261201 --test-file /workspace/golfhub-20261201/tests/test_cache_subset_merge.py --output /workspace/scratch/golfhub-20261201-subset-merge/regressions/pure-final
```

Logs, exact subprocess commands/environment, source/test hashes and outcomes are in each run's `summary.json`; startup output is `test_startup_cache.log`, pure output is `tests.log`. Startup baseline and repair used identical final test bytes. Each execution found no source mutation during the run. Pure tests were not run against the old app because the new API was absent; an import or missing-attribute error would not independently reproduce the product defect.

Coverage includes:

- Partial live results preserve unqueried full course records, old per-course time, multiple rows including group/time-excluded candidates, dated `source_url`/booking URIs, weather, status and arbitrary metadata. Building a merged snapshot does not write the file or mutate incoming results.
- Failed and repeated queries retain previous good rows with stale/failure metadata and the original observation time. Genuine empty success replaces rows for the queried course; successful recovery clears prior stale/error metadata. A failure without a prior good record remains an explicit error.
- Known newer observations resist older or unknown incoming observations; equal/newer aware timestamps replace them. A future-dated prior record is intentionally retained even when a current query reports an empty row list, and retains a future-time warning. That is an inherited ordering limitation, not proof of current bookability.
- Cold saves and other date/hole keys preserve the existing exact snapshot shape. Invalid incoming course identity/rows cannot replace valid saved bytes; invalid previous snapshots are not carried forward.
- Falsy carried observation times fail closed, preserving the existing file; truthy malformed/naive carried timestamps remain unavailable rather than receiving the new envelope's age. Extreme aware UTC conversion overflows preserve existing bytes through the same fail-closed save path.
- An empty incoming subset preserves all previous records and observation times. Generic saves and shared-download saves continue to replace complete snapshots; they do not silently merge.
- Real offscreen `scan_finished` saving retains an unqueried course for a later simulated shared-cache miss and offline course/group filter. Two raw rows remain saved while the selected group sees one matching row and its old age label. A failed merge leaves prior bytes intact while fresh live results remain visible.

Existing-test preservation is recorded by [existing-tests-before.json](existing-tests-before.json), the original [test_startup_cache.before.py](test_startup_cache.before.py), and [existing-tests-after.json](existing-tests-after.json). Across all 39 original test modules, no existing function was removed. The only changed existing function is `StartupSearchSchedulingTests.assert_live_context_survives_startup`: its exact expected persisted record changed from `self.result()` to `dict(self.result(), checked_at=payload['generated_at'])` because its fixture already has a valid same-key saved snapshot. It still compares the entire saved record and verifies submitted context/BOOK behavior. No generic field stripping, timeout increase or weaker assertion was introduced. Other existing functions remain AST-identical. Two new startup methods and the separate 17-method pure module were added.

Earlier attempts are preserved honestly:

- The initial default-`python` runner setup failed before any test process because PySide6 metadata was unavailable. [startup-baseline/SETUP_FAILURE.md](startup-baseline/SETUP_FAILURE.md) records its exact command and traceback. The parent supplied the already-installed supported venv; no install or denied route was used.
- [pure-repaired/](pure-repaired/) retains the first successful pure execution (17 methods, 33 subtests) with test hash `5f0812afcb9673c97bf07827b9875275e1c799aff7ef675a541c6e3892f21983`. Review then required a genuine empty row list in the future-prior case; [test_cache_subset_merge.before-future-empty-row-review.py](test_cache_subset_merge.before-future-empty-row-review.py) preserves the original test. The final changed fixture reran successfully in [pure-final/](pure-final/). No production behavior, assertion or timeout was loosened to obtain that result.

All runs isolated LOCALAPPDATA/temp/cache paths before app imports and blocked network/DNS/browser calls outside explicit in-memory download fixtures. The startup suite uses actual Linux offscreen widgets and synthetic completion/cache-fallback calls; no provider or native worker execution, actual Windows/Android device, live booking, notification delivery, remote action or publication occurred. Historical Windows cache-close diagnosis and canonical integration remain outside this evidence. No blocker remains within this delegated scope; the parent owns aggregate checks, final publication and exact-head CI.
