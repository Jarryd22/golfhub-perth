The final new cache suite passes **10/10 methods and 25/25 subtests** on the repair, with zero failures, errors, skips or timeouts. Fresh Araluen results survive real save/load and repeated merges while retained Maylands rows keep an unknown observation age. No Qt, provider or device behavior is claimed by these synchronous file-boundary tests.

The identical final test file reproduces unchanged PR39's guard failure: **four methods pass; six methods are affected by 14 production `ValueError` entries**. Ten are subtest errors and four are whole-method errors; all have `Cannot preserve an unknown course observation time` as the cause. There are no assertion failures or skips. The baseline executes 23 subtests (13 pass, ten error); the repair executes all 25. Two later failure-provenance subtests are not reached on the baseline because the initial fresh save in that method raises. They are not reported as unittest skips.

| Retained stage | Methods passed / run | Assertion failures | Errors | Subtests passed / executed | Exit |
|---|---:|---:|---:|---:|---:|
| `baseline` (v1) | 4 / 10 | 0 | 14 | 13 / 23 | 1 |
| `repaired` (v1) | 10 / 10 | 0 | 0 | 25 / 25 | 0 |
| `baseline-final` | 4 / 10 | 0 | 14 | 13 / 23 | 1 |
| `repaired-final` | 10 / 10 | 0 | 0 | 25 / 25 | 0 |

Baseline source is the clean Dec3 checkout at PR39 commit `ee36f4413338b01c43fc357c00f77c37422c027d`. Candidate source is the isolated Dec4 checkout based on that commit with the parent's uncommitted repair. Exact hashes:

| Artifact | SHA256 |
|---|---|
| Final `test_cache_unknown_age_persistence.py` | `f45e72870cdb5eb1fa749f31619ea180de56458681c28edf676183812934ea66` |
| Preserved v1 test | `e69da23f1fc643539979861a5347d191c90851822fa278b980a7fcd5782fb7da` |
| Runner | `50ef63da3c495a20c714e469765d3779c12380bd9a1968ec0e0b0dddc5d316ba` |
| Baseline `app/shared_cache.py` | `f06a0fcaec318dd223013de7bee6d9328d0df3131899a82f9b5b15bf707652ac` |
| Repaired `app/shared_cache.py` | `def5f584ac488c9bfac06509502692d301ee36d91b21db59307e1e3cc71eb483` |

Final exact commands:

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261204-regressions/run-regressions.py --root /workspace/golfhub-20261203 --test-file /workspace/scratch/golfhub-20261204-regressions/test_cache_unknown_age_persistence.py --output /workspace/scratch/golfhub-20261204-regressions/baseline-final
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261204-regressions/run-regressions.py --root /workspace/golfhub-20261204 --test-file /workspace/scratch/golfhub-20261204-regressions/test_cache_unknown_age_persistence.py --output /workspace/scratch/golfhub-20261204-regressions/repaired-final
```

Each run's `summary.json` preserves exact subprocess commands, isolated environment, Python version, source/test hashes, method/subtest outcomes and exit status; `tests.log` preserves complete stdout/stderr and baseline tracebacks. `evidence-index.json` collects stage counts/hashes and confirms the installed workspace test is byte-identical to the final scratch test. Every run found unchanged source and test bytes during execution.

Coverage:

- Seven missing/falsy prior-envelope variants allow a fresh course to persist alongside unknown-age rows, preserving complete rows, dates/round URLs, weather and custom metadata. Building the snapshot neither mutates incoming data nor writes the previous file; explicit save/load is exercised afterward.
- Mixed explicit known Araluen time and unknown Maylands time retain their meanings. Three repeated fresh-save/reload cycles advance Araluen's actual observation time without making Maylands appear fresh.
- A successful checked-empty Araluen response remains durable and empty while Maylands' old rows remain unknown-age. Omitted Maylands receives no false failed-attempt metadata; subsequent repeated provider failures preserve its old rows, unknown age, stale reason and real attempt time.
- Refreshing the last unknown course, with either positive or checked-empty success, restores a fully known snapshot envelope. Known and truthy malformed per-course timestamps retain their existing meanings.
- Other dates and 9/18-hole cache keys retain exact saved bytes; fixture URLs agree with their own date/round, and fresh target URLs remain unchanged.
- Invalid incoming identity or nested rows still reject without replacing prior bytes. Generic save and shared-download paths continue complete-snapshot replacement rather than inheriting the desktop merge policy.

The first version already passed the repaired source. Independent review then requested an explicit null-envelope assertion after the parent selected that policy, and internally consistent URLs for untouched date/round fixtures. The parent approved these two test-only refinements after its in-progress aggregate finished. The v1 test and both first runs remain intact; the final stronger file was frozen and run unchanged against both baseline and repair. No original assertion was weakened, and no application code changed in this child's work. Existing refusal-oracle updates and full aggregate runs are owned by the parent and are separate from these counts.

Only `tests/test_cache_unknown_age_persistence.py` was added to the authorized Dec4 checkout; other writes are inside this scratch directory. The test is named for existing `test_cache_*.py` discovery. Each run isolates LOCALAPPDATA, TMP, TEMP, TMPDIR and XDG_CACHE_HOME before imports, blocks socket/DNS/browser/urllib access outside mocked in-memory download fixtures, and uses temporary files. Loaded app modules were `app`, `app.cache_observations`, `app.golfhub_core` and `app.shared_cache`; there was no Qt/provider/alert-worker execution.

Cancellation cannot be exercised through this pure snapshot API and belongs to the parent's actual-main harness. Native Windows/Android UI, live provider availability, booking, notification delivery, production workflows, remote publication and historical Windows cache-close diagnosis were not tested here. The original dirty checkout and prior worktrees were not modified. There were no setup failures or denied actions; no blocker remains within the delegated scope.
