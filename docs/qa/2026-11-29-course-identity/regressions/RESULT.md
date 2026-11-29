The frozen supplemental suite reproduces the PR34 course-identity validation gap and passes against the parent's focused repair. This child edited only this scratch evidence directory; it did not edit a source checkout, run providers or UI workers, publish a branch, or access remote services.

| Run | Source | Methods | Failed subtests | Errors / skips | Exit |
|---|---|---:|---:|---:|---:|
| Baseline | Clean `/workspace/golfhub-20261121`, exact PR34 `0966d186d70a70313697293174010ebb58eff789` | 4 passed; 6 failed | 29 | 0 / 0 | 1 |
| Repaired | `/workspace/golfhub-20261129`, same base commit plus parent's uncommitted string-identity guard and startup regression | 10 passed | 0 | 0 / 0 | 0 |

There are 54 subtests in each execution: baseline 25 passed / 29 failed; repaired 54 passed. These are 10 unittest methods, not 54 separate test methods or 29 separate product defects. The baseline failures all report acceptance of malformed identity or failure to raise `ValueError`; the four compatibility methods pass on both versions. No import errors, timeouts, skipped cases or retries occurred. Both initial executions and complete logs are retained unchanged.

Exact commands:

```sh
python -B /workspace/scratch/golfhub-20261129-course-identity/regressions/run-regressions.py --root /workspace/golfhub-20261121 --test-file /workspace/scratch/golfhub-20261129-course-identity/regressions/test_cache_course_identity.py --output /workspace/scratch/golfhub-20261129-course-identity/regressions/baseline
python -B /workspace/scratch/golfhub-20261129-course-identity/regressions/run-regressions.py --root /workspace/golfhub-20261129 --test-file /workspace/scratch/golfhub-20261129-course-identity/regressions/test_cache_course_identity.py --output /workspace/scratch/golfhub-20261129-course-identity/regressions/repaired
```

The same test file was used without modification for both runs: SHA256 `e31dc62bda83a03b209574363b23e8e49b2fd3838533148896192ba72c2b60ce`. The runner SHA256 is `68505cfc7bb1af0b02289f351171019d459be164db9b19574dabc98c75a8a288`. Actual `app/shared_cache.py` SHA256 was baseline `ca42e9054d611e8368556328266479b320baf96217c8a69d5997a198a448885d`, repaired `550cf1022e2d298a6121d4e37568b00ba0aa87ffb00c2f770ad30ec661f74eb2`. The repaired code is identified by source hashes and recorded dirty status, not represented as a new committed head.

Coverage:

- Missing, null, boolean, integer, float, list and object course identities are rejected by the validator and by the actual local/download entry points. Malformed local bytes remain untouched; bad downloads retain a prior valid file, and list/object downloads cannot create a new saved snapshot.
- Mixed valid and invalid course payloads reject the complete payload when the bad course is first, middle or last, rather than accepting a subset or replacing saved bytes.
- Known, unknown and empty **string** names remain accepted. Missing row collections, null collections, empty collections and valid rows with custom metadata survive validation, download, save and load unchanged (12 combinations).
- Existing nested-row rejection remains enforced (six malformed collection/row forms).
- Valid downloaded rows remain usable after a simulated local write failure, preserving the previous valid file (PR30 behavior).
- Seven unknown-age metadata representations retain valid rows and the `saved earlier` label (PR34 behavior).

The tests use the actual desktop `app.shared_cache` import. The runner sets isolated LOCALAPPDATA, TMP, TEMP, TMPDIR and XDG_CACHE_HOME before imports; it blocks socket connections, DNS, urllib access and browser opening outside the explicitly mocked in-memory download fixture. Cache reads/writes occur in temporary directories. The suite has no PySide6/Qt import or dependency and its `test_cache_*.py` filename is compatible with the cache-test discovery pattern. No provider, alert-worker, live booking or notification delivery path was exercised. No installed Windows/Android or visual/UI claim follows from these tests; the parent's separate UI reproduction is distinct evidence.

The runner records exact subprocess argv/environment, Python version, source/test hashes, method/subtest outcomes, full failures, exit statuses and start/end git status in [baseline/summary.json](baseline/summary.json) and [repaired/summary.json](repaired/summary.json). Full stdout/stderr are [baseline/tests.log.gz](baseline/tests.log.gz) and [repaired/tests.log](repaired/tests.log). Each run found no tracked source changes, unchanged archive bytes and unchanged test bytes. The original dirty checkout was never modified.

Read-only compatibility audit: [identity-fixture-audit.json](identity-fixture-audit.json) enumerates every explicit `site_name` dictionary value/call keyword in existing PR34 `tests/**/*.py`: 17 literal strings, 22 computed expressions, zero literal nonstrings. Computed expressions are course `.name` values and three named fixture parameters; the audit does not claim dynamic proof of every constructed fixture. Existing snapshot-shape tests explicitly preserve missing/null rows, nested-row rejection and save-failure behavior. Existing startup tests preserve unknown timestamp fallback. The parent owns aggregate validation of all existing tests.

The archived contract was read as bytes, not imported or executed. `.github/alerts-runtime.zip` SHA256 `63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30`; its `app/cache_schema.py` SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`. Its existing course-result guard requires `isinstance(result.get('site_name'), str)`. Only that identity requirement informs this focused candidate; the archived validator's different null-row/nested-row semantics are not imported or substituted. This does not resolve canonical desktop/mobile integration.

No blocker remains within this delegated scope. Historical Windows cache-close diagnosis, native-device behavior, live-provider correctness and notification delivery are outside this evidence.

Publication packaging note: the baseline raw log contains six trailing spaces emitted by unittest subtest headers. The first whole-staged-patch whitespace check failed on those six lines. Exact original bytes are retained as deterministic `baseline/tests.log.gz`; decompression matches the original recorded log hash. Scratch raw logs and historical runner paths remain unchanged. No test or assertion was changed or rerun.
