# MiClub HTTP200 access gate classified as unavailable

Base: main25de15b65af6f9dcad4a4d13788fb87ab976df31. Dedicated branch `fix/miclub-access-gate-20261231`, separate from desktop/weather/diagnostic stacks and official-contact product proposal. Checked40 existing drafts through42 and current source; no matching gate classifier found. Original dirty checkout and all drafts preserved.

## Evidence and cause

Parent supplied production evidence: cache1e2505b3b6d1b1e89639976d7c17d4d352100327 had20 stale/8 error Nedlands records; later62702372837c542fd98fa03a90677a4dc76d116b had28 non-stale, error-null empty records. Parent's anonymous observations found HTTP200 redirected to Cloudflare Access with a public-access-not-yet-open message. These live observations are attributed to the parent, not re-fetched here. No authentication, access-control bypass or live provider probing was attempted.

Source confirms the causal path: urllib follows redirects; fetch_text returned the page body without checking its destination/content. parse_timesheet sees no available tee rows, fetch_site_result reports No available times/error=None, and shard counts this as fresh success. reuse_prior_good_result only retains prior rows for errors, so the empty success replaces them. The sanitized actual-fetch/shard fixture reproduces both false success and loss of a prior row on exact main.

## Narrow change

MiClub public-page reads reject a Cloudflare Access destination host, a sign-in title explicitly naming Cloudflare Access, or the explicit MiClub public-site-not-open notice. Return a fixed `MiClub public availability is inaccessible (access gate)` error before parsing/debug saving. Check applies to normal MiClub fetches and Wembley calendar/session responses. Generic redirects or ordinary sign-in links alone do not imply unavailable; valid populated/explicitly empty pages retain previous behavior. Quick18 fetch path and transport retry semantics remain unchanged. No thresholds, scraper parsing rules, freshness, alerts, metadata, workflow or production settings changed.

The classifier neither logs nor stores gate body/final redirected URL; synthetic URL/body canaries are excluded from results, shard output and logs. Original configured booking URLs remain normal result metadata. This is a narrow recognizer for clear gates, not a generic authenticity/content validator; ambiguous200 pages remain outside scope.

## Regression evidence

Final identical9-method test file on exact main:4 methods pass,5 fail,10 assertion failures counting subtests. On repair:9/9 pass, and final applicable cache aggregate52/52 passes. Main failure includes gate counted as success, all-gated shard not raising, stale row not preserved, and Wembley gate not recognized. Valid populated/empty, benign redirected public response, HTTP503 behavior and Quick18 separation pass before and after.

Actual `fetch_site_result` with synthetic urllib responses exercises HTTP decoding, final URL, parser and result classification. Actual `refresh_cache_shard.main()` uses three synthetic sites and prior snapshot files: two public checked-empty successes plus target gate still satisfy unchanged2/3 health gate, target old8am row survives as stale in both9/18 outputs with original stale_since/date/URL and fixed reason. Six HTTP boundary calls total, zero transient retries. A genuine target checked-empty instead yields3/3 fresh,zero stale, and removes the old row. With only a gated site,0/1 fails the unchanged threshold and writes no snapshot. Additional Wembley prime/second-response controls verify early exit, no extra calls, and no gate debug-save.

Commands (Python3.12, no Qt/device required):

- Baseline cwd `/workspace/golfhub-20261216-main`: `LOCALAPPDATA=/tmp/golfhub-gate-baseline /workspace/golfhub-perth/.venv/bin/python -m unittest discover -s /workspace/golfhub-gate-20261231/tests -p test_cache_miclub_access.py -v`
- Repair cwd `/workspace/golfhub-gate-20261231`: `LOCALAPPDATA=/tmp/golfhub-gate-tests /workspace/golfhub-perth/.venv/bin/python -m unittest discover -s tests -p 'test_cache*.py' -v`
- `git -c core.whitespace=cr-at-eol diff --check`

All before/intermediate/final logs retained in evidence. Initial8-method baseline had8 assertion failures; initial repair8/8 and aggregate51/51. Adding the session guard test exposed an intermediate baseline StopIteration because the fixture supplied only one response when unfixed code continued to request another. Supplied a harmless second response and retained both logs; final baseline now fails the intended assertion instead. Corrected fixture does not change the expected one-call behavior on repaired gate-first path. Final52 aggregate rerun passes. No test threshold weakened.

## Review, publication safety and limits

Reviewed changed fetch call sites, provider dispatch, exception conversion, stale substitution and strict-majority gate. Applicable test-cache PR workflow is read-only/offline. This repair branch does not match production pushes; refresh is main/scripts-only plus schedules/alert-completion, course-news main-only, alerts manual-only. No manual dispatch. Normal draft-PR CI only is intended. Exact remote/CI evidence will be recorded after publication in cumulative QA notes.

No native Windows/Android, desktop UI, live availability/booking, notification, Cloudflare authentication or production publication validation. Existing historical Windows cache_close/canonical integration gaps remain unresolved. No manual-booking/contact feature added. Existing already-overwritten public cache cannot recover lost older observations from this patch alone; future gated fetches remain errors and only an available prior-good snapshot can supply stale fallback. Nothing merged or deployed.
