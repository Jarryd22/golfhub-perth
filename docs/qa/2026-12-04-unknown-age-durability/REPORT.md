# 4 December 2026 — preserve fresh results beside unknown-age history

A successful desktop partial refresh could show a fresh A result while silently declining the entire local save because carried B had no observation time. After normal close and an independent offline startup, A reverted to its older row or disappeared. A genuinely checked-empty A could also revert to an older bookable row. This is the **known fresh-subset durability limitation**, now reproduced and addressed under today's explicit priority; it is not yesterday's disproved B-loss hypothesis or PR39's missing-coverage wording repair.

Comparison baseline: exact PR39 `ee36f4413338b01c43fc357c00f77c37422c027d`. Initial frozen proof: two cases/four real-main processes, **64/66 assertions**, with A's disk and restart durability assertions failing only beside unknown B. The known-age control and B's honest unknown-age retention passed. The definitive frozen ten-case probe improves **303/341 → 341/341**, with no execution or callback errors.

## Minimal local policy change

`make_live_snapshot` still validates the input, applies PR38's desktop clock policy and invokes the unchanged verified merge. That merge has already materialized each known course time into `checked_at`. When any retained course still has a falsy time, set the **local merged envelope** `generated_at` to null instead of raising and discarding the whole save. Known A retains its real completion time; unknown B cannot inherit a new write time on reload or a later partial merge. Once all retained unknown observations are actually refreshed, a normal dated envelope is possible again.

The UI's existing mixed-snapshot header is conservatively “SAVED EARLIER”; A's card still says “Last checked …”, while B's card says “Snapshot time unavailable”. There is no fabricated age, empty observation, or coverage for missing courses. Successful empty, failure fallback, omission and cancellation remain distinct. The nullable local timestamp is already accepted by desktop validation; no schema, global merge, timestamp parser, shared-download replacement, UI or provider rewrite is introduced.

This policy is **local desktop only**. The production index builder requires an aware string `generated_at`; publishers use `make_snapshot`, not `make_live_snapshot`. Production/index contracts, archive and all workflows remain unchanged. Truthy malformed/naive times retain existing unknown-age handling; future/overflow comparison safeguards remain unchanged.

## Verification and provenance

| Check | PR39 baseline | Final repair |
| --- | --- | --- |
| Frozen real main, ten cases/twenty processes |303/341|341/341|
| New pure persistence suite, ten methods |4 pass /6 affected methods,14 guard errors|10/10|
| Strengthened existing subset suite |23 pass /1 affected method,6 guard errors|24/24|
| Strengthened startup suite |31 pass /1 missing-A error|32/32|
| Offline Qt smoke |Not rerun on baseline|16/16, zero callback errors|
| Cumulative aggregate |Prior report inspected|448/448 (259 desktop + 152 cache/integrity + 37 additional), 28 processes|

The actual-main cases cover B-only history with A absent, same unaged A+B history, mixed explicit-known A/unknown B, genuinely checked-empty A, actual simulated shared-download origin, known-age and truthy-malformed B controls, omitted A, successful A plus failed B, and cancellation. The shared-origin case substitutes **only the HTTP response** with BytesIO JSON: actual `fetch_shared_snapshot`, validation and disk saving run before live A. No target local file is preseeded for that case. Readers start as separate processes with all downloads offline after a normally accepted writer close. Independent date/round files, raw rows/dated URLs, player/time context and pending control edits remain protected. The same frozen harness and assertion names/order are used before/after.

Per full run: 40 cache-boundary calls (one simulated shared success, 39 offline failures),11 synthetic provider calls, zero guarded external calls. No BOOK/browser/hold or notification is executed in these new main probes. Pure tests use real isolated files and verify repeated save/load, unknown-B failure attempt metadata, eventual refresh of unknown history, malformed/known controls, key isolation, validation rejection and unchanged generic/download behavior. The smoke test intercepts one browser handoff; its 16 checks also cover first launch, course-name search, 9/18-hole context, group/time filtering, nonconsecutive dates, empty/error/offline states, corrected time range and three window sizes. No distinct calculator entry point was found in app/scripts/tests; no calculator feature or test is invented.

Source inspection and controlled Linux source/widget/application checks are distinct from installed-device evidence. Screenshots confirm A's new 9:00 row, B's old 8:00 unknown-age row, and A's genuine empty result after restart. Existing date punctuation is unchanged. No screen-reader, native focus/scaling/resume or performance claim is made.

Evidence: [actual-main findings](entrypoint/REPORT.md), [before/after counts](entrypoint/counts.json), [complete raw text/harness archive](entrypoint/raw-text-evidence.zip), [archive/image hashes](entrypoint/archive-manifest.json), [new regression provenance](new-regressions/REPORT.md), [final aggregate](validation/final-aggregate.json), [aggregate logs](validation/final-aggregate-logs.zip), [smoke report](validation/smoke-report.json), [source review](source-review/REVIEW.md), [consumer/design review](design/RECOMMENDATION.md), and [repository/updater audit](context/context-audit.json), and [independent final review](final-review/REPORT.md). All original images and complete per-run archives remain in the authorized workspace; representative images are published below.

![Before: old A returned after restart](entrypoint/baseline-fresh-a.png)
![After: fresh A retained with its own age](entrypoint/repaired-fresh-a.png)
![After: retained B remains explicitly unknown-age](entrypoint/repaired-unknown-b.png)

Final app source SHA256: `def5f584ac488c9bfac06509502692d301ee36d91b21db59307e1e3cc71eb483`. Frozen main harness SHA256: `b2db6543cb4d61d7647988a0dd2cec2d096c5cf445138891006a540cff90ad35`. New pure test SHA256: `f45e72870cdb5eb1fa749f31619ea180de56458681c28edf676183812934ea66`.

Exact final aggregate command: `/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261204-local/run-aggregate.py --root /workspace/golfhub-20261204 --output /workspace/scratch/golfhub-20261204-local/reviewed-final-aggregate`. The [runner](validation/run-aggregate.py) enumerates each isolated module command, socket/browser guards and 60-second bound. The main harness uses `--root <baseline-or-repair> --output <directory>` with the same interpreter and frozen script; its exact child commands, temporary paths, hooks and normal-close boundaries are retained in the archive. The [existing-regression archive](validation/existing-regression-evidence.zip) contains both strengthened frozen files, commands and logs. The [smoke archive](validation/smoke-text-evidence.zip) records the guarded execution of `scripts/qa_desktop_smoke.py --output <isolated-directory>`, output and stderr.

## Failures and refinements retained

The initial two-case proof's two failures and definitive baseline's 38 assertion failures remain. Before adjusting obsolete refusal oracles, the original 24-method subset suite had six subtest assertion failures and the 32-method startup suite had one failure on the patch: both had deliberately required the old refusal behavior. Those two methods now require fresh-A persistence, retained unknown B and honest labels; all other existing functions in those files are AST-identical. Their unchanged strengthened versions produce the baseline errors shown above and pass on the repair. Invalid-data guards, timeouts, cancellation and other safety assertions were not relaxed.

The new ten-method suite's first run and final refinement are retained. Review added an explicit null-envelope assertion and made unrelated date/round fixtures' URLs internally consistent; no production code changed. The first 448-test aggregate is labelled intermediate; a final aggregate reran after this test-only strengthening. The smoke stderr retains existing Qt stylesheet `cursor` and offscreen `propagateSizeHints` warnings; its report has zero callback errors and passed status. An initial guessed test filename read returned file-not-found; inventory identified the correct file. There were no new denied or uncertain actions.

Historical Windows `cache_close` remains unresolved: code `9ed31ad463e00637732162e0592442ae3f66668a`, [run 39524383636](https://github.com/Jarryd22/golfhub-perth/actions/runs/39524383636), job 118975503438, 76 passed/one 30-second timeout. Later green CI/Linux checks do not prove a repair. See the [historical follow-up](../2026-10-21-midnight/ci-followup/REPORT.md). This change fixes a deterministic local-save refusal, not that Windows lifecycle diagnosis.

## Current state, publication and limits

Fresh read-only audit: main remains `25de15b65af6f9dcad4a4d13788fb87ab976df31`, 44 branches/42 non-data refs, 37 drafts #3–39, zero open non-PR issues. All 41 prior source heads and 36 prior drafts are unchanged; no competing durability repair. Both updater repositories remain README-only with unchanged heads and designated releases Windows 5.1.17/Android 0.1.19 (not list-first Android 0.1.8). These are metadata observations, not updater or installed-device tests. The hourly watcher owns current Quick18/forecast monitoring; it was not duplicated.

Original dirty checkout (14 protected files, exact head/status) and seven prior clean worktrees remain preserved. The isolated repair branch is `fix/desktop-unknown-age-persistence-20261204`, based on exact PR39. All five workflow files remain byte-identical; the repair branch permits only normal desktop push/PR and cache PR checks, with no production side effect. Exact remote head, all-event CI attempts and checkout/merge-tree verification will be recorded on the draft after publication without adding a new untested evidence commit.

Not tested: installed Windows/Android, real providers/weather/booking availability, browser associations, live bookings/holds, notification delivery, updater assets, native accessibility/resume/scaling or performance. Native scheduling, abrupt process termination, actual disk failure, multi-process coordination, observed no-card/idle age and canonical source/release integration remain separate. Generic shared replacement is deliberately unchanged. No merge, deploy, release, production/manual dispatch, security/credential change, spending, third-party contact or denied-route retry occurred.
