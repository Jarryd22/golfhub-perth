# Independent final review — 4 December 2026

No blocking source, test, evidence or preservation issue found. This is a read-only review of source and saved execution records; the reviewer did not rerun tests or access remote services.

The reviewed baseline is PR39 `ee36f4413338b01c43fc357c00f77c37422c027d`. Final `app/shared_cache.py` SHA256 is `def5f584ac488c9bfac06509502692d301ee36d91b21db59307e1e3cc71eb483`; new regression file SHA256 is `f45e72870cdb5eb1fa749f31619ea180de56458681c28edf676183812934ea66`.

Only `make_live_snapshot` changes among application functions. The unchanged merge first materializes known per-course times. Setting the local merged envelope to null when a retained time is falsy allows current successful A to persist without letting unknown B inherit the new write time. The change is confined to the desktop completed-live save call. Generic saving/shared downloading, validation, timestamp parsing, global merge, clock filtering, provider logic, UI, cancellation, archive and workflows remain unchanged. Explicit successful empty observations still replace old rows; omission does not create an observation; failure fallback retains its provenance. The conservative overall “saved earlier” label is an intentional consequence, with known per-course labels still available.

Two existing methods formerly required the old refusal policy. Their replacements now require actual saved fresh rows, unchanged unknown history, truthful observation labels and reload behavior. All other 28 definitions in the subset test and 56 in the startup test are AST-identical. The ten new methods cover all seven missing/falsy envelope variants, repeated merges, known and malformed times, checked-empty success, omission/failure metadata, eventual refresh of the last unknown course, date/round isolation, invalid-input rejection and unchanged full-snapshot replacement. The final stronger file is byte-identical to its frozen scratch copy; null-envelope and fixture-URL refinements strengthen the initial version.

Saved execution reconciliation:

| Evidence | Baseline | Final repair |
| --- | --- | --- |
| Minimal real-main proof | 64/66 checks; 2 failures | Historical proof retained |
| Definitive real-main harness | 303/341 | 341/341 |
| New pure regression suite | 4/10 methods pass; 14 guard-error records across 6 methods | 10/10 methods; 25/25 subtests |
| Strengthened subset/startup suites | 6 guard errors / 1 missing-A error | 24/24 and 32/32 |
| Aggregate | Prior evidence retained separately | 448/448 across 28 processes |
| Existing offscreen smoke | No new baseline run | 16/16; zero callback errors |

The definitive main result is 311 child checks plus 30 cross-process checks across ten cases/twenty processes. The same harness hash and assertion names/order are used before/after. All stages complete with exit zero, no callback/execution errors, identical source before/after, and summary results matching raw result files. The source hashes match the exact old and repaired checkouts. This verifies normal writer close and a distinct offline reader; it does not test abrupt termination or native scheduling.

The pure baseline has ten errored subtests and four whole-method errors. It reaches 23 subtests; two later failure-provenance subtests are not reached because the earlier save raises, and are not counted as unittest skips. All 14 error messages are the existing production guard. Final raw log hashes and frozen source/test hashes match. Earlier v1 baseline/repair, original refusal-oracle failures (six subset assertions and one startup assertion), first aggregate and final stronger reruns remain separate historical records.

Final preservation passes all 12 checks. The 448 aggregate tests reconcile as 259 desktop, 152 cache/integrity and 37 additional, with 28 matching QA_RESULT records and no failures, errors, skips or nonzero process exits. All 38 test hashes and six source-hash fields representing five files match. Original checkout HEAD/status/14 files, seven prior clean worktrees, Qt/core/observations/shard files, runtime archive and all five workflows are preserved. Only shared_cache differs among runtime files. Ordinary repair-branch CI triggers remain unchanged; no production trigger was added or executed.

The final dated report and current cumulative entries accurately distinguish this fresh-A durability repair from yesterday's passing B-retention diagnostic and coverage wording. All 20 current dated Markdown targets resolve. Report counts, hashes, failed-attempt history, source-versus-device scope and publication-pending wording agree with the records. Exhaustive final artifact packaging and postpublication exact-head CI are subsequent parent-owned checks.

The smoke command record confirms exit zero and the report confirms sixteen passed checks, including an intercepted handoff; that command record alone does not capture cwd/source hashes. The exact source is independently established by the aggregate and main-harness records. Existing Qt stylesheet/offscreen warnings are retained. No native Windows/Android, real provider, browser association, live booking, notification delivery, updater, production workflow or actual disk-failure claim is made. Historical Windows cache_close and canonical integration remain unresolved. No new denied action or uncertain operation occurred during this review.

Supporting files: `source-review.json`, `evidence-review.json`, `final-preservation.json`, `document-links.json`. Final preservation SHA256: `ad2ba106f2881ed034773178f9f6cb24dc124897b8cabe34417e5216a1b17311`.
