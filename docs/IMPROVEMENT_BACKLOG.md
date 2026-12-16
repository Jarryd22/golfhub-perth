# Weather-stack remaining priorities

1. Review this focused partial-forecast policy repair stacked on PR8: missing one day must not discard good neighbouring days. [Reproduction and validation](qa/2026-12-16-partial-forecast/REPORT.md).
2. Canonical integration/release candidate selection remains a separate owner decision. No weather drafts have been deployed by this QA pass; natural public recovery does not establish a deployed fix.
3. Preserve native UI/mobile validation and historical Windows cache_close diagnosis as unresolved. The full cumulative backlog is retained separately on local `qa/local-verification-20261216`; no desktop stack is implicitly integrated here.
