# 16 December Perth — shared forecast preparation to local publication

Confirmed distinct gap on PR8: one null measurement on the last forecast day causes the preparation request policy to reject all sixteen days before PR8's per-day parser runs. The narrow repair validates complete rows while leaving the original response intact for the existing parser to omit incomplete days. All-incomplete and malformed array responses remain rejected. No global cache schema, provider fetching, retries, cooldowns, tee-time parsing or deployment changes.

Baseline main: `25de15b65af6f9dcad4a4d13788fb87ab976df31`. Weather draft PR8 verified remotely at `cd70fd63bad89bed73b12a60d7c5d14c30c29da6`, branch `fix/cache-refresh-incomplete-weather`, with38 open drafts through PR40. The repair is stacked only on PR8 and its existing weather dependencies, not the desktop stack. Existing PR8 unit coverage tests per-day parsing and all-incomplete policy responses, but does not protect valid neighbouring days through the preparation policy.

## Results

Three deterministic sixteen-day fixtures: final-day high null, low null, or all six measurements null. Other days are valid, including a genuine all-zero weather measurement on Dec17. Dates Dec16–31; fixed UTC timestamp Dec16 00:00 (08:00 Perth). Each pipeline run prepares41 course locations, runs seven four-day shards for both round lengths, validates the real28-day index, then copies the stage to an isolated local `publication/public/cache` directory. Each run produces56 snapshots and2,072 synthetic tee-time records. Artifact archive contains complete outputs and logs.

| Version | Assertions across3 variants | Dec31 weather objects per variant | Genuine zero objects retained | Valid forecast days/location |
| --- | --- | --- | --- | --- |
| Main |36/42 |74, including74 all-zero placeholders in all-null variant |74 |16 including bad final day |
| Exact PR8 |36/42 |0 |0 |0 |
| Repair |42/42 |0 |74 |15 |

Main fails omission assertions; PR8 fails valid-day/genuine-zero retention assertions. The repaired final day is null in all74 course/round records, and all888 out-of-horizon records remain null. Tee-time rows, dated round URLs, course/date/round scope, generated_at and prepared per-day metadata remain intact. Local copied publication bytes equal the validated stage. Each run issues exactly41 intercepted forecast calls; shards issue none. No live weather or booking requests occurred. The supplied public observation of74 placeholders at06:37 and recovery at07:37 is context only, not re-audited or evidence of an active outage/deployed repair.

New regression file:3 methods, with six missing-field subcases. Exact PR8 has six errors in the retention method; repaired3/3 pass. Existing cache aggregate plus new tests: **99/99 passed**. Existing malformed/all-incomplete rejection tests remain passing. Review of the final12-line policy change confirms only a local validation view is filtered; returned provider response and index/date alignment are unchanged.

## Reproduce

```sh
/workspace/golfhub-perth/.venv/bin/python probe.py ROOT OUTPUT high
/workspace/golfhub-perth/.venv/bin/python probe.py ROOT OUTPUT low
/workspace/golfhub-perth/.venv/bin/python probe.py ROOT OUTPUT null
PYTHONPATH=ROOT /workspace/golfhub-perth/.venv/bin/python -m unittest discover -s ROOT/tests -p 'test_cache*.py' -v
```

Use a new OUTPUT directory per run. ROOT was `/workspace/golfhub-20261216-main`, `/workspace/golfhub-20261216-weather`, or `/workspace/golfhub-20261216-repair`. The probe calls actual preparation `main()` including bounded child process and worker entry, shard `main()`, and index `main()`. The child command is redirected to the same fixture wrapper so network prohibitions survive process boundaries. Geocoding/forecast transport and tee-provider fetch boundaries are substituted. Tee rows are synthetic; the real weather getter, preload, serialization, health gate and index execute. Socket connection/DNS are forbidden. Fixed datetime applies to forecast/parser/artifact/shard/index modules; retry/cooldown clocks and their timing were not under test.

Retained setup failures: first baseline run completed pipeline but its assertion reader used nonexistent `hole_type` instead of actual `holes`; corrected harness field. First draft probe then indexed an expected good day without guarding its absence, raising KeyError and exposing whole-forecast rejection. Corrected assertion handling records the failure without aborting. Both logs and initial script are retained. Neither was a passing run; no product test was relaxed.

## Limits and publication boundary

This is Linux pipeline-entry-point fixture verification, not desktop/native Android/Windows UI or actual provider correctness. Real tee-time collection, live weather, GitHub artifact transfer, remote cache publication, installs, booking, alerts and notification delivery were not run. Local publication means index plus byte-identical directory copy only; no cache branch or production workflow is touched. Historical Windows cache_close and canonical desktop/mobile integration remain unresolved.

Source workflow triggers inspected: repair-branch push/PR activates offline cache tests; production refresh/course-news push triggers require main, alerts require dispatch, and production workflow_run listens to main alerts. No manual dispatch is authorized or used. Remote repair head, draft PR and terminal CI are recorded separately after publication. No merge/release/deployment.
