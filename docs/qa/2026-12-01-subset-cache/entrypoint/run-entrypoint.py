"""Real main()/workers/disk subset-cache probe; only synthetic external boundaries.

Adapted from retained 2026-11-27 run-entrypoint.py. Freeze before baseline and use
identical bytes after the repair. BOOK stops at its captured app handoff boundary.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CASES = ['subset_fresh_a', 'subset_empty_a', 'refresh_b', 'empty_b',
         'provider_error_b', 'cancel_a', 'scan_failure_a', 'other_date',
         'other_holes', 'cold_a', 'unknown_carried_b']
p = argparse.ArgumentParser()
p.add_argument('--root', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--case', choices=CASES)
a = p.parse_args()
root, out = a.root.resolve(), a.output.resolve()
out.mkdir(parents=True, exist_ok=False)
script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
if not a.case:
    report = {'root': str(root), 'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
              'script_sha256': script_hash, 'cases': []}
    for case in CASES:
        case_out = out / case
        with tempfile.TemporaryDirectory(prefix='golfhub-dec01-main-') as runtime:
            env = dict(os.environ, QT_QPA_PLATFORM='offscreen', LOCALAPPDATA=runtime,
                       XDG_CACHE_HOME=runtime, TEMP=runtime, TMP=runtime, GOLFHUB_PROBE_RUNTIME=runtime,
                       PYTHONUNBUFFERED='1', PYTHONDONTWRITEBYTECODE='1')
            command = [sys.executable, '-X', 'faulthandler', str(Path(__file__).resolve()),
                       '--root', str(root), '--output', str(case_out), '--case', case]
            entry = {'case': case, 'command': command}
            try:
                run = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True, timeout=30)
                entry['exit_code'] = run.returncode
                case_out.mkdir(exist_ok=True)
                (case_out/'stdout.log').write_text(run.stdout)
                (case_out/'stderr.log').write_text(run.stderr)
            except subprocess.TimeoutExpired as exc:
                entry['timeout_seconds'] = 30
                case_out.mkdir(exist_ok=True)
                (case_out/'timeout.log').write_text(str(exc))
                for key, value in [('stdout', exc.stdout), ('stderr', exc.stderr)]:
                    (case_out/f'{key}.log').write_text(value.decode() if isinstance(value, bytes) else (value or ''))
            if (case_out/'result.json').exists():
                entry['result'] = json.loads((case_out/'result.json').read_text())
            report['cases'].append(entry)
    checks = [c for x in report['cases'] for c in x.get('result', {}).get('checks', [])]
    report['counts'] = {'cases': len(CASES), 'assertions': len(checks),
                        'passed': sum(c['passed'] for c in checks), 'failed': sum(not c['passed'] for c in checks),
                        'execution_errors': sum(x.get('exit_code') != 0 or not x.get('result', {}).get('completed')
                            or x.get('result', {}).get('main_exit_code') != 0
                            or bool(x.get('result', {}).get('execution_errors'))
                            or bool(x.get('result', {}).get('callback_errors')) for x in report['cases'])}
    (out/'summary.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report['counts']), flush=True)
    sys.exit(bool(report['counts']['execution_errors']))

from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import threading
import time
import traceback
from unittest.mock import patch
import urllib.error
runtime = os.environ.get('GOLFHUB_PROBE_RUNTIME')
if not runtime or Path(runtime).resolve() != Path(os.environ.get('LOCALAPPDATA', '')).resolve():
    raise RuntimeError('Use orchestrator for isolated runtime paths')
sys.path.insert(0, str(root))
from PySide6.QtCore import QDate, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QPushButton
from app import shared_cache as cache
from app import qt_golfhub_app as ui

A, B, D, NEXT = 'Araluen', 'Maylands', '2026-12-02', '2026-12-03'
case = a.case
old_stamp = (datetime.now(timezone.utc) - timedelta(hours=2, seconds=10)).isoformat()
source_paths = [str(p.relative_to(root)) for p in sorted((root/'app').glob('*.py'))] + ['.github/alerts-runtime.zip']
def source_hashes():
    return {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in source_paths}
e = {'case': case, 'entrypoint': 'app.qt_golfhub_app.main()', 'script_sha256': script_hash,
     'checks': [], 'states': {}, 'fetch_calls': [], 'shared_requests': [], 'handoffs': [],
     'blocked_calls': [], 'critical_messages': [], 'execution_errors': [], 'callback_errors': [],
     'completed': False, 'source_sha256': source_hashes()}
gate, entered = threading.Event(), threading.Event()
if case != 'cancel_a': gate.set()
phase = 'startup'
real_pool = ui.ThreadPoolExecutor

def check(name, value, actual=None):
    e['checks'].append({'name': name, 'passed': bool(value), 'actual': actual})
def row_result(name, date=D, holes='18', fresh=False, empty=False):
    url = f'https://example.invalid/{name.lower()}/{date}/{holes}/' + ('new' if fresh else 'saved')
    return {'site_name': name, 'provider': 'miclub', 'url': f'https://example.invalid/{name.lower()}/course',
            'hole_label': f'{holes} holes', 'error': None, 'weather': None,
            'decorated_rows': [] if empty else [{'time': '9:00 am' if fresh else '8:00 am',
                'minutes': 540 if fresh else 480, 'spots': 4, 'source_url': url}]}
def seed(date, holes='18'):
    payload = cache.make_snapshot(date, holes, [row_result(A, date, holes), row_result(B, date, holes)])
    payload['generated_at'] = None if case == 'unknown_carried_b' and date == D and holes == '18' else old_stamp
    cache.save_local_snapshot(payload)
seed(D)
seed(D, '9')
if case != 'cold_a': seed(NEXT)
original = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): p.read_bytes() for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
(out/'before-files.json').write_text(json.dumps({k: json.loads(v) for k, v in original.items()}, indent=2))
e['saved_sha256_before'] = {k: hashlib.sha256(v).hexdigest() for k, v in original.items()}

def external_fetch(site, date, holes, pref_from, pref_to, players):
    e['fetch_calls'].append({'site': site.name, 'date': date, 'holes': holes, 'from': pref_from, 'to': pref_to, 'players': players})
    entered.set()
    if not gate.wait(8): raise AssertionError('Fixture release gate timed out')
    if case == 'provider_error_b': raise OSError('Synthetic B provider unavailable')
    return row_result(site.name, date, holes, fresh=True, empty=case in ('subset_empty_a', 'empty_b'))
def pool_boundary(*args, **kwargs):
    if case == 'scan_failure_a' and phase == 'live':
        entered.set()
        raise RuntimeError('Synthetic whole-scan executor setup failure')
    return real_pool(*args, **kwargs)
def offline_shared(request, **kwargs):
    e['shared_requests'].append(request.full_url)
    raise urllib.error.URLError('Synthetic offline shared-cache boundary')
def blocked(name):
    def fail(*args, **kwargs):
        e['blocked_calls'].append(name)
        raise AssertionError('Blocked ' + name)
    return fail
def critical(parent, title, message):
    e['critical_messages'].append({'title': title, 'message': message})
    if case != 'scan_failure_a': return blocked('unexpected critical message')()
def context_view(context):
    return {k: [s.name for s in v] if k == 'sites' else deepcopy(v) for k, v in context.items()}
def book_boundary(self, result, row, *, context=None):
    e['handoffs'].append({'result': deepcopy(result), 'row': deepcopy(row),
                          'url': row.get('source_url') or result.get('url'),
                          'context': context_view(self.context if context is None else context)})

window = driver = timer = None
condition = None
deadline = time.monotonic() + 20
original_show = ui.GolfHub.show

def controls(names, date=D, holes='18', players='4', preset='Morning'):
    window.set_all(False)
    for r in window.course_rows: r.check.setChecked(r.site.name in names)
    (window.holes9 if holes == '9' else window.holes18).setChecked(True)
    window.date.set_dates([QDate.fromString(date, 'yyyy-MM-dd')])
    window.players.setCurrentText(players)
    window.time_preset.setCurrentText(preset)
def idle(): return window.cache_thread is None and window.scan_thread is None
def capture(label):
    state = {'header': window.header_status.text(), 'status': window.status.text(),
             'results': deepcopy(window.last_results), 'context': context_view(window.context),
             'cards': [{'site': c.result.get('site_name'), 'rows': deepcopy(c.rows),
                        'result': deepcopy(c.result), 'labels': [x.text() for x in c.findChildren(QLabel)]}
                      for c in window.results_body.findChildren(ui.ResultCard)]}
    e['states'][label] = state
    window.grab().save(str(out/f'{label}.png'))
    return state

def steps():
    global phase
    yield lambda: bool(e['shared_requests']) and idle() and window.header_status.text().startswith('SAVED CACHE')
    capture('startup')
    check('Startup saved A and B rows usable', {r['site_name'] for r in window.last_results} == {A, B})
    selected = B if case in ('refresh_b', 'empty_b', 'provider_error_b') else A
    target_date = NEXT if case in ('other_date', 'cold_a') else D
    target_holes = '9' if case == 'other_holes' else '18'
    target_key = f'{target_date}/{target_holes}.json'
    controls([selected], target_date, target_holes)
    check('Refresh action enabled', window.live_button.isEnabled())
    phase = 'live'
    window.live_button.click()
    yield lambda: entered.is_set()
    if case == 'cancel_a':
        window.stop_button.click()
        gate.set()
    yield idle
    live = capture('after-live')
    expected_queries = 0 if case == 'scan_failure_a' else 1
    queried = e['fetch_calls']
    check('Only intended external course query executed', len(queried) == expected_queries and
          (not queried or queried[0]['site'] == selected and queried[0]['date'] == target_date and queried[0]['holes'] == target_holes), queried)
    if queried:
        check('Submitted group and time reach worker boundary', queried[0]['players'] == 4 and queried[0]['from'] == 360 and queried[0]['to'] == 690, queried)
    saved = cache.load_local_snapshot(target_date, target_holes)
    by_name = {r['site_name']: r for r in (saved or {}).get('results', [])}
    q = by_name.get(selected)
    if case in ('cancel_a', 'scan_failure_a', 'unknown_carried_b'):
        check('Protected outcome preserves every original saved file byte', all((cache.LOCAL_CACHE_DIR/k).read_bytes() == v for k, v in original.items()))
        if case == 'cancel_a': check('Cancellation has stopped guidance', 'STOPPED' in live['header'])
        elif case == 'scan_failure_a':
            check('Whole-scan failure uses explicit existing error UI', 'LIVE REFRESH FAILED' in live['header'] and len(e['critical_messages']) == 1, live)
        else:
            check('Unknown carried B timestamp is not invented', bool(by_name.get(B)) and not by_name[B].get('checked_at') and saved.get('generated_at') is None, saved)
            check('Successful A still displays fresh live result despite conservative save', len(live['results']) == 1 and live['results'][0]['decorated_rows'][0]['minutes'] == 540, live)
    else:
        if case == 'provider_error_b':
            check('Failed B saves prior-good row marked stale rather than empty error', bool(q) and not q.get('error') and q.get('stale') is True and q.get('checked_at') == old_stamp
                  and q.get('decorated_rows') and q['decorated_rows'][0]['minutes'] == 480, q)
            check('Failed B remains explicit error in live UI', len(live['results']) == 1 and bool(live['results'][0].get('error'))
                  and not live['results'][0].get('decorated_rows') and 'Availability could not be checked' in live['status'], live)
        elif case in ('subset_empty_a', 'empty_b'):
            check('Checked-empty replaces queried old rows', bool(q) and q.get('decorated_rows') == [] and not q.get('error'), q)
        else:
            check('Queried course gets new row', bool(q) and bool(q.get('decorated_rows')) and q['decorated_rows'][0]['minutes'] == 540, q)
        if case == 'cold_a':
            check('Cold target saves raw valid single-course snapshot without invented metadata', set(by_name) == {A} and 'checked_at' not in by_name[A], saved)
        else:
            other = A if selected == B else B
            prior = by_name.get(other)
            check('Unqueried course retains saved row and original observation', bool(prior) and bool(prior.get('decorated_rows')) and prior['decorated_rows'][0]['minutes'] == 480
                  and prior.get('checked_at') == old_stamp, prior)
    check('Unrelated date and round files remain byte-identical', all((cache.LOCAL_CACHE_DIR/k).read_bytes() == v for k, v in original.items() if k != target_key))
    phase = 'offline'
    offline_site = A if case == 'cold_a' else B
    controls([offline_site], target_date, target_holes)
    requests = len(e['shared_requests'])
    window.search_button.click()
    yield lambda: len(e['shared_requests']) > requests and idle()
    state = capture('offline-find')
    found = [r for r in state['results'] if r.get('site_name') == offline_site]
    expected_minute = 540 if case in ('refresh_b', 'cold_a') else 480
    if case == 'empty_b':
        check('Offline checked-empty retains its observed feed without old times', len(found) == 1 and found[0].get('decorated_rows') == [], found)
        check('Checked-empty exposes no BOOK action', not window.results_body.findChildren(ui.TeeTimeCard))
    else:
        check('Offline Find retains expected saved row', len(found) == 1 and bool(found[0].get('decorated_rows')) and found[0]['decorated_rows'][0]['minutes'] == expected_minute, found)
        cards = [c for c in state['cards'] if c['site'] == offline_site]
        if case == 'unknown_carried_b':
            check('Offline unknown course age stays unavailable', bool(cards) and any('time unavailable' in text for text in cards[0]['labels']), cards)
        elif expected_minute == 480:
            check('Offline retained course shows original age despite new envelope', bool(cards) and any('2 hours ago' in text for text in cards[0]['labels'])
                  and not any('less than a minute' in text for text in cards[0]['labels']), cards)
        if case == 'provider_error_b':
            check('Offline fallback warning identifies saved result', bool(cards) and any(text.startswith('Saved result - ') for text in cards[0]['labels']), cards)
        submitted = context_view(window.context)
        controls([A], '2026-12-04', '9' if target_holes == '18' else '18', players='Any', preset='Afternoon')
        timer.stop()
        tee_cards = [c for c in window.results_body.findChildren(ui.TeeTimeCard) if c.result.get('site_name') == offline_site]
        if tee_cards:
            button = next(b for b in tee_cards[0].findChildren(QPushButton) if b.text() == 'BOOK')
            window.results_scroll.ensureWidgetVisible(button)
            QApplication.processEvents()
            QTest.mouseClick(button, Qt.LeftButton)
        event = e['handoffs'][-1] if e['handoffs'] else None
        expected_url = f'https://example.invalid/{offline_site.lower()}/{target_date}/{target_holes}/' + ('new' if expected_minute == 540 else 'saved')
        check('Offline BOOK reaches intercepted dated row handoff once', len(e['handoffs']) == 1 and bool(event) and event['url'] == expected_url
              and event['url'] != event['result'].get('url'), event)
        check('BOOK retains submitted group time round and date after pending edits', bool(event) and event['context'] == submitted
              and event['context']['date'] == target_date and event['context']['holes'] == target_holes
              and event['context']['players'] == 4 and event['context']['from'] == 360 and event['context']['to'] == 690, event)
    check('Offline Find launches no extra live queries', len(e['fetch_calls']) == expected_queries)
    check('Worker owners released', idle())
    check('No socket browser assist or unexpected external boundary invoked', e['blocked_calls'] == [], e['blocked_calls'])
    e['after_files'] = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): json.loads(p.read_text()) for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
    e['saved_sha256_after'] = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): hashlib.sha256(p.read_bytes()).hexdigest() for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
    e['completed'] = True
    window._stop_deferred_timers()
    window.close()
    QApplication.instance().quit()

def tick():
    global condition
    try:
        if time.monotonic() > deadline: raise TimeoutError('20-second actual-main journey deadline')
        if condition is None or condition(): condition = next(driver)
    except StopIteration:
        timer.stop()
    except Exception:
        e['execution_errors'].append(traceback.format_exc())
        gate.set()
        timer.stop()
        window._stop_deferred_timers()
        window.close()
def attach(self):
    global window, driver, timer
    window = self
    controls([A, B])
    original_show(self)
    driver = steps()
    timer = QTimer(self)
    timer.timeout.connect(tick)
    timer.start(10)
with ExitStack() as stack:
    for name in ['socket.create_connection', 'socket.socket.connect', 'socket.socket.connect_ex', 'socket.getaddrinfo', 'webbrowser.open']:
        stack.enter_context(patch(name, side_effect=blocked(name)))
    stack.enter_context(patch.object(ui, 'fetch_site_result', side_effect=external_fetch))
    stack.enter_context(patch.object(ui, 'ThreadPoolExecutor', side_effect=pool_boundary))
    stack.enter_context(patch.object(cache.urllib.request, 'urlopen', side_effect=offline_shared))
    stack.enter_context(patch.object(ui, 'perth_today', return_value=QDate(2026, 12, 1)))
    stack.enter_context(patch.object(ui.GolfHub, 'show', attach))
    stack.enter_context(patch.object(ui.GolfHub, 'open_tee_time', book_boundary))
    for name in ['BookingAssistDialog', 'build_booking_assist_plan']:
        stack.enter_context(patch.object(ui, name, side_effect=blocked(name)))
    stack.enter_context(patch.object(ui.QMessageBox, 'critical', side_effect=critical))
    for name in ['information', 'warning']:
        stack.enter_context(patch.object(ui.QMessageBox, name, side_effect=blocked('unexpected ' + name)))
    stack.enter_context(patch('sys.excepthook', side_effect=lambda *args: e['callback_errors'].append(str(args[1]))))
    try: ui.main()
    except SystemExit as exc: e['main_exit_code'] = exc.code
    except Exception: e['execution_errors'].append(traceback.format_exc())
    finally:
        gate.set()
        check('Qt callbacks remain exception-free through shutdown', e['callback_errors'] == [], e['callback_errors'])
        e['source_sha256_after'] = source_hashes()
        check('Application and runtime archive bytes unchanged by probe', e['source_sha256'] == e['source_sha256_after'])
        (out/'result.json').write_text(json.dumps(e, indent=2, default=str))
        print(json.dumps({'case': case, 'completed': e['completed'], 'assertions': len(e['checks']),
                          'passed': sum(c['passed'] for c in e['checks']), 'failed': sum(not c['passed'] for c in e['checks']),
                          'execution_errors': e['execution_errors'], 'callback_errors': e['callback_errors']}), flush=True)
