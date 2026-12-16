# Weather-stack QA continuity

16 December: [pipeline evidence](qa/2026-12-16-partial-forecast/REPORT.md). Main36/42 and PR8 36/42 fail different assertions; narrow policy repair42/42, aggregate99/99. Three sixteen-day fixtures cover missing final high/low/all metrics, genuine0°C,15 valid neighbouring days, all41 locations,56 snapshots,2,072 rows, timestamp/scope integrity and local publication copy. No native/live/remote publication validation. Initial harness failures retained.

The full desktop cumulative checklist remains preserved on local QA branch `qa/local-verification-20261216`, based on Dec15 `b7d21cf2e7f9928e3406654ec1ca0b29166dd858`. This separate weather-stack repair does not combine desktop source or its draft stack. Historical Windows cache_close/native integration remains open.
