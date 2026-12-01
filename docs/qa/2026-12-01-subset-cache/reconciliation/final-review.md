# Independent final implementation review — December 1

**No substantive implementation blocker found.** The repair uses the preserved merge algorithm only for completed desktop live saves, retains the actual live-attempt UI, and handles unrepresentable carried unknown age by leaving the prior file intact. Publication, remote head and CI verification remain parent-owned and are not claimed here.

Reviewed worktree `/workspace/golfhub-20261201`, based on exact PR36 `305523bffe8d92cb74258269757b8c59e48fc091`. Candidate identity is the following working-tree hashes, not the unchanged base HEAD alone:

| File | SHA256 |
| --- | --- |
| app/shared_cache.py | ea75f88fb03832c891a54d93b083211a2fff7ddd8b6b3a0ba59fbdd9ab58b4b4 |
| app/qt_golfhub_app.py | da766e05e7b636f8746efb50566a5f936b20bf9267df3ac8466aa11537c8312f |
| tests/test_startup_cache.py | f46da3374f25f8605267cfe67f61efb5f92262db295fc5ab138abf6537f2f82a |
| tests/test_cache_subset_merge.py | 98c4f8386681dbab646ed7fd5c73a2f16612183fdc112c345fa077f76c14eed5 |

## Production-code review

`merge_snapshots` is AST-identical, excluding location attributes, to the previously verified function in the preserved `app/cache_schema.py` ZIP member (member SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`). It reuses the already present `timestamp` and `dated_results` functions from `cache_observations`; no ZIP module executes in the app.

`make_live_snapshot` builds and validates the incoming raw snapshot with the current desktop boundary, loads only the same date/round prior snapshot, preserves the cold-cache representation when no usable prior exists, and otherwise performs the exact merge. Falsy carried times cause ValueError before any write, preventing a later cache read from inheriting a fresh envelope age. Final validation preserves the current identity/null-row/nested-row contract.

The only existing Qt function body changed is `GolfHub.scan_finished`: the existing save call now receives `make_live_snapshot(...)`. Its closing/cancel branches still return before saving. Current live results, last_results, error cards, result rendering, context and BOOK objects are untouched. A provider failure can therefore remain an explicit live error while the on-disk fallback contains older good rows marked stale; old rows are not relabelled as freshly fetched live results.

All ten old shared_cache function bodies are byte-identical, including general save, shared download, load, validation and age formatting. All five workflow files, provider core, course-results helper and observation-display module are byte-identical to the base. Only the two new shared-cache functions and their imports are added. There is no generic-save merge policy, provider retry, worker ownership change, expiry cutoff or new circuit-breaker schema.

The existing outer save exception boundary remains in place. Preparation/validation/overflow failure leaves previous bytes untouched; it does not fall back to destructive whole-file replacement. Cold/invalid-prior cases still save the normal incoming shape. Ordinary successful empty results replace the queried course; unrelated courses retain their rows, URI and original observation time. Error fallback and newer-prior preference remain the exact preserved contract.

## Test changes are precise

There are 17 new pure persistence tests and two new Qt tests. Of 52 prior startup class methods/helpers, only `StartupSearchSchedulingTests.assert_live_context_survives_startup` changes: its full saved-result equality now explicitly includes `checked_at=payload['generated_at']` for a valid-prior merge. The two calling scenarios already create a real same-key saved file. This is an intentional persisted-metadata expectation change, not a weakened subset comparison. All other prior class methods are AST-identical; 28 previous tests remain, with 30 total after the two additions.

The new pure suite covers real isolated files, unqueried row/metadata retention, checked-empty replacement, repeated failures/recovery, omission, explicit errors without prior good data, cold/other keys, validation preservation, unknown-age rejection, truthy malformed-time preservation, timestamp ordering, overflow and unchanged generic/shared saves. The final future-time test includes actual `decorated_rows=[]`, explicitly proving the retained future-prior limitation. One earlier passing version tested a positive incoming row instead; it is preserved separately.

The Qt additions assert that a later offline course filter sees retained rows under the original age, keeps group/time filtering, and does not mutate current live input. The unknown-age case asserts exact saved bytes unchanged while current live results still render. Current raw live/context guarantees remain separately asserted.

## Reviewed execution evidence

This reviewer did not run tests. Read-only review inspected the parent/agent records under `/workspace/scratch/golfhub-20261201-subset-cache/` and `/workspace/scratch/golfhub-20261201-subset-merge/regressions/`:

- Initial bounded known-baseline replay: one case, **10/13 checks passed**, three existing subset failures, no execution error. This is separate from the larger acceptance run.
- Final frozen startup module on PR36: **30 methods, 26 pass / 3 fail / 1 error**, no skips. Two failures are the intentional new persisted-metadata expectation in the existing scheduling scenarios; the new unknown-age byte-preservation test also fails. The error is StopIteration while the new test searches the overwritten file for missing B; it is not a Qt callback error claim.
- Same startup module on candidate: **30/30 pass**, zero failures/errors/skips.
- Final pure suite: **17/17 pass**, zero failures/errors/skips, exact test hash shown above. The earlier 17-pass version before strengthening the future-empty case remains a separate execution, not extra final test methods.
- Full final aggregate: independently summed **416 methods across 28 processes**, all exit 0, zero failures/errors/skips. The reported groups 244 desktop + 135 cache + 37 additional sum correctly. The grouped cache discovery process covers multiple files. Every source/test hash listed in the summary matches the reviewed final worktree.
- Frozen actual-entrypoint probe: **11 cases, 139/174 baseline assertions → 174/174 repaired assertions**. Both runs use script SHA256 `fd621a01d59aba8307c081cc738172fddbe411474a12a85c2a06edb13b023f70`. All 11 repaired cases have completion sentinels, main exit 0, zero callback/execution errors and unchanged recorded source hashes.

The entrypoint cases cover A-only fresh/empty, B refreshed/checked-empty/provider error, cancelled scan, whole-scan executor failure, independent date/round, cold cache and unknown carried age. The driver runs actual ui.main/event loop, local files, cache/live workers and normal ownership release. External fetch/shared boundaries are controlled, sockets/browser/booking paths blocked. The synthetic whole-scan failure is injected before its executor runs; this is not a production outage claim.

The entrypoint's **10 BOOK mouse actions** terminate at an intercepted `open_tee_time` app handoff. All preserve the dated row URL and submitted group/time/date/round after pending edits; checked-empty B correctly produces no BOOK action. This is not real browser navigation, booking-plan/hold execution, or live-provider bookability verification.

I inspected `entrypoint/repaired/subset_fresh_a/offline-find.png`: Maylands remains available offline with its old 08:00 row and visible **Last checked 2 hours ago** beneath a newer snapshot badge. This is Linux offscreen source UI. The age came from the preserved previous observation/envelope fallback, not a new independent provider measurement.

## Retained intermediate history

The first larger entrypoint baseline had **138/174 passed**, 36 assertion failures. A single fixture wording assertion incorrectly required status text `Availability incomplete`; the existing source status is `Availability could not be checked`. The correction retains the explicit error and empty-row conditions and changes only that expected wording. Both scripts/results are preserved; the corrected baseline still has 35 product/contract failures. No runtime code or test timeout was altered to obtain that baseline.

The final pure test strengthens future ordering to use checked-empty data; both earlier and final passing test files/results remain identifiable. These executions are not erased or counted as distinct final methods. Previous November 27–30 failures and the historical Windows cache_close timeout remain separate evidence. The unchanged 11-method Linux lifecycle module's normal aggregate pass does not diagnose or resolve that Windows failure.

## Limits that must remain explicit

- If a carried course has a falsy unknown observation time, the entire new live save is declined; old file bytes survive, but new A is not cached in that edge case. Truthy malformed times remain explicitly unknown rather than becoming fresh.
- A valid future prior timestamp can outrank a current checked-empty result under the preserved ordering rule. PR36 labels that future time; the repair does not introduce a cutoff or promise unconditional empty replacement.
- Extreme aware conversion overflow leaves the old file unchanged through best-effort saving. No whole-file fallback is added.
- There is no per-course circuit-breaker skip record in this source. Omission is tested as absence of an incoming observation, not as a fabricated new boolean state. Missing prior data still cannot establish checked availability.
- No-card/checked-empty coverage presentation, idle age updates, multi-instance/external-writer coordination, canonical installed-source reconciliation, native Windows/Android/UI/accessibility, actual weather/provider/bookability and notification delivery remain outside scope. The fixed generic temporary-file writer and shared-download replacement behavior are unchanged.

This review consists of static diff/AST/byte/hash/test-source/log review and inspection of one existing screenshot. No tests/runtime, source edits, remote/provider/browser/booking/notification actions or denied-route retries were performed. Only this scratch review artifact was written. No action was denied or left uncertain.
