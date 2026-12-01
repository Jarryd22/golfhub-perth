# Follow-up review: proposed live-only preparation adapter

**Recommendation: proceed with the parent's bounded design, including cold-cache pass-through and the explicitly disclosed conservative unknown-age fallback.** No new schema/expiry decision is required for that conservative scope. This supplements the earlier source trace; it is design review only, not a review of implemented code or a runtime result.

Proposed `prepare_live_snapshot(date, holes, results)` in `app/shared_cache.py`:

1. Use the existing serializer/make_snapshot and current PR35 validator for the incoming raw snapshot.
2. Load the validated previous snapshot for exactly the submitted date/round. If there is no usable previous snapshot, return incoming unchanged. This preserves the established cold-save representation; no per-course timestamp needs inventing when nothing is being merged.
3. With a valid previous snapshot, apply the exact archived `merge_snapshots` using the already proven timestamp/dated-results helpers. Do not replace the desktop validator or import a runtime ZIP/module.
4. Conservatively reject a merged record with falsy `checked_at` so retained unknown age cannot inherit the new envelope timestamp on a later PR36 read. Validate the final raw snapshot and return it.
5. Keep the existing `save_local_snapshot(...)` call in `scan_finished` around the returned preparation. Its existing exception handling leaves prior bytes unchanged if preparation or saving fails. There must be no whole-file overwrite fallback after a merge failure.

The caller remains only the completed/noncancelled/nonclosing live save. General save and shared-download replacement stay unchanged. Actual live results, errors, last_results and BOOK data remain the current attempt rather than merged disk fallback.

## Test/mock compatibility is deliberate, not a reason to overfit production code

Existing tests patch `ui.save_local_snapshot`; retaining that call site preserves their interception. There is no existing test patch of `ui.make_snapshot` found in the bounded test-source search. The new helper's own load occurs through `shared_cache.load_local_snapshot`; a mock of the UI alias does not affect that load. Tests must continue using their isolated cache directory and explicitly understand whether a real same-key file exists.

Cold pass-through preserves exact saved-result equality for no-prior cases. Two startup-scheduling scenarios, however, create a real same-key A-only saved file in setup and then assert timestamp-free result dictionaries after live completion. A valid-prior merge intentionally persists checked_at, even when every course was refreshed. It is reasonable to update that exact expected saved result to include `checked_at=saved['generated_at']` for these ordinary fresh incoming records. Retain full dictionary equality, date/round/context checks, and separate assertions that raw live results/BOOK inputs have not gained persisted metadata.

This updates the expected persistence contract; it is not permission to weaken equality to a subset of fields, remove assertions, discard metadata from production output, or add semantic-equivalence branches solely for old tests. Preserve any failed old-oracle run if it occurs. Report the changed prior helper/assertion accurately; do not claim all previous test ASTs stayed identical after this intentional change.

## Accepted limitations

- A carried record with falsy unknown age can cause the **entire live save to be declined**. Current live rows still render, and previous file bytes remain usable; the new A is not cached in that edge case. This is the conservative alternative to silently making B fresh. It must be visible in the report/backlog and tested. A blanket guard may also decline a merge due to an unknown-age direct link, although such links do not display observation age; that is conservative rather than a correctness failure.
- A prior valid future timestamp can still outrank a current successful/empty result under the preserved newer-observation rule. Normal checked-empty replacement should be asserted against an older ordinary prior observation, and the future case should separately assert the retained future warning. Do not claim unconditional replacement or silently introduce a freshness cutoff.
- Truthy malformed/naive prior timestamps remain unknown when carried; successful incoming data can replace them according to the existing helper. Extreme timezone conversion overflow may abort preparation and leave prior bytes intact. No fallback overwrite is acceptable.
- No-prior omitted courses remain unknown/absent. The adapter must not synthesize empty successful records. A true error without prior good data stays an explicit error. There is no per-course circuit-breaker record in this source; a defensive omission fixture must be labelled as such.
- The helper may stamp an old envelope-derived time into a retained course's checked_at, as the already verified merge contract does. It preserves the original time rather than advancing it, but it does not recover an independently measured check time that was never stored. Avoid claiming new precision of historical observation provenance.

## Bounded verification expected

Test raw input immutability, known-old B retention, queried B positive then genuinely checked-empty replacement, failure with/without prior good rows, omission, repeated failure/recovery, cold/invalid-prior cache, unknown-age no-save, future/overflow limits, date/round isolation and cancelled/outer-failed save suppression. Use real isolated files and the current UI offline Find/BOOK paths to confirm original age, raw dated URI and submitted player/time/round context. Preserve current validation/nullable-row and save-failure contracts. Existing shared-download tests should show that endpoint still replaces its file as before.

Normal UI ownership gates and synchronous GUI save ordering make a new global lock unnecessary absent a demonstrated supported-path race. Separate processes/external writers remain unverified; the generic fixed temporary-file writer is unchanged.

This reviewer performed only read-only source/mocking-contract inspection and wrote this scratch note. No tests/runtime, application edits, remote/provider/browser/booking/notification actions or denied retries occurred. Historical Windows lifecycle, native behavior and canonical installed-source reconciliation remain unresolved.

## Exact proposal follow-up

Reviewed `/workspace/scratch/golfhub-20261201-subset-cache/adapter-proposal.txt`, SHA256 `f514ee48f967f341d260eff24683b4007881f77617e94ab9aba7c2423a76a431`. The actual wrapper name is `make_live_snapshot` (the earlier design name was `prepare_live_snapshot`). Its merge function is AST-identical to the archived function, excluding location fields: True. No substantive blocker found in this proposed source. It implements cold pass-through, validated same-key loading, exact merge, the conservative falsy-time rejection and final desktop validation as reviewed. Integration must supply the existing `timestamp`/`dated_results` imports and retain the existing outer save exception boundary. The proposal has not been applied or runtime-tested by this reviewer.
