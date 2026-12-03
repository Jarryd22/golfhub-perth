The real desktop `main()` harness confirms the missing-course coverage defect and verifies the final repair: **11 cases, 232/232 assertions passed**, with zero execution errors, Qt callback errors or timeouts. The identical frozen final harness failed 21 assertions on unchanged PR38. These are controlled Linux offscreen app journeys with real Qt event loops, cache/live worker ownership and temporary-file persistence; they are not installed-device or live-provider tests.

Before: a genuinely cold Araluen-only **Refresh Live** saved only Araluen. An offline Maylands-only **Find Tee Times** then showed `0 matching times` / `0 matching tee times across 0 courses`, with no indication that Maylands had never been checked. Araluen+Maylands retained the known Araluen row while hiding Maylands' missing coverage. After: the Maylands-only headline is `Availability incomplete`, and the recovery note names Maylands; mixed searches retain the known match count and explain the missing course. A known checked-empty or filter-excluded Maylands result remains a genuine zero.

All stages remain intact:

| Stage / raw directory | Cases | Assertions passed / total | Failed | Execution / callback errors |
|---|---:|---:|---:|---:|
| `minimal-baseline` | 2 | 36 / 41 | 5 | 0 / 0 |
| `full-baseline` | 9 | 171 / 186 | 15 | 0 / 0 |
| `final-baseline` | 11 | 211 / 232 | 21 | 0 / 0 |
| `repaired-attempt1` | 11 | 221 / 232 | 11 | 0 / 0 |
| `repaired-final` | 11 | 232 / 232 | 0 | 0 / 0 |

The minimal reproduction ran on untouched `/workspace/golfhub-20261203` before product edits. Expanded baselines used clean `/workspace/golfhub-20261202`, the same exact PR38 commit `76fc9fa666e50c76e2f1c14b3318de6f896b2090`. Candidate executions used the Dec3 checkout based on that commit with the parent's uncommitted app changes. Each case recorded full source/archive hashes before and after; they were unchanged within each execution and consistent across cases of a stage.

| Artifact / source | SHA256 |
|---|---|
| Frozen final `run-entrypoint.py` | `e67684b1012c99dd748433ceee0b4e978b20cc0222e711f07c5c1fbe5036b904` |
| Minimal harness | `7ae44ee4ea35dcdfee42fa2996f44a07c4135c10147b3a3f07d3cdfc5a327dce` |
| Nine-case pre-compact harness | `f80f17bd4391700a3b25394446a018912ad77f73d22c35a4a6b217f7972f0a13` |
| Baseline `app/qt_golfhub_app.py` | `da766e05e7b636f8746efb50566a5f936b20bf9267df3ac8466aa11537c8312f` |
| First candidate app | `01b6900169c12d2917664995eb85394d37d0d3b9c8a1dcf17944a064080da7ce` |
| Final tested app | `8d5b49cc8bf654b8648183dc09e5cf3f4cdf3c820beeac239de6e591ee2a3222` |
| Final baseline summary | `83d0060eb654ff58f50627d7798034e5844813dd48475f44bb6485eb2bd19a58` |
| Final repaired summary | `bfa0a620ea80ada6ce2262421ed6ef7577de005bda973b95399b50f21bd14ec1` |

The final harness was frozen before its full baseline and both candidate runs. The first candidate fixed misleading zeros but failed the eleven already-frozen checks requiring course names in missing-coverage notes. The parent explicitly accepted naming as part of the focused repair and updated the product notes. The harness and its assertions did not change; all 232 then passed. Earlier baseline extensions added requested controls and compact-layout checks before any candidate run, with each previous script/result retained.

Final exact commands:

```sh
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261203-coverage/run-entrypoint.py --root /workspace/golfhub-20261202 --output /workspace/scratch/golfhub-20261203-coverage/final-baseline
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261203-coverage/run-entrypoint.py --root /workspace/golfhub-20261203 --output /workspace/scratch/golfhub-20261203-coverage/repaired-attempt1
/workspace/golfhub-perth/.venv/bin/python /workspace/scratch/golfhub-20261203-coverage/run-entrypoint.py --root /workspace/golfhub-20261203 --output /workspace/scratch/golfhub-20261203-coverage/repaired-final
```

The diagnostic orchestrator returns a nonzero exit for execution failures, rather than failed behavioral assertions. Consequently baseline/candidate process exit 0 is not a claim that all checks passed; the table and each `summary.json` explicitly preserve failures. Each case contains `result.json`, stdout/stderr, before-file metadata and screenshots. Exact child-process commands are recorded in the summaries; `final-evidence-index.json` records stage hashes, source heads, source hashes, completion counts and geometry.

The eleven cases cover cold missing coverage, explicit checked-empty data, player-excluded rows, time-excluded rows, provider error, available calendar, unreleased calendar, direct-only course, partial multi-date cache plus a wholly absent date, and compact positive+missing / error+missing combinations. Known rows and dated URLs remain unchanged; offline reads preserve every saved snapshot byte; direct links and calendar classifications keep existing semantics. The cold case holds a download boundary while pending date/round/player/time controls change, verifies the submitted result context, and repeats Find to check stable coverage wording. No extra live provider query occurs after the initial Araluen refresh.

Cold startup deliberately selects two dates with no saved files. The ordinary automatic cache search receives offline responses and remains in multi-date mode, avoiding an automatic single-date provider fallback. The harness then selects one date/Araluen and clicks the real **Refresh Live** button. Only `fetch_site_result` and the shared-download boundary supply synthetic data; rendering, filtering, scan/cache workers, save/load and `main()` are actual application code. Control records enter through the download boundary and actual shared-cache save path, rather than direct rendering injection.

Compact visual verification: the final positive+missing and error+missing screenshots were inspected at **980×640**. Both windows retain requested width, with a 898px results viewport and zero horizontal scroll overflow. The longest tested combined day title is 778px inside an 860px button; no header text is clipped or forces window growth. Coverage notes wrap and name the missing course. Preferred screenshots are `repaired-final/compact_positive_missing/compact-offline-mixed.png` and `repaired-final/compact_error_missing/compact-offline-mixed.png`. Each actual-main case has one missing course at a time; long lists of multiple missing names were not visually exercised here. The parent's unit/UI suite separately owns any such coverage.

The single-course missing screenshot intentionally shows pending, unsubmitted control edits while the result retains its original submitted context. It should not be captioned as a completed search for those pending controls. Existing date-button encoding artifacts are visible in baseline and repaired screenshots; this pass's visual checks concern coverage notes, headings and layout, and do not claim that all controls or text are visually correct.

All app runs use pre-import isolated LOCALAPPDATA/temp/cache directories and offscreen Qt. Socket/DNS/browser boundaries, booking entrypoints and booking-assist creation are blocked; no booking button is clicked. No provider/network request, notification delivery, native Windows/Android UI, production workflow/history endpoint, remote mutation or publication was performed. The archived runtime is hashed for integrity, not executed. This child wrote only `/workspace/scratch/golfhub-20261203-coverage`; product edits belong to the parent. No unresolved blocker remains within this delegated scope. Historical Windows cache-close diagnosis and canonical-source integration remain open.
