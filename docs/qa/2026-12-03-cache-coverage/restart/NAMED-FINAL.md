# Final primary restart regression and named-notice review

**Final result: 130/130 assertions passed across four cases and eight processes**, with zero execution/callback errors. The exact same frozen harness and assertion names pass on PR38, the intermediate count-only coverage patch, and the final named-course coverage patch. Those three independent executions remain separate; this does not convert the primary hypothesis into a reproduced bug.

Unknown B still survives normal close and a separate offline application process with its dated saved row and unavailable-age label. Fresh A still does not persist when B has no usable time, preserving the known conservative-save limitation. Known-age and truthy malformed-age controls still permit A persistence, while cancellation preserves prior bytes. All dated URL, captured date/round/group/time and accessibility assertions pass without executing BOOK.

## Final source and integrity

- Harness SHA256 remains `19e3766fb6346327166c480a5b28a48f95b547738fd52ecbb117b2a4b4adbdff`.
- Base is PR38 `76fc9fa666e50c76e2f1c14b3318de6f896b2090`.
- Final `app/qt_golfhub_app.py` SHA256: `8d5b49cc8bf654b8648183dc09e5cf3f4cdf3c820beeac239de6e591ee2a3222`.
- Every child source hash is unchanged before/after and matches final source at audit. Raw result/summary equality, assertion names, cache key sets and the writer-pre-close/reader-start byte comparison all pass. Final outcome dictionaries match both earlier runs.
- Final boundary counts remain 12 intercepted offline cache reads and four synthetic writer provider calls. No guarded external call, browser/BOOK/assist path or unexpected dialog was invoked.
- `named-final-artifacts.zip` stores all 53 final raw files; every decompressed member matches its source bytes, verified in `named-final-compact-archive.json`. Baseline and intermediate raw directories/archives remain unchanged.

## Independent final code review

No correctness or scope blocker found in the final app diff, retained as `named-final-reviewed-app.diff`. The change remains confined to cache coverage presentation: 57 added and 13 removed lines in one app file. It does not change snapshot persistence, timestamps, providers, network calls, raw rows, or booking logic.

The former missing-count helper now returns a sorted tuple of names from the submitted selected non-direct courses absent from the raw snapshot. Counts derive from that tuple. This preserves the original coverage rule and removes ambiguity about which selected courses lack cached data. Duplicate course names are naturally deduplicated by the selection set. Direct-provider exclusion remains identical to the existing official-link fallback predicate.

The names travel as separate presentation metadata, never as fabricated raw result entries. Single-date and per-day notices join the exact missing names in wrapped labels. Batch prepared records retain the tuple, and each lazy builder captures its own immutable tuple along with its existing date/results/context. A later control change or another date's expansion cannot substitute a different set of missing names. Fully missing dates retain the pre-existing unavailable-date path; live/default direct render callers receive an empty tuple and keep their previous behavior. Existing checked-empty, provider-error and calendar-availability results remain covered observations rather than missing names.

The final CRLF-aware `git -c core.whitespace=cr-at-eol diff --check -- app` passes. The earlier raw CRLF warning and successful repository-compatible check remain recorded in `whitespace-checks.json`; no source normalization was applied by this agent.

This primary restart harness does not exercise the new missing-name notices, because both A and B are present in its seeded snapshots. The root's stronger alternate UI probe and focused tests establish that presentation behavior; their intermediate failures and final aggregate results belong to their separate reports. This review makes no claim that those root-owned checks passed.

## Scope and history

The real main/event loop/widgets/workers/callbacks/rendering/persistence/normal close and independent process restart remain real. Synthetic provider/cache boundaries, the booking-date/show-driver hooks, expected-time harness metadata, and guarded external/dialog entry points remain exactly as documented in the initial report. No native Windows/Android, live provider/booking/browser/notification, production or remote CI claim is made. Historical Windows cache_close and canonical-source gaps remain unresolved.

All three primary runs passed; none had a process/callback error or required a harness change. The initial and intermediate reports remain retained. This final run was justified by the named-course source revision. No blocker or uncertain operation remains, and no application/test/workflow edits were made by this agent.
