import io,json,tempfile,unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from scripts import refresh_cache_shard as s

class GateDiagnosticsTests(unittest.TestCase):
 def run_shard(self,errors):
  sites=[SimpleNamespace(name='Course'+str(i),provider='miclub',holes=['18','9'],domain='fixture.invalid') for i in range(3)]
  def fetch(site,day,holes):
   i=sites.index(site)
   return {'site_name':site.name,'error':errors[i],'decorated_rows':[],'hole_label':holes+' holes'}
  with tempfile.TemporaryDirectory() as d:
   output=io.StringIO();failure=None
   with patch.object(s,'load_sites',return_value=sites),patch.object(s,'fetch_one',side_effect=fetch) as network,patch('sys.argv',['shard','--base-date','2026-12-23','--start-offset','0','--days','1','--output',d]),redirect_stdout(output):
    try:s.main()
    except RuntimeError as e:failure=str(e)
   return output.getvalue(),failure,network.call_count,{p.name:json.loads(p.read_text()) for p in Path(d).rglob('*.json')}
 def test_failure_diagnostics_are_sanitized_and_gate_still_blocks(self):
  text,error,calls,files=self.run_shard(['HTTP Error 403: https://secret.invalid/?token=PRIVATE','timed out; password=PRIVATE',None])
  self.assertIn('Health gate diagnostics:',text)
  self.assertIn('http_403',text);self.assertIn('timeout',text)
  for secret in ['PRIVATE','secret.invalid','password','Course']:self.assertNotIn(secret,text)
  self.assertIn('1/3 live providers succeeded; 2 required',error)
  self.assertEqual(calls,3);self.assertEqual(files,{})
 def test_success_keeps_publication_shape_and_request_count(self):
  text,error,calls,files=self.run_shard([None,None,None])
  self.assertIsNone(error);self.assertNotIn('Health gate diagnostics:',text)
  self.assertEqual(calls,6);self.assertEqual(set(files),{'9.json','18.json'})
  for holes,p in files.items():
   self.assertEqual(p['holes'],holes[:-5]);self.assertEqual(len(p['results']),3)
   self.assertEqual(p['health']['fresh_live_successes'],3)
 def test_unknown_errors_are_not_echoed(self):
  text,error,calls,files=self.run_shard(['secret arbitrary text',{'token':'PRIVATE'},None])
  self.assertIn('other',text);self.assertNotIn('PRIVATE',text);self.assertNotIn('arbitrary',text)
