# December 4 independent durability design review

No source/consumer blocker found. Given the parent's completed unchanged-app reproduction of fresh-A loss, setting the **merged local snapshot envelope** to null when any retained effective course time is falsy is a focused, compatible desktop adapter policy. It avoids a new sentinel, schema field, global merge change or UI rewrite.

Reviewed clean PR39 `ee36f4413338b01c43fc357c00f77c37422c027d` in `/workspace/golfhub-20261203`; [metadata](metadata.json) records hashes and exact archive-helper parity. This task performed source/AST/text inspection only. The parent reports its independent actual-main baseline has 64/66 assertions passing in two writer/reader cases: fresh A's new row is lost on disk/restart with unknown B, while B survives and the known-B control passes. No claim about natural deployed incidence is made.

## Existing behavior and exact scope

PR37's intentional unknown-age guard remains in PR39. It raises before the atomic writer whenever the merged results contain falsy checked_at. scan_finished catches the exception and displays the raw fresh live result; previous cache bytes remain. B already survives honestly. The authorized defect is that fresh A is not durable. December 3 correctly retained that distinction rather than inventing a B-loss repair.

The proposed change belongs only after merge_snapshots inside make_live_snapshot:

```python
if any(not result.get("checked_at") for result in merged["results"]):
    merged["generated_at"] = None
```

Keep final validation, the existing writer/catch, cold-cache passthrough and PR38's future-prior filter unchanged. Do not replace or retimestamp result dictionaries, introduce marker strings, broaden the condition to all parse failures, or change global dated_results/merge behavior.

## Why it survives reload and repetition

The unchanged merge first applies dated_results separately to previous and incoming snapshots. Each result therefore already has its effective checked_at from its own checked_at, stale_since or original envelope. Normal desktop live producers supply no per-course timestamp; the freshly constructed incoming envelope provides their actual completion time before any suppression.

For a retained falsy checked_at to remain after that process, its contributing course/stale/envelope sources were all falsy. Setting only the new envelope to None prevents the next dated_results call from filling that unknown value with the new publication time. A known fresh A already has a truthy explicit checked_at, so its value and per-course age are independent of the suppressed envelope. Repeating the merge preserves that invariant: A/new C retain their recorded times; unknown B never inherits the new write time. The helper may normalize different falsy representations during later merges, but they remain unknown; do not claim unchanged file bytes or representation for the successful new write.

Once every retained unknown observation is genuinely replaced by a normal fresh result, none of the merged checked_at values is falsy and the ordinary incoming envelope remains. No sticky unknown flag or special reset operation is needed.

## Cases and limits

- Positive or genuinely checked-empty A persists with its real per-course time. Unknown B's rows, dated URI and other metadata remain available and its observation remains unknown.
- Omitted B stays unchanged apart from existing merge materialization. No B row is fabricated when no B observation exists; PR39's separate missing-course coverage note remains applicable.
- A failed B query with prior good unknown-age data retains that data with existing stale/reason metadata. last_refresh_attempt_at is captured from the original known incoming envelope inside merge, before the copied merged envelope is suppressed. Repeated failure must not invent an observation time.
- Successfully refreshing unknown B, including checked-empty B, replaces its prior rows through existing merge rules and allows a known envelope again if no other unknowns remain. Cold snapshots and independent date/round keys retain current behavior.
- Truthy malformed/non-string/naive checked_at values already prevent envelope fallback and remain unknown. Leave that behavior untouched; no new normalization or schema policy is required.
- Future timestamps and known newer ordering remain governed by PR38 and the unchanged merge. Suppression occurs afterward and must not alter which record wins. Matched extreme-time conversion overflow still follows the existing fail-closed save path.
- Cancellation, closing and whole-scan failure never reach this successful-save adapter. Live UI/raw BOOK context and grouping/time filtering remain unchanged.

The deliberate presentation tradeoff is that a mixed saved snapshot uses the existing "saved earlier"/unknown envelope header even though A's course-specific age is known. B continues to display an unavailable snapshot/check time. This is conservative presentation using an existing nullable contract; the patch must not claim an accurate snapshot publication age while its envelope is suppressed. Ordinary empty integrated courses still have no separate age card, an existing UI limit.

## Consumer boundary

The desktop validator permits null generated_at; cache_age_label already maps it to "saved earlier". Desktop card observation helpers and the archived raw/runtime per-course consumers resolve explicit course time before envelope fallback. The archived raw validator also does not require a generated_at timestamp. Those source contracts are compatible with a mixed local snapshot containing known A and unknown B.

The strict production index builder is different: scripts/build_cache_index.py requires a string aware generated_at, and complete published course coverage. A null-envelope local snapshot is **not a newly approved published-cache format**. This remains safe within the stated scope because the publisher invokes make_snapshot, not make_live_snapshot; the desktop's local cache path and best-effort live save do not publish data. Do not loosen the index builder or change shared-download replacement. Canonical desktop/mobile/runtime/release integration remains unresolved.

## Required regression evidence

Preserve the existing failing baseline and transparently replace the two deliberate unknown-save-refusal oracles with the newly authorized durability contract. Keep their row/age honesty assertions, add explicit A durability rather than weakening checks, and retain unknown B data after an independent reload/restart. Cover all existing falsy time variants and truthy malformed controls, repeat A/C subset saves, unknown-B provider-error fallback with correct attempt time, later B checked-empty recovery, and valid/future/known mixed observations. Verify the header's conservative unknown wording and A's own known age separately.

Retain cancellation, independent keys, raw payload/BOOK arguments, schema validation, generic shared replacement, overflow and actual write-failure behavior. Final aggregate and exact-head CI belong to the implementation task; none were run for this review. Historical Windows cache_close and native-device/provider/booking/delivery limits remain unchanged. No denied action or uncertain outcome occurred in this design review.
