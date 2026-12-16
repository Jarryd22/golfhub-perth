import sys,json,subprocess,shutil,socket,hashlib
from pathlib import Path
from datetime import datetime,date,timedelta,timezone
from unittest.mock import patch
from contextlib import ExitStack
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2]);CASE=sys.argv[3];MODE=sys.argv[4] if len(sys.argv)>4 else 'pipeline'
OUT.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(ROOT))
from app import golfhub_core as core,shared_cache as cache
from scripts import prepare_weather_cache as prep,refresh_cache_shard as shard,build_cache_index as index
BASE='2026-12-16';STAMP='2026-12-16T00:00:00+00:00'
class Fixed(datetime):
 @classmethod
 def now(cls,tz=None):
  x=cls(2026,12,16,tzinfo=timezone.utc);return x.astimezone(tz) if tz else x.replace(tzinfo=None)
days=[(date.fromisoformat(BASE)+timedelta(days=i)).isoformat() for i in range(16)]
daily={'time':days,'weather_code':[0]*16,'temperature_2m_max':[20]*16,'temperature_2m_min':[10]*16,'precipitation_probability_max':[0]*16,'precipitation_sum':[0]*16,'wind_speed_10m_max':[5]*16}
for key in daily:
 if key!='time':daily[key][1]=0
if CASE=='high':daily['temperature_2m_max'][-1]=None
elif CASE=='low':daily['temperature_2m_min'][-1]=None
else:
 for key in daily:
  if key!='time':daily[key][-1]=None
calls=[];checks=[]
def check(name,value):checks.append({'name':name,'passed':bool(value)})
def fetch(url,*a,**k):
 assert MODE=='worker','Shard must not fetch weather'
 assert 'api.open-meteo.com/v1/forecast?' in url
 calls.append(url);return {'daily':daily}
def tee(site,day,holes):
 return {'site_name':site.name,'url':'https://fixture.invalid/course','hole_label':holes+' holes','error':None,'not_configured':False,'direct_booking':site.provider=='direct','weather':core.get_weather_for_date(site.weather_query,day,site.name),'decorated_rows':[{'minutes':540,'time':'9:00 am','spots':4,'source_url':f'https://fixture.invalid/{site.name}/{day}/{holes}'}]}
def invoke(module,args):
 with patch.object(sys,'argv',[module.__file__]+args):assert module.main()==0
realrun=subprocess.run
def worker(command,**kwargs):return realrun([sys.executable,__file__,str(ROOT),str(OUT),CASE,'worker'],**kwargs)
with ExitStack() as p:
 for target in ['socket.create_connection','socket.socket.connect','socket.getaddrinfo']:
  p.enter_context(patch(target,side_effect=AssertionError('No network allowed')))
 for m in [core,cache,prep,shard,index]:
  if hasattr(m,'datetime'):p.enter_context(patch.object(m,'datetime',Fixed))
 p.enter_context(patch.object(core,'geocode_location',return_value=(-31.9,115.9)))
 p.enter_context(patch.object(core,'fetch_json',side_effect=fetch))
 args=['--base-date',BASE,'--output',str(OUT/'weather.json'),'--workers','2']
 if MODE=='worker':
  invoke(prep,args+['--fetch-worker']);(OUT/'weather-requests.json').write_text(json.dumps(calls,indent=2));sys.exit(0)
 with patch.object(prep.subprocess,'run',side_effect=worker):invoke(prep,args)
 p.enter_context(patch.object(shard,'fetch_one',side_effect=tee))
 for offset in range(0,28,4):
  invoke(shard,['--base-date',BASE,'--start-offset',str(offset),'--days','4','--workers','2','--weather-cache',str(OUT/'weather.json'),'--output',str(OUT/'stage')])
 invoke(index,['--base-date',BASE,'--cache',str(OUT/'stage')])
 shutil.copytree(OUT/'stage',OUT/'publication'/'public'/'cache')
 artifact=json.loads((OUT/'weather.json').read_text());sites=core.load_sites(core.DATA_DIR/core.CONFIG_FILE);queries={s.weather_query for s in sites if s.weather_query}
 check('prepared scope',set(artifact['forecasts'])==queries)
 check('artifact timestamp',artifact['generated_at']==STAMP)
 check('valid 15 days preserved',all(all(d in f for d in days[:-1]) for f in artifact['forecasts'].values()))
 check('incomplete final day omitted',all(days[-1] not in f for f in artifact['forecasts'].values()))
 check('genuine zero preserved in artifact',all(f.get(days[1],{}).get('tmax')==0 and f.get(days[1],{}).get('tmin')==0 for f in artifact['forecasts'].values()))
 paths=sorted((OUT/'stage').glob('*/*.json'));check('56 snapshots',len(paths)==56)
 counts={'records':0,'final_weather_objects':0,'final_nulls':0,'genuine_zero_objects':0,'out_of_range_nulls':0,'false_all_zero_objects':0}
 integrity=times=scope=weather_equal=True
 for path in paths:
  s=json.loads(path.read_text());d=path.parent.name;h=path.stem;expected={x.name for x in sites if h in x.holes};scope &= {x['site_name'] for x in s['results']}==expected and s['date']==d and s['holes']==h
  times &= s['generated_at']==STAMP
  for r in s['results']:
   counts['records']+=1;w=r.get('weather');q=next(x.weather_query for x in sites if x.name==r['site_name'])
   integrity &= r['decorated_rows']==tee(next(x for x in sites if x.name==r['site_name']),d,h)['decorated_rows'] and not r['error']
   expected_weather=artifact['forecasts'][q].get(d) if q else None
   weather_equal &= (w is None and expected_weather is None) or (isinstance(w,dict) and all(w.get(k)==v for k,v in expected_weather.items()))
   if d==days[-1]:
    counts['final_weather_objects']+=w is not None;counts['final_nulls']+=w is None
    counts['false_all_zero_objects']+=bool(w is not None and all(w.get(k)==0 for k in ['tmax','tmin','wind','rain_mm','rain_chance']))
   if d==days[1]:counts['genuine_zero_objects']+=bool(w is not None and w['tmax']==0 and w['tmin']==0)
   if d>days[-1]:counts['out_of_range_nulls']+=w is None
 check('rows and dated round URLs intact',integrity);check('course date round scope',scope);check('snapshot timestamps',times);check('weather matches prepared artifact including timestamps',weather_equal)
 check('no final day placeholders',counts['final_weather_objects']==0)
 check('no out of horizon weather',counts['out_of_range_nulls']==sum(len([s for s in sites if h in s.holes]) for h in ['18','9'])*12)
 check('local publication byte identical',all((OUT/'publication'/'public'/'cache'/p.relative_to(OUT/'stage')).read_bytes()==p.read_bytes() for p in (OUT/'stage').rglob('*.json')))
 check('one request per query',len(json.loads((OUT/'weather-requests.json').read_text()))==len(queries))
 result={'case':CASE,'root':str(ROOT),'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),'counts':counts,'prepared_queries':len(queries),'timestamp':STAMP}
 (OUT/'result.json').write_text(json.dumps(result,indent=2));print(result)
