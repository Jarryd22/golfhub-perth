# Independent integrated-code review — November 30

**No substantive blocker found in the integrated display-only repair.** The implementation preserves raw result/BOOK data and limits the new behavior to observation labels on cached ResultCards. Publication/remote CI are outside this review and still belong to the parent.

Reviewed worktree: `/workspace/golfhub-20261130`, branch `fix/desktop-course-observation-age-20261130`, based on exact PR35 `8198afad08f4cf6297c2a143d37484d44387d09f`. The base HEAD does not identify the uncommitted candidate by itself; reviewed candidate hashes are:

| File | SHA256 |
| --- | --- |
| app/qt_golfhub_app.py | c62ca6fe6cfaf409e49c387a456dd2ffb333b167de249ffc22178a79414a8b78 |
| app/cache_observations.py | 5ce443ea9e47900e0aa527ee8570aecd2b16346e13ccbf575d94d70e2538a98e |
| tests/test_startup_cache.py | 0a81ce53b916cbac8abdf3f5683971cf06edefdbfddcd357d44ee235470ac38b |
| tests/test_cache_observation_age.py | 58a1055f736af1622ddf49eb822d4c7a0006f6504e50d6d3b9869acd19506cbf |
| app/shared_cache.py (unchanged PR35) | 550cf1022e2d298a6121d4e37568b00ba0aa87ffb00c2f770ad30ec661f74eb2 |

## Production-code assessment

The reused `timestamp` and `dated_results` functions are AST-identical, excluding location fields, to the previously verified ZIP member `app/cache_schema.py` (SHA256 `8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10`). This comparison read/parsed bytes only; no archive module or worker executed during review.

The adapter preserves truthy timestamp precedence, distinguishes explicit course observations from envelope fallback, refuses to turn malformed/naive timestamps into fresh ages, and reports future time before elapsed-age formatting. Conversion OverflowError is caught at the label boundary. Direct records and unannotated results return no observation claim. Existing `stale` metadata produces a generic Saved result prefix, without inventing a provider failure reason or introducing an age cutoff.

The Qt change keeps observations separate from raw records. Single/batch render methods map the identity of each original result to its annotated display copy. Existing `add_direct_results` retains original integrated-result objects, so those identities stay valid. Newly created direct fallbacks have no mapping. All four ResultCard construction paths use the optional observation argument; raw `self.result`, row data, TeeTimeCard arguments and BOOK handler arguments remain unchanged.

Multi-date preparation retains each mapping in its day record. The lazy section lambda captures the mapping in a default argument alongside that day's results/date/context. Those captured raw records keep their identities alive; the mapping is not accidentally taken from the last iteration or current pending controls. Existing single/live calls that supply no observations preserve their prior presentation.

The additional label uses existing style names, word wrapping and the existing title layout. Generated text consists of fixed wording and computed age, not arbitrary timestamp/provider-error text. Snapshot validation, saves, publication age, provider calls, filtering, counts, card eligibility, booking URLs and worker ownership are unchanged. The scope is compatible consumer integration, not a new merge algorithm or full canonical source integration.

## Test and evidence review

All **44 prior class methods** in `tests/test_startup_cache.py`, including helpers/setup and its **21 original tests**, are AST-identical to the base. Additions are seven test methods and one inspection helper. No original assertions or timing limits were relaxed. The separate pure file supplies 13 additional tests; there are 20 new methods overall.

The new Qt tests inspect actual visible card labels, saved-file bytes, raw result equality and captured lazy BOOK context/dated row URI. The new pure tests use an aware fixed clock for precedence, timezone equivalence, minute/hour formatting, any-future handling, invalid/falsy metadata, spoofed kind replacement, direct links and extreme aware conversion overflow. The optional injected `now` contract is aware datetime; production defaults to aware UTC.

Evidence inspected under `/workspace/scratch/golfhub-20261130-observation-age/`:

- `qt-baseline.log`: 28 methods ran; 22 passed and six methods failed, represented by **20 failure/subtest records**. The failed names are the intended new age-label cases. The seventh new control already passes on baseline. No errors/skips are reported.
- `qt-repaired.log`: **28/28 passed**, zero errors/skips. The baseline 1.545-second and repaired 1.555-second durations are execution records, not performance benchmarks.
- `regressions/repaired-attempt1/summary.json`: **13/13 pure tests passed**, with zero failures/errors/skips, recorded source/test hashes unchanged and exit 0. This is candidate testing, not a claim that an absent module was baseline-tested.
- `main-baseline/summary.json` and `main-repaired/summary.json`: the same probe script SHA256 `8fb12c9859f7cd252de10cf5355257421a4df6401252ec5daf662f669346051d` ran four cases. **82/86 → 86/86 assertions**, with the four previously recorded carried-course age failures resolved. Every case exits 0; no callback/execution errors are recorded. The probe prepares merged raw snapshots before startup; it does not prove desktop saving now merges them.
- `final-aggregate/summary.json`: independently summed **397 methods in 28 processes**, all exits 0, zero failures/errors/skips. The reported grouping 242 desktop + 118 cache + 37 additional sums correctly. The 118-cache entry is a grouped discovery process; 28 processes does not mean only 28 test files. Every regression-file hash listed by the summary matches the current worktree. Qt/observation/shared-cache hashes also match this reviewed candidate.

The historical failures remain meaningful: six focused methods/20 baseline failure records and four actual-main baseline assertions are not erased by the passing candidate. The older November 27 incorrect Morning oracle and historical Windows cache_close failures remain separate earlier evidence, not rerun or resolved here.

I viewed `main-repaired/single9_four_empty/pending-controls-retained-results.png`: Maylands' own 9-hole card visibly shows **Saved result - Last checked 2 hours ago** beneath its metadata, with a readable BOOK button. The pending controls differ from the retained rendered search, as intended by the context test. This screenshot demonstrates Linux offscreen source presentation only; dated URL/context correctness comes from recorded handoff assertions, not from visual inference.

The main journey records 11 navigation-only BOOK handoffs according to its evidence; no real browser, provider booking or hold is inferred. Existing QThread lifecycle tests in the aggregate remain Linux source checks and do not resolve the historical native Windows timeout.

## Explicit limits and deferred work

Observation age is evaluated at card construction; there is no idle relabel timer. Courses without an existing displayed card gain no new label. Missing-course/checked-empty coverage and freshness-qualified counts are not repaired. **Subset loss is unchanged:** an A-only live save can still overwrite unqueried B. The cumulative backlog must retain that separate known defect and its before evidence.

The preserved raw schema, identity and row validation, persistence-error recovery, metadata fallback and BOOK contracts remain intact; this repair does not establish canonical installed-source parity, natural production incidence, native Windows/Android/UI/accessibility behavior, actual weather freshness, notification routing/delivery or release readiness.

This reviewer performed static diff/AST/hash/log review and viewed one existing screenshot. No test/runtime execution, source/test edits, remote actions, services/providers, browser/booking or notification action occurred. Only this scratch review file was written. No denied action or uncertain execution occurred.
