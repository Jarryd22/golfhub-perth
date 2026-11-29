# Independent course-identity repair review — 29 November 2026

**No code or evidence blocker found in the reviewed repair.** The one-condition change in `app/shared_cache.py:73` rejects missing or non-string `site_name` values at the existing snapshot boundary. It prevents the reproduced list/dictionary identities from reaching course-name membership operations, while preserving the current recovery paths and saved bytes. The parent still needs to finish its aggregate/static checks and publication verification; this review does not substitute for them.

Review was read-only except for this file. No tests, probes, archived code or workers were rerun, and no repository source, workflow or remote state was changed.

## Production scope and compatibility

The complete production diff is:

```diff
-        if not isinstance(result, dict):
+        if not isinstance(result, dict) or not isinstance(result.get("site_name"), str):
```

The error remains the existing `ValueError("Cache response contains an invalid course result")`. Local reads already catch this and return `None`; downloads already validate before saving and also return `None` on rejection. Consequently malformed local data follows ordinary startup recovery, while malformed downloaded data cannot replace a usable saved snapshot. Rejection applies to the entire malformed payload, consistent with the existing policy for invalid records/rows; there is no partial-course dropping or merge layer.

This exact identity condition already exists in the unchanged runtime ZIP's `app/cache_schema.py`. Its code was read for comparison, not imported or copied wholesale. The desktop's existing row rules remain intact: absent or null `decorated_rows` stays accepted, and non-list rows or non-dictionary row elements stay rejected. The bundle has different row validation; those differences were deliberately not imported.

Missing, null, boolean, integer, float, list and dictionary names are rejected. Known, unknown and empty strings remain accepted. Thus the repair enforces the known identity type contract without imposing a new catalog whitelist, nonempty-name policy or timestamp rule. Although only list/dictionary values reproduce the Qt crash, rejecting the other non-string forms is a justified application of that existing contract. No freshness, subset preservation, provider, worker lifecycle, booking or UI behavior is otherwise changed.

## Test review and retained results

| Evidence | Baseline PR34 | Repaired working tree |
|---|---|---|
| New pure cache-boundary suite | 10 methods: 4 pass; 6 failing methods containing 29 failed subtests | 10 pass; no failures/errors/skips |
| Startup module with the same added regression | 21 methods: 20 pass; one method has two errored subcases | 21 pass |
| Same actual-main probe, five cases | 35 assertions: 19 pass, 16 fail; four Qt callback TypeErrors | 35 pass; zero callback or execution errors |

The ten new pure methods exercise validator nonmutation, real local reads/writes, mocked HTTP downloads, preserving previous bytes or not creating a new cache on rejection, invalid records at every position in a mixed payload, optional/null rows, unknown/empty names, nested-row rejection, disk-write failure and malformed age metadata. These are behavior checks at the consumer/persistence boundary, beyond checking the new condition alone.

The added startup method uses the existing `assert_startup_recovers()` helper with list and dictionary names. It confirms the 100 ms shared-cache check remains scheduled, malformed local bytes are not rewritten by the initial read, and the UI does not claim that invalid data is saved-cache results. AST comparison found all **43 pre-existing startup class methods, including helpers/fixtures, unchanged**; only the new method was added. Existing assertions and cleanup were not weakened.

The retained pure test copy and checked-out test are byte-identical, as are the retained startup baseline test copy and final startup module. The pure runner/test hashes match across baseline and repair, both pure logs match their recorded hashes, and every actual-main result file matches its entry in the corresponding summary. Baseline failures remain retained rather than replaced by the later passes.

The actual-main baseline separately demonstrates two outcomes. A malformed local identity raises during startup rendering before the normal shared request is scheduled, leaving the initial empty state. A malformed download is accepted and persisted before the UI callback raises, leaving a checking-cache status and damaged saved data. With validation applied, the former makes the normal shared request and renders/saves the healthy 9:00 am fixture; the latter retains the original 8:00 am saved rows and original file bytes with a completed saved-cache status. The healthy control case continues to pass. Four inspected baseline/repaired screenshots agree with these outcomes.

**Reporting qualification:** `main-baseline/summary.json` reports `execution_errors: 0`, but that counter excludes `callback_errors`. Its per-case results and failed callback assertions explicitly retain the four `unhashable type` errors. Report baseline as 19/35 passing with four callback errors, not as an error-free execution. The launcher exits based on execution completion, so exit zero alone is not an all-pass test result. Retained stderr contains Qt `Unknown property cursor` warnings (200 baseline and 240 repaired); these do not replace the recorded callback evidence.

## Probe safety and scope

The actual-main runner uses fresh temporary LOCALAPPDATA/TEMP/TMP/XDG cache paths before application imports, offscreen Qt, a fake Perth date, and explicit synthetic saved/download payloads. It invokes real `ui.main()`, the scheduled startup path, real cache workers, existing callbacks, actual disk persistence and normal ownership release. The HTTP transport returns in-memory JSON; sockets/DNS, browser opening, live provider fetching and booking-dialog construction are guarded. Recorded blocked-call lists are empty. The UI driver has a fixed 20-second deadline and each child has an outer 30-second limit; no timeout or rerun is recorded.

The new startup unit regression intentionally intercepts scheduling and disallows workers; it is not itself real-worker evidence. The separate actual-main run supplies that narrower evidence. Pure tests isolate the cache directory and intercept HTTP; their external runner additionally blocks networking/browser calls before imports. No providers, live booking cells, holds, notifications or deployed services are used.

This is controlled malformed-fixture reproduction on Linux source widgets, not evidence that published production data currently contains these malformed identities. It does not validate native Windows/Android, installed releases, live provider or booking behavior, notification delivery, or the historical Windows `cache_close` failure.

## Provenance

Both run sets record baseline commit `0966d186d70a70313697293174010ebb58eff789`; the repaired application was an uncommitted working-tree change at run time. Source hashes distinguish the two and must accompany that commit description:

| Item | SHA-256 |
|---|---|
| Baseline app/shared_cache.py | `ca42e9054d611e8368556328266479b320baf96217c8a69d5997a198a448885d` |
| Repaired app/shared_cache.py | `550cf1022e2d298a6121d4e37568b00ba0aa87ffb00c2f770ad30ec661f74eb2` |
| Unchanged app/qt_golfhub_app.py | `bbf50a775cfbfbe8e126fac8b0fd958545d7455567fc76d72e9aac5ff0cc7403` |
| New cache-identity test | `e31dc62bda83a03b209574363b23e8e49b2fd3838533148896192ba72c2b60ce` |
| Startup test, identical before/after application repair | `b509038bc5d39f518b053cd96a23dafe0dc61d233d9b5fd988f7e2b2f6897289` |
| Retained actual-main probe at review | `d21fb6aeb9bfcca487a4adccae2e7e12ffde36071dfdd9790a1aee8c34a76b70` |
| Unchanged runtime archive | `63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30` |
| Existing archived cache-schema member | `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10` |

Aggregate checks, remote branch/PR and exact-head CI were outside this independent review and are not claimed complete here. Canonical desktop/mobile reconciliation and the separate subset/freshness work remain open; the Windows cache-close timeout remains unresolved. No denied operation, uncertain mutation or other review blocker occurred.
