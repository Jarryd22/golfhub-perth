# November 29 independent reconciliation assessment

**Recommended priority: reproduce and, if confirmed, reuse the preserved string course-identity guard at the desktop cache boundary.** This is a specific consumer/validation gap, narrower than merging saved snapshots or transplanting a schema module. It does not require establishing a new expiry policy or declaring PR34 the canonical installed app. The parent is performing the actual reproduction; this review executes no runtime tests.

The missing historical desktop implementation is a provenance limitation, not an automatic prohibition on a deliberately scoped draft adaptation onto PR34. A copied competing merge algorithm would still be inappropriate. Reusing one already preserved validation rule to satisfy the current desktop consumer's actual input requirement is different: its exact failure path is visible, and the existing desktop compatibility contract can be retained around it.

## Evidence reviewed

Local QA head `/workspace/golfhub-20261128` is `35b35d797c24d37174f272870209f4efbbdd5eac`; runtime remains PR34 `0966d186d70a70313697293174010ebb58eff789`. November 27 records ten real-entrypoint journeys (102/117 assertions passing) with the existing subset-loss/age-presentation failures. November 28 records 27 passing pure-helper diagnostic methods and four desktop cases (82/86 assertions passing), with the four failures limited to carried-course observation-age visibility. These counts are historical evidence, not reruns today. The November 28 diagnostic contract matrix records missing/null identity acceptance as a desktop/bundle disagreement; it does not establish that such identities are valid supported product input.

Inspected source remains unchanged: Qt SHA256 `bbf50a775cfbfbe8e126fac8b0fd958545d7455567fc76d72e9aac5ff0cc7403`; shared cache SHA256 `ca42e9054d611e8368556328266479b320baf96217c8a69d5997a198a448885d`. The exact bundled `app/cache_schema.py`, already behavior-tested by the parent on November 28, is SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`. No bundle worker/module was imported or executed by this reviewer.

## Credible identity failure chain

1. Desktop `app/shared_cache.py:63` validates the envelope and result/row container shapes, but imposes no type requirement on `site_name`. A result object with `site_name=[]` or `{}` therefore passes.
2. `load_local_snapshot` returns that accepted payload. `GolfHub.show_initial_cache` (`qt_golfhub_app.py:1453`) calls `render_snapshot` before starting the deferred 100-ms shared-refresh timer.
3. `render_snapshot` calls `add_direct_results` (`1620`), which evaluates `result.get("site_name") in selected`, where selected is a dictionary keyed by configured string course names. A list or dictionary is unhashable, so Python raises TypeError. The startup method cannot reach its subsequent timer start on that path. Actual Qt callback impact remains the parent's reproduction task.
4. `fetch_shared_snapshot` validates and then saves the response before returning it to the UI. Because validation currently accepts this identity, a malformed shared response can replace a usable local snapshot before the same rendering membership check fails. This makes preservation of valid offline bytes part of the relevant regression, not only exception suppression.

This is not the existing subset merge algorithm, an expiry decision or the historical Windows cache_close problem. Nor is it the previously fixed malformed-row object case: PR19 guards result objects and row objects, but leaves the identity value unconstrained.

## Minimum compatible repair, if reproduced

Reuse only the existing bundled requirement that each course result has a string `site_name`, inside desktop `validate_snapshot`, after/beside the existing result-object check. Reject the entire malformed snapshot with ValueError, using the existing fetch/load fallback path. Do not coerce the identity to text, silently discard bad records, replace the validator, or change the snapshot schema version.

The identity cases need separate claims:

| Identity | Current desktop consequence from source | Proposed guard consequence |
| --- | --- | --- |
| JSON list/dictionary | Unhashable membership; credible startup/render exception | Rejected before persistence or rendering |
| Missing/null | Hashable None; silently omitted from selected-course rendering | Rejected as an unusable identity |
| Integer/float/boolean | Hashable; normally silently omitted because configured identities are strings | Rejected as an unusable identity |
| Valid known string | Existing selected-course behavior | Unchanged |
| Empty or unknown string | Accepted by the preserved bundle guard; may have no selected match | Keep accepted; no new nonblank/catalog-membership policy in this repair |

The missing/null/numeric behavior change is intentional stricter identity validation and must be reported. It should not be described as a reproduced crash unless the case actually crashes. These types do not identify any configured course. The existing PR19 compatibility test `test_valid_empty_error_direct_calendar_and_optional_rows_are_preserved` uses string names throughout, including optional absent/null row lists. A bounded AST scan of current repository test dictionary literals found no non-string `site_name` fixture establishing a compatibility promise. This is not a claim to exhaustive dynamic fixture analysis.

Preserve desktop acceptance of missing/null row collections, rejection of malformed nested row objects, empty snapshots, provider-error/direct/calendar records, raw observation metadata and dated booking URIs. Preserve PR30 valid-download survival on persistence OSError and PR34 unknown-age recovery. No timestamp parsing, freshness threshold, cache merging, UI summary, provider, booking or notification code needs to change for this candidate.

The November 28 archived diagnostic matrix explicitly expects missing/null identities to be accepted by the old desktop. Preserve that historical runner/results byte-for-byte. A new verification matrix can document the intentional changed result; it must not rewrite the old evidence or call the old mismatch assertion a product contract that forces continued acceptance.

## Focused tests to request after reproduction

- Invalid JSON identity families at the validator/load/download boundaries, including a bad record among otherwise valid records. Require whole-snapshot rejection rather than partial success.
- Actual isolated saved-file startup with list/dictionary identities: callback errors captured, saved-cache failure handled, and the normal deferred refresh remains reachable. Check the actual timer/callback lifecycle without relaxed timing or fake success signals.
- Malformed shared response over a pre-existing valid saved file: fetch returns unavailable, original bytes remain intact, and UI can reuse the valid saved snapshot. No external provider or network activity is needed.
- Explicit controls for missing/null/numeric identities versus valid, empty and unknown strings; retain all prior row-shape and metadata controls unchanged.
- Recheck the publisher prior-snapshot reader that imports this validator, plus the established startup/cache-shape suites. Do not add direct-render hardening or generic persistence changes unless a separate observed path warrants them.

There is no duplicate identity repair visible in the reviewed current PR34 source/tests. Prior source audits establish absence of merge/age UI integration across inspected draft refs; current repository/draft identity confirmation remains the parent's audit responsibility. This review alone does not claim every current remote branch was freshly read.

## Alternative first integration step, if identity does not justify work

A display-only adaptation is also technically possible without choosing expiry: reuse the bundle's `dated_results` timestamp precedence and aware `timestamp` parser on copies at `render_snapshot` and `render_snapshot_batch`, then show factual per-course observation age/unknown time and explicit existing stale/failed-refresh flags in ResultCard. Keep rows/counts, bytes on disk, save behavior, live results, booking URLs and refresh scheduling unchanged. Do not introduce a 15-minute visibility or booking cutoff. The existing November 28 oracle already accepts factual `last checked` or `2 hours` text, so that narrow presentation change can be tested without weakening it.

This would be a partial consumer integration of existing observation semantics, not a new merge implementation and not a fix for subset loss or missing coverage. It should not be bundled opportunistically with the narrower identity guard. A standalone label does not solve observations for courses that have no displayed card, nor does it redefine exact fresh coverage.

## Why not a merge-only save hook today

The existing helper's verified algorithm can eventually be reused; unavailable historical code is not an absolute veto. Its desktop integration is nevertheless larger than a one-line save replacement:

- A returned merged envelope carries old course observations under a new publication timestamp; age presentation must work before claiming the persisted result is truthful.
- The helper indexes by string course identity. Current desktop acceptance of nameless/unhashable identities must be reconciled, not allowed to turn a cache save into an exception.
- The bundled error fallback preserves prior good rows/weather and clears the immediate error by copying the prior record; explicit stale/attempt information must remain visible. A current-provider failure must not silently become newly checked availability.
- `save_local_snapshot` is a shared primitive used by downloads and direct callers. Globally changing it to read/merge/write would also change authoritative shared downloads and introduce coordination concerns with cache/live writers. A future live-specific adapter needs scoped call sites and a deliberate same-file write test; source inspection does not prove an existing race incidence.
- Keep cancellation, date/round isolation, older-observation preference, optional-row validation, failed persistence and dated booking handoffs intact. The prior regression harnesses are useful acceptance evidence but not a completed adapter implementation.

No new merge algorithm, public-response-to-desktop conversion, wholesale module transplant or source-stack reconciliation is recommended within the identity repair.

## Scope and remaining limits

Only source/known local evidence was read and this scratch findings directory written. No application/test edits, runtime tests, remote operations, services, providers, browser/booking actions or notifications occurred. One bounded source search used two mistaken test filenames and returned filesystem ENOENT (exit 2); `rg --files` identified their actual names. That was a lookup mistake, not a permission denial or application failure.

No action was denied or left uncertain. Historical Windows/native behavior, actual producer incidence of malformed identities, the unavailable historical desktop integration/tests and canonical installed-source selection remain unresolved. None automatically prevents the specifically authorized, reproduced, low-risk cache-boundary repair in a draft. The parent must still confirm the controlled before/after failure and final regression/CI outcomes before publication.
