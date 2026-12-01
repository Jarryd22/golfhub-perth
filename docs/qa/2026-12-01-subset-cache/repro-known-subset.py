"""Drive the unmodified desktop main(), buttons, real workers and temporary cache.

Only external fetch/browser boundaries and the booking-day clock are substituted.
Expected product failures are recorded, never converted into passing assertions.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CASES = ['subset_fresh_a']
parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--case', choices=CASES)
args = parser.parse_args()
root, out = args.root.resolve(), args.output.resolve()
out.mkdir(parents=True, exist_ok=True)

if not args.case:
    report = {'root': str(root), 'commit': subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(), 'cases': []}
    for case in CASES:
        case_out = out / case
        case_out.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='golfhub-nov27-') as runtime:
            env = dict(os.environ, QT_QPA_PLATFORM='offscreen', LOCALAPPDATA=runtime,
                       XDG_CACHE_HOME=runtime, TEMP=runtime, TMP=runtime,
                       PYTHONUNBUFFERED='1', PYTHONDONTWRITEBYTECODE='1')
            command = [sys.executable, '-X', 'faulthandler', str(Path(__file__).resolve()),
                       '--root', str(root), '--output', str(case_out), '--case', case]
            try:
                run = subprocess.run(command, cwd=root, env=env, text=True,
                                     capture_output=True, timeout=30)
                (case_out / 'stdout.log').write_text(run.stdout)
                (case_out / 'stderr.log').write_text(run.stderr)
                entry = {'case': case, 'command': command, 'exit_code': run.returncode}
            except subprocess.TimeoutExpired as exc:
                (case_out / 'timeout.log').write_text(str(exc))
                entry = {'case': case, 'command': command, 'timeout_seconds': 30}
            if (case_out / 'result.json').exists():
                entry['result'] = json.loads((case_out / 'result.json').read_text())
            report['cases'].append(entry)
    checks = [c for item in report['cases'] for c in item.get('result', {}).get('checks', [])]
    report['counts'] = {'cases': len(CASES), 'checks': len(checks),
                        'passed': sum(c['passed'] for c in checks),
                        'failed': sum(not c['passed'] for c in checks),
                        'execution_errors': sum('result' not in x or x['result']['execution_errors'] != []
                                                or x.get('exit_code') != 0 or x['result'].get('main_exit_code') != 0
                                                or x['result']['callback_errors'] != [] for x in report['cases'])}
    (out / 'summary.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report['counts']))
    sys.exit(bool(report['counts']['execution_errors']))

from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import threading
import time
import traceback
from unittest.mock import patch
import urllib.error
sys.path.insert(0, str(root))
from PySide6.QtCore import QDate, QTimer
from PySide6.QtWidgets import QApplication, QLabel, QPushButton
from app import shared_cache as cache
from app import qt_golfhub_app as ui

A, B = 'Araluen', 'Maylands'
D, NEXT = '2026-11-28', '2026-11-29'
old_stamp = (datetime.now(timezone.utc) - timedelta(hours=2, seconds=10)).isoformat()
fresh_stamp = (datetime.now(timezone.utc) - timedelta(seconds=30)).isoformat()
case = args.case
evidence = {'case': case, 'entrypoint': 'app.qt_golfhub_app.main()',
            'checks': [], 'states': {}, 'fetch_calls': [], 'shared_requests': [],
            'execution_errors': [], 'callback_errors': [], 'browser_calls': [],
            'source_sha256': {p: hashlib.sha256((root / p).read_bytes()).hexdigest()
                              for p in ['app/qt_golfhub_app.py', 'app/shared_cache.py',
                                        'app/golfhub_core.py']}}
gate, entered = threading.Event(), threading.Event()
if case != 'cancel_a':
    gate.set()

def check(name, condition, actual=None):
    evidence['checks'].append({'name': name, 'passed': bool(condition), 'actual': actual})

def row_result(name, date=D, holes='18', fresh=False, empty=False, stale=False):
    url = f'https://example.invalid/{name.lower()}/{date}/{holes}/' + ('new' if fresh else 'saved')
    result = {'site_name': name, 'url': url, 'hole_label': f'{holes} holes',
              'error': None, 'weather': None, 'decorated_rows': [] if empty else [
                  {'time': '9:00 am' if fresh else '8:00 am', 'minutes': 540 if fresh else 480,
                   'spots': 4, 'source_url': url}]}
    if stale:
        result.update(stale=True, stale_since=old_stamp, stale_reason='Previous observation retained')
    return result

def seed(date, holes='18', mixed=False):
    payload = cache.make_snapshot(date, holes, [row_result(A, date, holes, fresh=mixed),
                                               row_result(B, date, holes, stale=mixed)])
    payload['generated_at'] = fresh_stamp if mixed else old_stamp
    cache.save_local_snapshot(payload)
    return payload

seed(D, mixed=case.startswith('mixed'))
seed(NEXT, mixed=case.startswith('mixed'))
seed(D, '9')
original = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): p.read_bytes()
            for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
(out / 'before-files.json').write_text(json.dumps({k: json.loads(v) for k, v in original.items()}, indent=2))

def external_fetch(site, date, holes, pref_from, pref_to, players):
    evidence['fetch_calls'].append({'site': site.name, 'date': date, 'holes': holes,
                                    'from': pref_from, 'to': pref_to, 'players': players})
    entered.set()
    if not gate.wait(8):
        raise AssertionError('Fixture release gate timed out')
    if case == 'provider_error_a':
        raise OSError('Synthetic provider unavailable')
    return row_result(site.name, date, holes, fresh=True, empty=case in ['subset_empty_a', 'empty_b'])

def offline_shared(request, **kwargs):
    evidence['shared_requests'].append(request.full_url)
    raise urllib.error.URLError('Synthetic offline shared-cache boundary')

def blocked(*a, **kw):
    raise AssertionError('No network, booking, or unplanned dialog permitted')

window = None
driver = None
deadline = time.monotonic() + 20
original_show = ui.GolfHub.show

def controls(names, date=D, holes='18', batch=False):
    window.set_all(False)
    for r in window.course_rows:
        r.check.setChecked(r.site.name in names)
    (window.holes9 if holes == '9' else window.holes18).setChecked(True)
    window.date.set_dates([QDate.fromString(d, 'yyyy-MM-dd') for d in ([D, NEXT] if batch else [date])])
    window.players.setCurrentText('4')
    window.time_preset.setCurrentText('Morning')

def idle():
    return window.cache_thread is None and window.scan_thread is None

def capture(label):
    cards = [{'site': c.result.get('site_name'), 'rows': deepcopy(c.rows),
              'labels': [{'object': x.objectName(), 'text': x.text()} for x in c.findChildren(QLabel)],
              'stale': c.result.get('stale'), 'stale_since': c.result.get('stale_since')}
             for c in window.results_body.findChildren(ui.ResultCard)]
    state = {'header': window.header_status.text(), 'status': window.status.text(),
             'labels': [{'object': x.objectName(), 'text': x.text()} for x in window.results_body.findChildren(QLabel)],
             'results': deepcopy(window.last_results), 'cards': cards,
             'context': {k: v for k, v in window.context.items() if k != 'sites'},
             'selected_sites': [s.name for s in window.context.get('sites', [])]}
    evidence['states'][label] = state
    window.grab().save(str(out / f'{label}.png'))
    return state

def steps():
    # Allow the application's actual 0ms startup and 100ms shared refresh timers.
    yield lambda: bool(evidence['shared_requests']) and idle() and window.header_status.text().startswith('SAVED CACHE')
    capture('startup')
    check('Startup saved A and B rows usable', {r['site_name'] for r in window.last_results} == {A, B})
    if case.startswith('mixed'):
        if case == 'mixed_batch':
            controls([A, B], batch=True)
            count = len(evidence['shared_requests'])
            window.search_button.click()
            yield lambda: len(evidence['shared_requests']) >= count + 2 and idle()
            for section in window.day_sections:
                if hasattr(section, 'toggle'):
                    section.toggle.setChecked(True)
        state = capture('mixed-age')
        window.results_scroll.verticalScrollBar().setValue(window.results_scroll.verticalScrollBar().maximum())
        yield lambda: True
        capture('mixed-age-bottom')
        b_cards = [c for c in state['cards'] if c['site'] == B]
        check('Older B remains available', len(b_cards) == (2 if case == 'mixed_batch' else 1), len(b_cards))
        check('Old B is distinctly labelled rather than sharing fresh publication age', bool(b_cards) and all(
            any(any(word in label['text'].lower() for word in ['stale', '2 hours', 'previous observation', 'last checked'])
                for label in c['labels']) for c in b_cards), b_cards)
        check('Fresh A remains available', sum(c['site'] == A for c in state['cards']) == len(b_cards))
        check('No live queries for saved mixed snapshot', evidence['fetch_calls'] == [])
    else:
        selected = B if case in ['refresh_b', 'empty_b'] else A
        target_date = NEXT if case == 'other_date' else D
        target_holes = '9' if case == 'other_holes' else '18'
        controls([selected], target_date, target_holes)
        check('Refresh action enabled', window.live_button.isEnabled())
        window.live_button.click()
        yield lambda: entered.is_set()
        if case == 'cancel_a':
            window.stop_button.click()
            gate.set()
        yield idle
        capture('after-live')
        queried = evidence['fetch_calls']
        check('Only selected course/date/round queried', len(queried) == 1 and queried[0]['site'] == selected
              and queried[0]['date'] == target_date and queried[0]['holes'] == target_holes, queried)
        check('Submitted group and time reach worker boundary', len(queried) == 1 and queried[0]['players'] == 4
              and queried[0]['from'] == 360 and queried[0]['to'] == 690, queried)
        saved = cache.load_local_snapshot(target_date, target_holes)
        by_name = {r['site_name']: r for r in saved['results']}
        if case == 'cancel_a':
            check('Cancellation preserves every saved file byte', all((cache.LOCAL_CACHE_DIR / k).read_bytes() == v for k, v in original.items()))
            check('Cancellation has stopped guidance', 'STOPPED' in window.header_status.text())
        else:
            q = by_name.get(selected)
            if case == 'provider_error_a':
                check('Provider error is explicit rather than checked-empty', bool(q and q.get('error')), q)
            elif case in ['subset_empty_a', 'empty_b']:
                check('Intentional checked-empty replaces queried course old rows', bool(q) and q['decorated_rows'] == [] and not q.get('error'), q)
            else:
                check('Queried course gets new row', bool(q) and q['decorated_rows'][0]['minutes'] == 540, q)
            other = A if selected == B else B
            check('Unqueried course retains saved row', other in by_name and by_name[other]['decorated_rows'][0]['minutes'] == 480, list(by_name))
            check('Unrelated date and round files byte-identical', all(
                (cache.LOCAL_CACHE_DIR / k).read_bytes() == v for k, v in original.items()
                if k != f'{target_date}/{target_holes}.json'))
        # Offline Find through the actual CacheWorker and disk reload.
        offline_site = selected if case in ['refresh_b', 'empty_b'] else B
        controls([offline_site])
        requests = len(evidence['shared_requests'])
        window.search_button.click()
        yield lambda: len(evidence['shared_requests']) > requests and idle()
        state = capture('offline-find')
        found = [r for r in state['results'] if r.get('site_name') == offline_site]
        if case == 'empty_b':
            check('Offline checked-empty retains one observed feed', len(found) == 1 and found[0]['decorated_rows'] == [], found)
        elif case == 'refresh_b':
            check('Offline refreshed B uses new row', len(found) == 1 and found[0]['decorated_rows'][0]['minutes'] == 540, found)
        else:
            check('Offline B-only Find retains old saved row', len(found) == 1 and found[0]['decorated_rows'][0]['minutes'] == 480, found)
            check('Offline B not falsely labelled just refreshed', 'LESS THAN A MINUTE' not in state['header'], state['header'])
        check('Offline Find does not launch extra live queries', len(evidence['fetch_calls']) == 1)
    check('Worker owners released', idle())
    check('No browser handoff', evidence['browser_calls'] == [])
    evidence['after_files'] = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): json.loads(p.read_text())
                               for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
    window._stop_deferred_timers()
    window.close()
    QApplication.instance().quit()

condition = None
def tick():
    global condition
    try:
        if time.monotonic() > deadline:
            raise TimeoutError('Entry-point journey exceeded fixed 20-second deadline')
        if condition is None or condition():
            condition = next(driver)
    except StopIteration:
        timer.stop()
    except Exception:
        evidence['execution_errors'].append(traceback.format_exc())
        gate.set()
        timer.stop()
        window._stop_deferred_timers()
        window.close()

def show_and_attach(self):
    global window, driver, timer
    window = self
    controls([A, B])
    original_show(self)
    driver = steps()
    timer = QTimer(self)
    timer.timeout.connect(tick)
    timer.start(10)

with ExitStack() as stack:
    for target in ['socket.create_connection', 'socket.socket.connect', 'socket.socket.connect_ex', 'socket.getaddrinfo']:
        stack.enter_context(patch(target, blocked))
    stack.enter_context(patch.object(ui, 'fetch_site_result', side_effect=external_fetch))
    stack.enter_context(patch.object(cache.urllib.request, 'urlopen', side_effect=offline_shared))
    stack.enter_context(patch.object(ui, 'perth_today', return_value=QDate(2026, 11, 27)))
    stack.enter_context(patch.object(ui.GolfHub, 'show', show_and_attach))
    stack.enter_context(patch.object(ui.webbrowser, 'open', side_effect=lambda url: evidence['browser_calls'].append(url) or True))
    stack.enter_context(patch.object(ui, 'BookingAssistDialog', side_effect=blocked))
    stack.enter_context(patch.object(ui.QMessageBox, 'critical', side_effect=blocked))
    stack.enter_context(patch.object(ui.QMessageBox, 'information', side_effect=blocked))
    stack.enter_context(patch('sys.excepthook', side_effect=lambda *a: evidence['callback_errors'].append(str(a[1]))))
    try:
        ui.main()
    except SystemExit as exc:
        evidence['main_exit_code'] = exc.code
    except Exception:
        evidence['execution_errors'].append(traceback.format_exc())
    finally:
        gate.set()
        check('Qt callbacks do not raise through app shutdown', evidence['callback_errors'] == [], evidence['callback_errors'])
        (out / 'result.json').write_text(json.dumps(evidence, indent=2, default=str))
        print(json.dumps({'case': case, 'passed': sum(c['passed'] for c in evidence['checks']),
                          'failed': sum(not c['passed'] for c in evidence['checks']),
                          'execution_errors': evidence['execution_errors']}), flush=True)
