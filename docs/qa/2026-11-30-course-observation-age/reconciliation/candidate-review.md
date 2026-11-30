# Draft observation adapter review — November 30

**No substantive blocker found in the draft pure adapter.** Review target: `/workspace/scratch/golfhub-20261130-observation-age/cache_observations.py`, SHA256 `5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e`. This is static review only; Qt integration is pending, and no runtime/test execution occurred in this review.

## Preserved behavior and boundary correctness

AST comparison with `.github/alerts-runtime.zip` member `app/cache_schema.py` (SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`) confirms both `timestamp` and `dated_results` are structurally identical, excluding source-location attributes. The ZIP was read as bytes, not imported or executed.

- `snapshot_results` creates new top-level result dictionaries and overwrites `_cache_observation_kind` from original timestamp provenance. An input's spoofed private kind cannot make an envelope fallback appear to be an explicit course check. Rows and other nested values remain shared references, which is appropriate for this read-only display adapter; the Qt caller must not mutate them.
- Truthy `checked_at`, then truthy `stale_since`, then envelope `generated_at` retains the existing precedence. A truthy malformed course value produces unknown check time rather than silently falling back to a fresh publication. Falsy values retain the verified fallback behavior.
- `timestamp` returns None for invalid, non-string or naive timestamp values. The formatter separately catches conversion OverflowError, preserving the exact parser while keeping extreme aware values from aborting presentation.
- Future timestamps take a separate factual message before elapsed-age formatting. No future value is clamped to a fresh zero-age label, and no expiry threshold is introduced.
- Explicit course values use `Last checked`; envelope fallbacks use `Snapshot updated`. Unknown/future text likewise distinguishes Check from Snapshot. No raw timestamp or provider error text is echoed into a rich-text label.
- Direct-booking records and records without a recognized private annotation receive no label. No official-link card is described as verified tee-time availability by this helper.
- `stale` adds the generic `Saved result` prefix. This conveys retained data without inventing a particular failure reason or claiming that a failed check was successful. Existing error warnings can remain authoritative beside the time line.

The optional `now` argument must be aware when supplied by tests/callers; the production default is aware UTC. Supporting arbitrary naive injected clocks is outside this adapter's current contract and is not a product blocker.

## Qt integration checks still required

The proposed integration is restricted to importing the wrapper/formatter, decorating saved single/batch result copies, and adding a wrapped QLabel below the existing ResultCard metadata using existing Muted/Warning styling. Before accepting it, verify that:

1. Single and lazy multi-date cached cards display the correct own-course line after pending controls change. Preserve the existing four carried-B age oracles.
2. Existing live results are not accidentally annotated, direct links are excluded, and malformed/unknown/future labels remain readable without changes to row counts or card eligibility.
3. Original payload dictionaries, raw snapshot bytes, row URLs and submitted BOOK context are unchanged. The private annotation must not reach persistence.
4. Existing error text remains present; no duplicated or contradictory claim of successful current availability is added for stale/error combinations.
5. A stale record with unknown time still displays both Saved result and unknown time. A future snapshot uses Snapshot wording, not Last checked.

The existing original PR35 harness result (82/86 assertions passing, four known age failures) is parent-provided baseline evidence, not a run performed by this reviewer. New pure/Qt regressions and actual offscreen visual checks remain pending here.

## Precise limits

Age is calculated when the card is built. This introduces no idle refresh timer; an already visible label may age while the app remains idle. Record that limitation rather than claiming continuously current freshness.

Integrated courses without an existing ResultCard receive no new label. Checked-empty and missing-course coverage remain existing gaps; no new empty cards or freshness-qualified counters are part of this change. Snapshot saving is unchanged, so selecting A can still overwrite unqueried B in the offline file. The subset-preservation backlog must remain open.

No application/test source was edited, no module was executed, and no remote/provider/browser/booking/notification action occurred. Only this scratch review file was written. No denial or uncertain action occurred. Historical Windows cache_close, canonical/native-source reconciliation and device/delivery limitations remain unresolved.
