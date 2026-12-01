# December 1 live subset-save design assessment

**A narrow live-save adapter is justified for the already reproduced subset-loss defect, but the exact helper must not be advertised as preserving every unknown/future-time case without an explicit boundary decision.** Use the existing merge algorithm only in the completed, noncancelled live-save path. Keep current-attempt live rendering, shared downloads, general saves, validation and PR36 observation presentation unchanged.

This is read-only source/design review of exact PR36 `305523bffe8d92cb74258269757b8c59e48fc091` in `/workspace/golfhub-20261130`. No runtime/test or worker execution occurred. Prior November 27–30 source/evidence is continuity, not newly discovered or rerun evidence. The historical subset loss is already reproduced; current scope is compatible reuse, not a new competing merge algorithm.

## Minimum call boundary

`GolfHub.scan_finished` (1694 onward) returns before persistence when closing or cancelled. Only its existing `try` around `save_local_snapshot(make_snapshot(...))` needs a live-specific adapter: construct the incoming snapshot from the submitted context and actual worker results; load the validated previous snapshot for that exact date/round; apply the preserved merge; save through the unchanged atomic writer. Validate incoming/merged raw snapshots with the current desktop validator if the adapter accepts arbitrary payloads. Do not call the archived validator or substitute the public-search DTO.

Keep `self.last_results = results`, `render_results(results, "Live results - updated now")` and the current live error display unchanged. The disk copy may retain previous good rows with stale metadata, but the immediate live UI should still describe the actual latest attempt. Rerendering merged rows as newly obtained live data would be misleading and would change existing BOOK/context tests.

PR35 string identities make the current desktop's validated records suitable for the helper's name index. PR19 missing/null row lists and nested row-object checks remain unchanged; PR30 persistence OSError recovery and PR34 unknown-age acceptance remain required. PR36 renders old/check/snapshot/unknown/future metadata on later saved-cache reads without modifying raw results.

## What the actual producer emits

`ScanWorker.run` (144–174) submits one future per selected site. Each successful future's result is kept under that site; each exception becomes a result containing a nonempty normalized `error`, empty decorated rows and the configured string name. The ordered list contains a result for each selected site unless cancellation interrupts iteration or an outer orchestration error emits `failed`. Cancellation returns from `scan_finished` before saving; an outer failure does not enter that save slot.

There is no per-course circuit breaker/skip result in the inspected PR36 desktop source. The archived service `checker_gate` implements a whole-scan lease/cooldown; `push_worker.main` returns before `check_availability` when it cannot acquire the lease. It does not emit a fabricated successful-empty per-course observation. No worker was run during this trace. Do not invent a `circuit_skipped` boolean schema to satisfy a synthetic test.

For defensive omission tests, represent an unobserved course as absent from incoming results. Existing merge retains its prior record/time. A failed or explicitly unavailable attempt must retain the existing truthy `error` representation, not a successful empty list with `error=None`. When there is no prior record, that error remains unavailable; the merge must not manufacture prior times.

`fetch_site_result` returns an actual `not_configured=True`, `error=None`, empty result for unsupported rounds, but `selected_sites` filters the configured round eligibility before normal UI submission. The current UI's treatment of such unsupported/missing records is not a new circuit-breaker contract. Do not silently expand this repair into hidden/empty-card coverage.

The core retains the full decorated row list; group/time preferences affect summary fields, not the persisted decorated rows. This matters: a live request for four players in the morning must not lead the adapter to delete other rows solely because of current UI filters.

## Preserved merge behavior

Exact archived `merge_snapshots` (69–87), SHA256 member `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`:

- Resets across different date/round keys; integer/string round equivalence follows its existing string comparison.
- Carries previous unqueried names and their `checked_at`, falling back originally through `stale_since` and the previous envelope.
- Replaces a successfully checked-empty course when the incoming observation is not older than the prior known timestamp. Empty is an explicit valid observation, not omission.
- On a truthy incoming error with prior non-error data, preserves previous rows/URL/weather/time and sets `stale=True`, `stale_reason`, and `last_refresh_attempt_at` from the incoming envelope.
- Prefers an existing known newer timestamp to older/unknown incoming data. Recovery replaces prior stale data when the incoming observation wins.

Date/round keys, row source URLs, submitted player/time context, cancellation, input immutability and prior metadata all need regression/real-offline checks. A whole-file fallback save after a merge error would reintroduce the exact defect; do not add one.

## Two timestamp decisions that must be explicit

### Unknown age can be re-dated by a later read

Source value flow reveals a specific gap in literal reuse. Suppose old B has no truthy `checked_at`, `stale_since` or `generated_at`. `dated_results(previous)` stores `checked_at=None` (or another falsy old value). Merge retains B but returns the **new** incoming envelope timestamp. On the next PR36 cache render, `snapshot_results` again applies `dated_results`: B's falsy timestamp falls back to the new envelope. Its old unknown age now looks newly updated.

This affects both unqueried retained courses and prior-good error fallback when their age is unknown. Truthy malformed timestamps do not have this problem: they remain truthy, parse as unknown and do not fall back. The November 28 tests cover unknown incoming timestamps against known prior data; that is different from retaining an unknown-age previous course under a new envelope.

Do not silently write an invented truthy timestamp sentinel or erase the new envelope timestamp while claiming exact contract reuse. Either choice changes metadata semantics and needs explicit review. The safest bounded fallback without a metadata policy change is to decline the live save when a carried record's unknown age would become the incoming envelope time, leaving previous disk bytes intact and still showing the actual current live results. This sacrifices caching the new A in that edge case and must be disclosed/tested. If the required acceptance is that A must still be persisted while B remains unknown, a representation decision is required before implementation; source review cannot honestly label an unmodified helper sufficient.

### Future prior timestamps are preferred by the existing helper

A valid future prior `checked_at` compares newer than a current successful/empty incoming result, so literal merge retains the prior B. PR36 truthfully labels its time as future; it does not repair merge ordering. Consequently, “a queried checked-empty result always replaces B” is too broad for the exact contract. It holds for genuinely older/comparable prior observations, including successful-empty replacement with ordinary previous data.

Choose and document either retention of this existing newer-observation rule (with explicit future-time tests/limitation) or a narrowly reviewed adjustment for invalid-future ordering. Do not quietly introduce a new cutoff or claim unconditional replacement while keeping the comparison unchanged.

Extreme aware timestamps can raise OverflowError during the helper's UTC conversion. Keeping the existing outer best-effort save handling leaves previous bytes intact; again, never replace the whole file as a fallback. PR36's display guard does not automatically protect merge comparisons.

These are source-traced edge cases requiring parent-owned controlled confirmation, not claims of production incidence or completed tests.

## Write coordination

For the normal single-app UI path, no new global lock is justified by source inspection alone:

- Refresh Live is enabled only when both cache and scan owners are absent.
- Find is disabled during active live work. Re-enabling it at the start of `scan_finished` does not run queued user clicks inside that synchronous slot; load/merge/save completes before the event loop handles another click.
- CacheWorker emits `finished` only after its executor context has completed, so its download saves are complete before cache-miss live fallback starts.
- Queued-cache/context guards and normal ownership cleanup remain intact. Different dates use distinct file paths.

Confirm the supported transition order with the bounded existing UI harness. This is not proof of safety for multiple separate app processes, arbitrary direct method calls, duplicate-date callers or external writers. The generic writer still uses a fixed sibling `.tmp` path; do not claim new inter-process atomic transaction semantics or change all callers as part of this adapter.

## Acceptance matrix and scope

Parent-owned tests should distinguish: A-only success retaining B; selected B positive then selected B checked-empty; explicit B error with and without prior good data; B omitted; repeated failure/recovery; other date/9–18-hole files; cancelled and outer-failed scans; cold cache; prior known, unknown, malformed, future and overflow ages; save failure; pending filter edits followed by offline Find and dated BOOK handoff. Keep current prior regressions intact.

For an omitted course with no prior record, the adapter cannot create knowledge. The current no-card/zero-summary coverage gap remains outside this repair. Direct links remain links, calendar status remains its existing representation, and weather/booking destinations are copied rather than reinterpreted. Idle observation-age refresh and native/source reconciliation remain open.

Recommended implementation scope is therefore the live-save adapter plus preserved pure merge function and narrow regressions, after choosing the unknown/future edge behavior above. There is no general canonical-source approval block; the meaningful unresolved decision is how to preserve unknown observation provenance without pretending the current helper already does so.

Only local source/ZIP bytes and prior evidence were read; only this scratch directory was written. No source/test edits, runtime/tests, remote/provider/browser/booking/notification actions or denied-route retries occurred. No action was denied or left uncertain. Historical Windows cache_close, installed Windows/Android, live availability, native notification delivery and canonical release integration remain unresolved.
