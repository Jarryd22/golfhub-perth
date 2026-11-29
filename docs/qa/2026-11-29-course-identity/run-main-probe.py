"""Actual app startup/download entrypoint with malformed course identities."""
import argparse
from pathlib import Path
import os
import sys
import subprocess
import tempfile
import json
import hashlib

CASES = ['valid', 'local_list', 'local_dict', 'shared_list', 'shared_dict']
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--case',choices=CASES)
a=p.parse_args();root=a.root.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
if not a.case:
    report={'root':str(root),'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'cases':[]}
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix='golfhub-identity-main-') as runtime:
            env=dict(os.environ,LOCALAPPDATA=runtime,TEMP=runtime,TMP=runtime,XDG_CACHE_HOME=runtime,
                     QT_QPA_PLATFORM='offscreen',PYTHONDONTWRITEBYTECODE='1',PYTHONUNBUFFERED='1')
            command=[sys.executable,'-X','faulthandler',str(Path(__file__).resolve()),'--root',str(root),'--output',str(out/case),'--case',case]
            try:
                run=subprocess.run(command,cwd=root,env=env,text=True,capture_output=True,timeout=30)
                (out/case/'stdout.log').write_text(run.stdout);(out/case/'stderr.log').write_text(run.stderr)
                row={'case':case,'command':command,'exit_code':run.returncode}
            except subprocess.TimeoutExpired as exc:
                (out/case/'timeout.log').write_text(str(exc)+'\n'+str(exc.stdout)+'\n'+str(exc.stderr))
                row={'case':case,'command':command,'timeout':True}
            if (out/case/'result.json').exists():row['result']=json.loads((out/case/'result.json').read_text())
            report['cases'].append(row)
    checks=[c for r in report['cases'] for c in r.get('result',{}).get('checks',[])]
    report['counts']={'cases':len(CASES),'assertions':len(checks),'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),
                      'execution_errors':sum(r.get('exit_code')!=0 or not r.get('result',{}).get('completed') or bool(r.get('result',{}).get('execution_errors')) or r.get('result',{}).get('main_exit_code')!=0 for r in report['cases'])}
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['counts']));sys.exit(bool(report['counts']['execution_errors']))

from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime,timedelta,timezone
import io
import time
import traceback
from unittest.mock import patch
sys.path.insert(0,str(root))
from PySide6.QtCore import QDate,QTimer
from PySide6.QtWidgets import QApplication,QLabel
from app import shared_cache as cache
from app import qt_golfhub_app as ui

case=a.case;D='2026-11-30'
e={'case':case,'checks':[],'callback_errors':[],'execution_errors':[],'shared_requests':[],
   'blocked_calls':[],'completed':False,'source_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['app/shared_cache.py','app/qt_golfhub_app.py']}}
def result(minutes):
    return {'site_name':'Araluen','url':'https://example.invalid/booking','hole_label':'18 holes','weather':None,'error':None,
            'decorated_rows':[{'time':'8:00 am' if minutes==480 else '9:00 am','minutes':minutes,'spots':4,'source_url':'https://example.invalid/row'}]}
saved=cache.make_snapshot(D,'18',[result(480)]);saved['generated_at']=(datetime.now(timezone.utc)-timedelta(hours=2)).isoformat()
shared=cache.make_snapshot(D,'18',[result(540)])
bad={'site_name':[] if case.endswith('list') else {},'decorated_rows':[],'error':None}
if case.startswith('local'):saved['results'].append(bad)
if case.startswith('shared'):shared['results'].append(bad)
path=cache.local_snapshot_path(D,'18');path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(saved),encoding='utf-8');before=path.read_bytes()
(out/'inputs.json').write_text(json.dumps({'saved':saved,'shared':shared},indent=2))
def fetch(request,**kwargs):
    e['shared_requests'].append(request.full_url)
    return io.BytesIO(json.dumps(shared).encode())
def block(label):
    def call(*args,**kwargs):
        e['blocked_calls'].append(label);raise AssertionError('Blocked '+label)
    return call
def check(name,ok,actual=None):e['checks'].append({'name':name,'passed':bool(ok),'actual':actual})
window=None;timer=None;original_show=ui.GolfHub.show;started=time.monotonic()
def tick():
    try:
        elapsed=time.monotonic()-started
        if elapsed>20:raise TimeoutError('20-second main journey deadline')
        idle=window.cache_thread is None and window.scan_thread is None
        # Baseline startup errors strand the normal100ms timer; inspect that stable state.
        if not idle or elapsed<0.35 or not(e['shared_requests'] or e['callback_errors']):return
        timer.stop()
        e['state']={'header':window.header_status.text(),'status':window.status.text(),
                    'labels':[x.text() for x in window.results_body.findChildren(QLabel)],
                    'last_results':deepcopy(window.last_results),'saved_after':json.loads(path.read_text())}
        expected=480 if case.startswith('shared') else 540
        rows=[r for item in window.last_results for r in item.get('decorated_rows',[])]
        check('Startup schedules exactly one actual shared-cache request',len(e['shared_requests'])==1,e['shared_requests'])
        check('Usable expected row displayed after completion',len(rows)==1 and rows[0]['minutes']==expected,rows)
        check('Expected data source shown',window.header_status.text().startswith('SAVED CACHE' if case.startswith('shared') else 'SHARED CACHE'),window.header_status.text())
        if case.startswith('shared'):check('Rejected malformed download preserves original saved bytes',path.read_bytes()==before)
        else:check('Healthy downloaded snapshot becomes valid saved cache',json.loads(path.read_text())==shared)
        check('Workers release normal ownership',idle)
        check('No external/booking boundary invoked',e['blocked_calls']==[],e['blocked_calls'])
        window.grab().save(str(out/'terminal.png'))
        e['completed']=True
        window._stop_deferred_timers();window.close();QApplication.instance().quit()
    except Exception:
        e['execution_errors'].append(traceback.format_exc());timer.stop();window._stop_deferred_timers();window.close()
def attach(self):
    global window,timer
    window=self;self.set_all(False)
    next(r for r in self.course_rows if r.site.name=='Araluen').check.setChecked(True)
    self.date.setDate(QDate(2026,11,30));self.players.setCurrentText('4');original_show(self)
    timer=QTimer(self);timer.timeout.connect(tick);timer.start(10)
with ExitStack() as stack:
    for target in ['socket.create_connection','socket.socket.connect','socket.socket.connect_ex','socket.getaddrinfo','webbrowser.open']:
        stack.enter_context(patch(target,side_effect=block(target)))
    stack.enter_context(patch.object(cache.urllib.request,'urlopen',side_effect=fetch))
    stack.enter_context(patch.object(ui,'fetch_site_result',side_effect=block('live provider')))
    stack.enter_context(patch.object(ui,'BookingAssistDialog',side_effect=block('hold dialog')))
    stack.enter_context(patch.object(ui.GolfHub,'show',attach))
    stack.enter_context(patch.object(ui,'perth_today',return_value=QDate(2026,11,29)))
    stack.enter_context(patch('sys.excepthook',side_effect=lambda *args:e['callback_errors'].append(str(args[1]))))
    try:ui.main()
    except SystemExit as exc:e['main_exit_code']=exc.code
    except Exception:e['execution_errors'].append(traceback.format_exc())
    finally:
        check('Qt callbacks remain exception-free through shutdown',e['callback_errors']==[],e['callback_errors'])
        (out/'result.json').write_text(json.dumps(e,indent=2)+'\n')
        print(json.dumps({'case':case,'passed':sum(c['passed'] for c in e['checks']),'failed':sum(not c['passed'] for c in e['checks']),'completed':e['completed']}))
