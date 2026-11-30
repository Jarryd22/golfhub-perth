"""Consume premerged fixtures through desktop main; never integrate or run live merge.

Execute only the audited stdlib-only cache_schema.py ZIP member to prepare data.
All application sources and archive bytes remain unchanged.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CASES = {
    'single18_any_fresh': {'holes': '18', 'players': 'Any', 'days': 1, 'incoming': 'fresh'},
    'single9_four_empty': {'holes': '9', 'players': '4', 'days': 1, 'incoming': 'empty'},
    'two18_four_error': {'holes': '18', 'players': '4', 'days': 2, 'incoming': 'error'},
    'two9_any_fresh': {'holes': '9', 'players': 'Any', 'days': 2, 'incoming': 'fresh'},
}
parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--case', choices=CASES)
args = parser.parse_args()
root, out = args.root.resolve(), args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
if not args.case:
    summary = {'root': str(root), 'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
               'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'cases': []}
    for name in CASES:
        case_out = out / name
        case_out.mkdir(exist_ok=False)
        with tempfile.TemporaryDirectory(prefix='golfhub-premerged-') as temp:
            env = dict(os.environ, QT_QPA_PLATFORM='offscreen', LOCALAPPDATA=temp,
                       XDG_CACHE_HOME=temp, TEMP=temp, TMP=temp, GOLFHUB_PROBE_RUNTIME=temp,
                       PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1')
            command = [sys.executable, '-X', 'faulthandler', str(Path(__file__).resolve()),
                       '--root', str(root), '--output', str(case_out), '--case', name]
            entry = {'case': name, 'command': command}
            try:
                run = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=30)
                (case_out/'stdout.log').write_text(run.stdout)
                (case_out/'stderr.log').write_text(run.stderr)
                entry['exit_code'] = run.returncode
            except subprocess.TimeoutExpired as exc:
                entry['timeout_seconds'] = 30
                (case_out/'stdout.log').write_text((exc.stdout or b'').decode() if isinstance(exc.stdout, bytes) else (exc.stdout or ''))
                (case_out/'stderr.log').write_text((exc.stderr or b'').decode() if isinstance(exc.stderr, bytes) else (exc.stderr or ''))
                (case_out/'timeout.log').write_text(str(exc))
            if (case_out/'result.json').exists():
                entry['result'] = json.loads((case_out/'result.json').read_text())
            summary['cases'].append(entry)
    checks = [c for case in summary['cases'] for c in case.get('result', {}).get('checks', [])]
    summary['counts'] = {'cases': len(summary['cases']), 'assertions': len(checks),
                         'passed': sum(c['passed'] for c in checks), 'failed': sum(not c['passed'] for c in checks),
                         'known_gap_failures': sum(not c['passed'] and c.get('known_gap', False) for c in checks),
                         'execution_errors': sum(case.get('exit_code') != 0 or not case.get('result', {}).get('completed')
                            or case.get('result', {}).get('main_exit_code') != 0
                            or bool(case.get('result', {}).get('execution_errors'))
                            or bool(case.get('result', {}).get('callback_errors')) for case in summary['cases'])}
    (out/'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary['counts']))
    sys.exit(bool(summary['counts']['execution_errors']))

from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import ast
import time
import traceback
import types
from unittest.mock import patch
from urllib.parse import urlencode, urlsplit, parse_qs
import urllib.error
import zipfile

runtime = os.environ.get('GOLFHUB_PROBE_RUNTIME')
if not runtime or Path(runtime).resolve() != Path(os.environ.get('LOCALAPPDATA', '')).resolve():
    raise RuntimeError('Use the orchestrator to establish isolated runtime paths')
sources = ['app/qt_golfhub_app.py', 'app/shared_cache.py', 'app/golfhub_core.py', '.github/alerts-runtime.zip']
source_hashes = lambda: {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
report = {'case': args.case, 'spec': CASES[args.case], 'source_sha256': source_hashes(),
          'checks': [], 'states': {}, 'book_events': [], 'plans': [], 'manual_choices': [],
          'browser_calls': [], 'shared_requests': [], 'blocked_calls': [],
          'execution_errors': [], 'callback_errors': [], 'completed': False}
archive = root/'.github/alerts-runtime.zip'
with zipfile.ZipFile(archive) as z:
    member = z.read('app/cache_schema.py')
member_hash = hashlib.sha256(member).hexdigest()
if member_hash != '8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10':
    raise RuntimeError('Audited member changed')
tree = ast.parse(member)
imports = []
for node in tree.body:
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        imports.extend([node.module] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names])
    elif not isinstance(node, (ast.Expr, ast.Assign, ast.AnnAssign, ast.FunctionDef)):
        raise RuntimeError(f'Unexpected audited member top-level node: {type(node).__name__}')
if set(imports) != {'__future__', 'json', 'datetime', 'typing'}:
    raise RuntimeError(f'Unexpected module imports: {imports}')
helper = types.ModuleType('audited_cache_schema_fixture')
helper.__file__ = str(archive)+'!app/cache_schema.py'
exec(compile(member, helper.__file__, 'exec'), helper.__dict__)
report['fixture_helper'] = {'member': 'app/cache_schema.py', 'sha256': member_hash, 'imports': imports,
                            'scope': 'Exact member executed only to prepare fixtures; no extraction or service import; not integrated with desktop saves'}
sys.path.insert(0, str(root))
from PySide6.QtCore import QDate, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QPushButton
from app import qt_golfhub_app as ui
from app import shared_cache as cache

spec = CASES[args.case]
A, B = 'Araluen', 'Maylands'
dates = ['2026-11-29', '2026-11-30'][:spec['days']]
old_stamp = (datetime.now(timezone.utc)-timedelta(hours=2, seconds=10)).isoformat()
fresh_stamp = (datetime.now(timezone.utc)-timedelta(seconds=20)).isoformat()
fees = {'Araluen': {'18': '102807', '9': '102808'}, 'Maylands': {'18': '100795', '9': '100797'}}
def check(name, condition, actual=None, known_gap=False):
    report['checks'].append({'name': name, 'passed': bool(condition), 'actual': actual, 'known_gap': known_gap})
def make_result(name, date, fresh=False, empty=False, error=False):
    minutes = 540 if fresh else 480
    row_url = f'https://{name.lower()}.fixture.invalid/guests/bookings/ViewPublicTimesheet.msp?'+urlencode({
        'bookingResourceId': '3000000', 'selectedDate': date, 'feeGroupId': fees[name][spec['holes']]})
    spots = 2 if name == B and spec['players'] == 'Any' else 4
    return {'site_name': name, 'provider': 'miclub', 'hole_label': f"{spec['holes']} holes",
            'url': f'https://{name.lower()}.fixture.invalid/course', 'weather': None,
            'error': 'Synthetic failed refresh' if error else None,
            'decorated_rows': [] if empty or error else [{'time': '9:00 am' if fresh else '8:00 am',
                'minutes': minutes, 'spots': spots, 'source_url': row_url}]}
fixtures = {}
for date in dates:
    prior = helper.make_snapshot(date, spec['holes'], [make_result(A, date), make_result(B, date)])
    prior['generated_at'] = old_stamp
    prior['results'][1].update(stale=True, stale_since=old_stamp, stale_reason='Carried older observation')
    incoming = helper.make_snapshot(date, spec['holes'], [make_result(A, date,
        fresh=True, empty=spec['incoming']=='empty', error=spec['incoming']=='error')])
    incoming['generated_at'] = fresh_stamp
    merged = helper.merge_snapshots(prior, incoming)
    cache.save_local_snapshot(merged)
    fixtures[date] = {'prior': prior, 'incoming': incoming, 'merged': merged}
(out/'fixtures.json').write_text(json.dumps(fixtures, indent=2))
original_files = {str(p.relative_to(cache.LOCAL_CACHE_DIR)): p.read_bytes() for p in cache.LOCAL_CACHE_DIR.rglob('*.json')}
report['saved_sha256_before'] = {p: hashlib.sha256(b).hexdigest() for p,b in original_files.items()}
check('Premerged fixture preserves both course identities and B observation time', all(
    {r['site_name'] for r in f['merged']['results']} == {A,B}
    and next(r for r in f['merged']['results'] if r['site_name']==B)['checked_at']==old_stamp for f in fixtures.values()))

window = driver = timer = None
deadline = time.monotonic()+20
condition = None
original_show, real_builder = ui.GolfHub.show, ui.build_booking_assist_plan
def blocked(label):
    def stop(*args, **kwargs):
        report['blocked_calls'].append(label)
        raise AssertionError('Blocked '+label)
    return stop
def offline(request, **kwargs):
    report['shared_requests'].append(request.full_url)
    raise urllib.error.URLError('Controlled offline boundary')
def record_browser(url, *args, **kwargs):
    report['browser_calls'].append(url)
    return True
def record_plan(**kwargs):
    if kwargs.get('temporary_hold_confirmed'):
        return blocked('confirmed hold plan')()
    plan = real_builder(**kwargs)
    report['plans'].append({'arguments': dict(kwargs), 'open_url': plan.open_url,
                           'automatic_actions': list(plan.automatic_actions),
                           'temporary_hold_confirmed': plan.temporary_hold_confirmed,
                           'has_hold_script': bool(plan.temporary_hold_script), 'has_rollback_script': bool(plan.rollback_script)})
    return plan
def controls(pending=False, use_range=False):
    window.set_all(False)
    for course in window.course_rows:
        course.check.setChecked(course.site.name in ([A] if pending else [A,B]))
    holes = ('9' if spec['holes']=='18' else '18') if pending else spec['holes']
    (window.holes9 if holes=='9' else window.holes18).setChecked(True)
    use_dates = ['2026-12-02'] if pending else dates if use_range else dates[:1]
    window.date.set_dates([QDate.fromString(d,'yyyy-MM-dd') for d in use_dates])
    window.players.setCurrentText(('4' if spec['players']=='Any' else 'Any') if pending else spec['players'])
    window.time_preset.setCurrentText('Afternoon' if pending else 'Morning')
def idle():
    return window.cache_thread is None and window.scan_thread is None
def capture(label):
    value = {'header': window.header_status.text(), 'status': window.status.text(),
             'labels': [x.text() for x in window.results_body.findChildren(QLabel)],
             'cards': [{'site': card.result.get('site_name'), 'rows': deepcopy(card.rows),
                        'result': deepcopy(card.result), 'labels': [l.text() for l in card.findChildren(QLabel)]}
                       for card in window.results_body.findChildren(ui.ResultCard)],
             'context': {k:([s.name for s in v] if k=='sites' else v) for k,v in window.context.items()}}
    report['states'][label] = value
    window.grab().save(str(out/f'{label}.png'))
    return value
def choose_manual():
    box = QApplication.activeModalWidget()
    try:
        if not isinstance(box, QMessageBox) or box.windowTitle()!='Continue to the course':
            raise AssertionError('Expected the existing booking-choice modal')
        button = next(b for b in box.buttons() if b.text()=='OPEN NORMALLY')
        report['manual_choices'].append({'title':box.windowTitle(), 'button':button.text(), 'text':box.text()})
        if len(report['manual_choices'])==1:
            box.grab().save(str(out/'manual-choice.png'))
        QTest.mouseClick(button, Qt.LeftButton)
    except Exception:
        report['callback_errors'].append(traceback.format_exc())
        if box:box.reject()
def steps():
    yield lambda: bool(report['shared_requests']) and idle() and window.header_status.text().startswith('SAVED CACHE')
    capture('startup')
    controls(use_range=True)
    request_count = len(report['shared_requests'])
    window.search_button.click()
    yield lambda: len(report['shared_requests'])>=request_count+len(dates) and idle()
    submitted = deepcopy(window.context)
    check('Find uses submitted date/round/player context', submitted['dates']==dates and submitted['holes']==spec['holes']
          and submitted['players']==(None if spec['players']=='Any' else 4))
    check('Two-date second section is genuinely lazy before pending controls', len(window.day_sections)==2
          and not window.day_sections[1]._built if len(dates)==2 else not window.day_sections)
    controls(pending=True)
    if window.day_sections:
        for section in window.day_sections:
            if not section.toggle.isChecked():section.toggle.click()
    yield lambda: True
    state = capture('pending-controls-retained-results')
    cards = window.results_body.findChildren(ui.TeeTimeCard)
    expected_per_date = 1 if spec['incoming']=='empty' else 2
    check('Rendered exact cards match merged nonempty courses across dates', len(cards)==len(dates)*expected_per_date,
          [{'site':c.result.get('site_name'),'row':c.row} for c in cards])
    check('Pending controls do not replace submitted context', window.context==submitted)
    expected_a_minutes = 480 if spec['incoming']=='error' else 540
    check('Successful empty or failed-refresh fallback is consumed as prepared',
          all(c.result.get('site_name')!=A for c in cards) if spec['incoming']=='empty' else
          sum(c.result.get('site_name')==A and c.row['minutes']==expected_a_minutes for c in cards)==len(dates))
    if spec['incoming']=='empty':
        check('Checked-empty A remains a recorded feed without invented A tee times',
              all(next(r for r in f['merged']['results'] if r['site_name']==A)['decorated_rows']==[] for f in fixtures.values())
              and '2 availability feeds' in state['labels'], state['labels'])
    b_cards = [c for c in state['cards'] if c['site']==B]
    check('Carried B is visibly distinguished from newly checked data', bool(b_cards) and all(
          any(any(word in text.lower() for word in ['stale','2 hours','older observation','last checked'])
              for text in c['labels']) for c in b_cards), b_cards, known_gap=True)
    timer.stop()
    for card in cards:
        row, result = card.row, card.result
        name = result['site_name']
        source_url = row['source_url']
        row_date = parse_qs(urlsplit(source_url).query)['selectedDate'][0]
        button = next(b for b in card.findChildren(QPushButton) if b.text()=='BOOK')
        visible_date = QDate.fromString(row_date,'yyyy-MM-dd').toString('d MMMM yyyy')
        check('BOOK accessible label retains its own course/date/round', name in button.accessibleName()
              and visible_date in button.accessibleName() and f"{spec['holes']} holes" in button.accessibleName(), button.accessibleName())
        before = (len(report['browser_calls']), len(report['plans']), len(report['manual_choices']))
        window.results_scroll.ensureWidgetVisible(button)
        QApplication.processEvents()
        if spec['players']=='4':QTimer.singleShot(0, choose_manual)
        QTest.mouseClick(button, Qt.LeftButton)
        after = (len(report['browser_calls']), len(report['plans']), len(report['manual_choices']))
        check('Actual BOOK mouse click uses dated row URL instead of generic course URL', after[0]==before[0]+1
              and report['browser_calls'][-1]==source_url and source_url!=result['url'], report['browser_calls'][before[0]:])
        check('BOOK preserves submitted Any/manual or four-player plan after pending changes',
              (after[1:]==before[1:]) if spec['players']=='Any' else
              after[1]==before[1]+1 and after[2]==before[2]+1
              and report['plans'][-1]['arguments']['players']==4
              and report['plans'][-1]['arguments']['source_url']==source_url
              and report['plans'][-1]['arguments']['available_spots']==row['spots']
              and report['plans'][-1]['arguments']['tee_time']==row['time'])
        report['book_events'].append({'course':name,'row_date':row_date,'holes':spec['holes'],
                                     'submitted_players':spec['players'],'accessible_name':button.accessibleName(),
                                     'source_url':source_url,'fallback_url':result['url'],'counts_before':before,'counts_after':after})
    timer.start(10)
    check('Every plan remains navigation-only with no hold scripts', all(
          not p['temporary_hold_confirmed'] and not p['has_hold_script'] and not p['has_rollback_script']
          and p['automatic_actions']==['open_public_booking_page'] for p in report['plans']))
    check('Read-only Find and BOOK leave all prepared cache files byte-identical',
          all((cache.LOCAL_CACHE_DIR/p).read_bytes()==b for p,b in original_files.items()))
    check('No blocked provider, socket, booking-dialog or hold boundary was invoked', not report['blocked_calls'], report['blocked_calls'])
    check('Real cache worker ownership is released', idle())
    report['completed'] = True
    window._stop_deferred_timers()
    window.close()
    QApplication.instance().quit()
def tick():
    global condition
    try:
        if time.monotonic()>deadline:raise TimeoutError('Fixed 20-second controlled UI deadline')
        if condition is None or condition():condition=next(driver)
    except StopIteration:timer.stop()
    except Exception:
        report['execution_errors'].append(traceback.format_exc())
        timer.stop()
        window._stop_deferred_timers()
        window.close()
def attach(self):
    global window, driver, timer
    window=self
    controls()
    window.resize(1000,730)
    original_show(self)
    driver=steps()
    timer=QTimer(self)
    timer.timeout.connect(tick)
    timer.start(10)

with ExitStack() as guards:
    for target in ['socket.create_connection','socket.socket.connect','socket.socket.connect_ex','socket.getaddrinfo']:
        guards.enter_context(patch(target,side_effect=blocked(target)))
    guards.enter_context(patch.object(cache.urllib.request,'urlopen',side_effect=offline))
    guards.enter_context(patch.object(ui,'fetch_site_result',side_effect=blocked('live provider boundary')))
    guards.enter_context(patch.object(ui,'BookingAssistDialog',side_effect=blocked('BookingAssistDialog')))
    guards.enter_context(patch.object(ui,'build_booking_assist_plan',side_effect=record_plan))
    guards.enter_context(patch.object(ui.webbrowser,'open',side_effect=record_browser))
    guards.enter_context(patch.object(ui.QMessageBox,'information',side_effect=blocked('unexpected information dialog')))
    guards.enter_context(patch.object(ui.QMessageBox,'critical',side_effect=blocked('unexpected critical dialog')))
    guards.enter_context(patch.object(ui,'perth_today',return_value=QDate(2026,11,28)))
    guards.enter_context(patch.object(ui.GolfHub,'show',attach))
    guards.enter_context(patch('sys.excepthook',side_effect=lambda kind,value,tb:report['callback_errors'].append(str(value))))
    try:ui.main()
    except SystemExit as exc:report['main_exit_code']=exc.code
    except Exception:report['execution_errors'].append(traceback.format_exc())
    finally:
        check('No callback exception through main shutdown', not report['callback_errors'], report['callback_errors'])
        report['source_sha256_after']=source_hashes()
        check('Desktop and entire archive remain byte-identical', report['source_sha256']==report['source_sha256_after'])
        (out/'result.json').write_text(json.dumps(report,indent=2,default=str))
        print(json.dumps({'case':args.case,'completed':report['completed'],'checks':len(report['checks']),
                          'passed':sum(c['passed'] for c in report['checks']),
                          'failed':sum(not c['passed'] for c in report['checks']),
                          'execution_errors':report['execution_errors'],'callback_errors':report['callback_errors']}))
