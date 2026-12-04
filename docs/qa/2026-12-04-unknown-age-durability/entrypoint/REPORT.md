# 4 December fresh-result durability across restart

**Confirmed defect:** a successful live A refresh was visible immediately but could be lost on close/restart when retained B had no usable observation time. This includes a genuinely checked-empty A response being replaced by its obsolete saved row. The same frozen real-main harness now passes after the narrow local-save repair while B's saved row remains available and its age remains unknown.

- Minimal reproduction before product edits: **64/66 passed, 2 failed**, two cases/four real application processes.
- Definitive unchanged-source baseline: **303/341 passed, 38 failed**, ten cases/twenty processes.
- Identical definitive harness on repaired source: **341/341 passed, zero failed**, ten cases/twenty processes.
- Every execution completed with **zero execution errors and zero Qt callback errors**. No harness/oracle correction was required. All failures and all raw logs remain preserved.

The 38 failed baseline assertions are related manifestations of the one save-decline behavior, not 38 independent defects. Yesterday's primary probe correctly passed B protection and explicitly recorded A durability as false; today's task targets that recorded A limitation with new durability assertions.

## Before and after by case

| Case | Baseline pass/total | Repaired pass/total |
| --- | --- | --- |
| `b_only` | 28/35 | 35/35 |
| `unaged_ab` | 29/35 | 35/35 |
| `mixed_ab` | 29/35 | 35/35 |
| `empty_a` | 29/34 | 34/34 |
| `shared_unaged_ab` | 30/36 | 36/36 |
| `known_b` | 35/35 | 35/35 |
| `malformed_b` | 35/35 | 35/35 |
| `omitted_a` | 28/28 | 28/28 |
| `mixed_failure` | 30/38 | 38/38 |
| `cancel_a` | 30/30 | 30/30 |

- **B-only prior, A absent:** baseline restart has no A result and reports A missing from cache; repair retains A's new 9am row/current check, with B still unknown-aged.
- **Same unaged A+B snapshot:** baseline restores old 8am A after its successful 9am refresh. Repair stores A's new row and explicit current check while B retains its old row and unavailable age.
- **Known A plus unknown B:** the old known A timestamp no longer causes the entire fresh save to be declined merely because B remains unknown.
- **Checked-empty A:** repair preserves the observed A result with `decorated_rows=[]` and its current check time. Offline Find shows zero times and one observed availability feed, with no obsolete tee row and no missing-course claim.
- **Shared-origin history:** the writer starts without a target date/round file. A single `urlopen` BytesIO fixture feeds the real shared parsing, validation and save path; the downloaded unaged payload is verified on disk before A's live refresh. After normal close, a separate fully offline process retains fresh A and B's original shared-source dated row with unknown age. Higher-level cache loaders/renderers are not stubbed.
- **Known/malformed B controls:** fresh A remains durable; known B keeps its old timestamp, and a truthy malformed B timestamp remains exactly carried and visibly unavailable.
- **Absent omitted A control:** a B-only refresh does not manufacture checked-empty A. A remains absent with named missing-cache guidance after restart.
- **Successful A plus failed B:** current live B remains an explicit error. Persisted A is durable; B's prior good row is retained with stale metadata and an unknown-age warning. Baseline's whole-save decline lost A and the attempted-refresh stale annotation.
- **Cancellation:** all pre-live cache bytes remain unchanged and old A/B survive restart.

## Timestamp and source provenance

The repaired local merge retains the per-course check times already materialized by the existing merge. When any carried course time is falsy, the merged overall `generated_at` becomes null instead of raising and dropping the whole save. Fresh A therefore has an explicit current `checked_at`; unknown B cannot inherit the new write time from the envelope. The overall header may honestly read `SAVED CACHE / SAVED EARLIER`, while A's card says `Last checked less than a minute ago` and B's card says `Snapshot time unavailable`.

The shared-origin fixture uses a distinct `/shared-saved` B row URI, compared with `/saved` local fixtures and `/new` current rows, while generic course URLs deliberately differ. The fixture starts from missing target disk state, creates exactly that file through the real shared download path, then all subsequent reads are forced offline. Other date/round files remain byte-identical; no unexpected key is introduced. Ordinary saved fixtures remain fully local from seed through restart.

## Real two-process journey and protected boundaries

Each case has a writer main process and a distinct reader main process, sharing one isolated temporary runtime. The writer waits for real startup/cache workers, uses real live workers/callbacks against a synthetic provider boundary, and closes the idle window normally. The accepted close ends the Qt event loop and process with exit zero. Only then is the reader launched; it never reseeds the cache. The writer's last hash sample immediately before close matches the reader's initial bytes exactly. No separately sampled after-close hash is claimed.

Reader Find Tee Times for A and B runs through actual widgets/cache workers. The A durability check is independent of B protection. Nonexecuting actual TeeTimeCard inspection checks dated URL and captured submitted date/round/four players/morning context; pending edits preserve that row's URL, accessibility data and handler context. No BOOK handler or browser is executed.

Each definitive run has **40 intercepted cache-boundary calls: one successful simulated shared download and 39 forced-offline responses**, plus **11 synthetic provider-boundary calls**. There are zero recorded guarded external/booking/assist/unexpected-modal invocations. Every stage releases its worker owners before close. Each child has a 20-second driver deadline and 30-second subprocess timeout.

Fixture hooks replace external provider and `urlopen` boundaries, set Perth's booking date, wrap GolfHub.show to attach the driver/set controls, guard socket/DNS/browser/BOOK/assist entry points and unexpected modal messages, and collect callback errors through sys.excepthook. The main function, Qt event loop/widgets, worker threads, signals/callbacks, rendering, cache parsing/validation/persistence and normal close remain real. Writer and reader also share harness metadata containing expected fixture timestamps/payload and the live interval; this is test-oracle data, while application-state continuity comes from cache bytes. No real credentials or user cache is used.

## Exact source and frozen harness

- Baseline: clean `/workspace/golfhub-20261203`, `ee36f4413338b01c43fc357c00f77c37422c027d`.
- Repaired source: `/workspace/golfhub-20261204`, narrow working patch on that base. Only `app/shared_cache.py` differs among application/archive hashes.
- Shared-cache file SHA256: baseline `f06a0fcaec318dd223013de7bee6d9328d0df3131899a82f9b5b15bf707652ac`; repair `def5f584ac488c9bfac06509502692d301ee36d91b21db59307e1e3cc71eb483`.
- Minimal proof harness SHA256: `5b2a958c949bd7a5d759b6dee6e2d66af1deeafb1b74e3171ff955dc61fbf31d`.
- Definitive harness `entrypoint/run-durability.py` SHA256: `b2db6543cb4d61d7647988a0dd2cec2d096c5cf445138891006a540cff90ad35`.
- Command: `/workspace/golfhub-perth/.venv/bin/python <harness> --root <source> --output <fresh-directory>`.

The minimal proof executed before product edits. The final expanded harness was frozen before its first baseline/repair execution, using the preserved clean old worktree for baseline while implementation proceeded separately. Final baseline and repair use identical harness bytes and identical assertion names/order. All baseline/proof app and archive hashes match the base commit; all repaired stages match current repaired source before/after. Raw individual results match summary copies. These are local exact-source checks, not remote exact-head CI evidence.

## Visual inspection and limitations

Inspected six screenshots: baseline and repaired `unaged_ab/reader/offline-a.png`, repaired `unaged_ab/reader/offline-b.png`, `empty_a/reader/offline-a.png`, `shared_unaged_ab/writer/startup.png` and `mixed_failure/reader/offline-b.png`. They show old A 8am becoming durable fresh A 9am, unchanged unknown B 8am, observed-empty A, actual shared-source status, and the saved/unknown failed-B fallback. A real checked-empty Araluen has no normal result card, so its assertions inspect raw observation/counts rather than inventing a card fixture.

Independent read-only harness review found no material oracle or safety blocker. No native Windows/Android, real provider/browser/live booking/holds, notification delivery, production workflow/deployment or remote CI was exercised. Existing Qt style warnings remain in raw stderr. The historical Windows cache_close timeout and canonical-source gap remain unresolved. Root owns aggregate tests, product-code review and publication; this report does not claim their completion or clear their historical failures.

## Preserved artifacts and compact packaging

- `proof/baseline/summary.json`, proof frozen harness and all 27 raw files preserve the initial 64/66 failing reproduction.
- `entrypoint/baseline/summary.json` and 141 raw files preserve the definitive 303/341 failing run.
- `entrypoint/repaired/summary.json` and 141 raw files preserve the 341/341 passing run.
- Each run has a separate `*-artifacts.zip` plus `*-archive.json` verifying every decompressed file against its original bytes. Original raw directories remain intact.
- `*-integrity.json`, `entrypoint/comparison-integrity.json`, freeze metadata and the top-level `evidence-manifest.json` record source/harness/result/cache/provenance checks and artifact hashes.

No delegated blocker or uncertain operation remains. This agent changed only scratch QA/evidence and preserved all prior worktrees, tests, workflows and earlier evidence.
