The frozen pure observation-age suite passed on its first execution: **13 unittest methods and 84 subtests**, with zero failures, errors, skips or timeouts (exit 0). No test was rerun or weakened. The adapter did not exist on the unchanged baseline, so this child deliberately did not generate an import failure and present it as a reproduced defect. The parent owns the separate baseline and repaired UI evidence.

The source checkout was `/workspace/golfhub-20261130`, base commit `8198afad08f4cf6297c2a143d37484d44387d09f` plus the parent's uncommitted changes. The new adapter's tested SHA256 is `5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e`. This identifies tested bytes, not a new committed head. The new test file was frozen before the module-ready notice and remained unchanged: SHA256 `58a1055f736af1622ddf49eb822d4c7a0006f6504e50d6d3b9869acd19506cbf`.

Exact executed command:

```sh
python -B /workspace/scratch/golfhub-20261130-observation-age/regressions/run-regressions.py --root /workspace/golfhub-20261130 --test-file /workspace/scratch/golfhub-20261130-observation-age/regressions/test_cache_observation_age.py --output /workspace/scratch/golfhub-20261130-observation-age/regressions/repaired-attempt1
```

[repaired-attempt1/summary.json](repaired-attempt1/summary.json) records the exact subprocess argv/environment, source hashes, Python version, all method/subtest outcomes, exit status, module imports and before/after git status. [repaired-attempt1/tests.log](repaired-attempt1/tests.log) preserves complete stdout/stderr. The test runner SHA256 is `e2c55a8f60980d39dbe13ce05848031896c68f55392845c97f1947c0f3b659e5`; log SHA256 `8229cf303fcfc36a78bd3724d23ea34ccba73ece5fed9c730b1a0adf532a899b`; summary SHA256 `0e28734b0389fb77430ed0c843b134d76c3cff8f64ca2e7f814228e02696b341`.

| Contract checked | Subtests |
|---|---:|
| Explicit checked time, stale observation time, then snapshot time precedence | 3 |
| Seven falsy course timestamp forms falling back to stale or snapshot time | 14 |
| Eight truthy malformed/naive course timestamp forms, each at either priority field | 16 |
| Missing, malformed, naive or non-string snapshot timestamps | 13 |
| Exact minute/hour grammar boundaries and old ages without a new expiry threshold | 10 |
| Equivalent Z, UTC, Perth and negative offsets across Perth midnight | 4 |
| Future timestamps by one microsecond or one minute, for both sources | 4 |
| Saved-result prefix across valid, unknown and future timestamps | 6 |
| Suppression for unannotated live, unknown-kind and direct-booking records | 6 |
| Provider-error records retain factual check-time wording | 2 |
| Both extreme year/offset UTC-conversion overflows, for both sources | 4 |
| Absent or empty result lists | 2 |
| Copied annotations overwrite spoofed kind and preserve rows/metadata | One method without subtests |

The priority tests verify that a truthy invalid explicit observation is reported as unavailable rather than replaced by a recent snapshot timestamp. Unknown/naive values and future values remain distinct. Stale markers add `Saved result - ` without turning errors or age labels into a claim of successful availability. The copying test keeps original payload values unchanged, preserves the existing row-list object, nested metadata and booking URI, retains an unknown course name, and verifies that a top-level mutation to the output copy does not alter the input. It does not exercise or change cache merging, persistence, course selection or booking behavior.

One truthy tuple timestamp appears in the malformed-course test under each priority field: **two Python-only robustness subtests**, not JSON wire fixtures. The other 82 subtests use JSON-representable payload values. All age assertions supply a frozen aware `now`; this pure suite does not independently test the default wall clock or UI rendering. The four timezone fixtures represent the same instant, seven minutes before 00:05 on January 3 in Perth.

Before import, the runner isolated LOCALAPPDATA, TMP, TEMP, TMPDIR and XDG_CACHE_HOME and blocked socket connections, DNS, urllib calls and browser opening. Recorded app imports were exactly `app` and `app.cache_observations`. There was no Qt/core/provider/alert-worker import, native-device/UI execution, live booking, notification delivery, remote action or publication. Source hashes, archive bytes, git status and the frozen test remained unchanged across the execution. This child wrote only its scratch regression/evidence directory and left all source checkouts untouched.

[freeze-before-run.json](freeze-before-run.json) records the test/runner hashes and archived `timestamp`/`dated_results` definitions read without importing or executing bundle code. Archive SHA256 `63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30`; archived `app/cache_schema.py` SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`. Matching those timestamp-selection contracts does not prove full desktop/mobile or runtime-bundle integration.

No blocker remains within this delegated scope. Aggregate tests, actual UI behavior, final remote commit and CI are the parent's responsibilities. Historical Windows cache-close diagnosis and native-device limitations remain unresolved by this pure test run.
