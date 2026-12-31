import contextlib
import io
import json
import tempfile
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from app import golfhub_core as core
from app.shared_cache import make_snapshot
from scripts import refresh_cache_shard as shard

DAY = '2027-01-02'
GATE = '<html><title>Sign in &#183; Cloudflare Access</title><body>This MiClub site is not open to the public yet. Members: it will open soon, please check back later. BODY_CANARY</body></html>'
EMPTY = '<html><title>Public timesheet</title><body>No available times</body></html>'
POPULATED = '<html><body><div>9:00 am</div><div>Available</div><div>Available</div><div>Available</div><div>Available</div></body></html>'
ERROR = 'MiClub public availability is inaccessible (access gate)'


def site(name='Target', provider='miclub', domain='target.fixture.invalid'):
    return core.Site(name, domain, {h: core.HoleOption('1', fee_group_id='2') for h in ('9', '18')}, provider=provider)


class Response(io.BytesIO):
    def __init__(self, body, url='https://target.fixture.invalid/public'):
        super().__init__(body.encode()); self.headers = Message(); self.headers['Content-Type'] = 'text/html; charset=utf-8'; self.url = url
    def geturl(self):
        return self.url


class MiClubAccessTests(unittest.TestCase):
    def fetch(self, body, final_url='https://target.fixture.invalid/public', target=None):
        with patch.object(core, 'get_weather_for_date', return_value=None), patch.object(core.urllib.request, 'urlopen', return_value=Response(body, final_url)) as request:
            result = core.fetch_site_result(target or site(), DAY, '18', None, None, None)
        self.assertEqual(request.call_count, 1)
        return result

    def test_200_access_gates_are_errors_without_raw_page_or_redirect(self):
        for body, url in [(GATE, 'https://tenant.cloudflareaccess.com/login?token=URL_CANARY'),
                          (GATE, 'https://target.fixture.invalid/public'),
                          ('<title>Sign in - Cloudflare Access</title>', 'https://target.fixture.invalid/public'),
                          ('<p>This MiClub site is not open to the public yet.</p>', 'https://target.fixture.invalid/public'),
                          ('<p>Access</p>', 'https://tenant.cloudflareaccess.com/login?token=URL_CANARY')]:
            with self.subTest(body=body[:15], redirected='cloudflareaccess.com' in url):
                result = self.fetch(body, url)
                self.assertEqual(result['error'], ERROR)
                self.assertEqual(result['decorated_rows'], [])
                self.assertNotIn('CANARY', json.dumps(result, default=str))
                self.assertFalse(result['not_configured'])
                self.assertFalse(shard.is_transient_transport_error(result['error']))

    def test_public_populated_empty_and_benign_redirect_remain_successful(self):
        for body, count in [(POPULATED, 1), (EMPTY, 0), ('<title>Public timesheet</title><p>Sign in to manage bookings</p>', 0)]:
            with self.subTest(count=count, body=body[:25]):
                result = self.fetch(body, 'https://public.fixture.invalid/redirected')
                self.assertIsNone(result['error']); self.assertEqual(len(result['decorated_rows']), count)

    def test_http_error_remains_error_without_retry(self):
        with patch.object(core, 'get_weather_for_date', return_value=None), patch.object(core.urllib.request, 'urlopen', side_effect=HTTPError('https://target.fixture.invalid', 503, 'Unavailable', {}, None)) as request:
            result = core.fetch_site_result(site(), DAY, '9', None, None, None)
        self.assertIn('503', result['error']); self.assertEqual(request.call_count, 1)

    def test_quick18_fetch_path_is_not_reclassified(self):
        with patch.object(core.urllib.request, 'urlopen', return_value=Response(GATE, 'https://tenant.cloudflareaccess.com/login')) as request:
            self.assertEqual(core.fetch_site_text(site(provider='quick18'), 'https://target.fixture.invalid'), GATE)
        self.assertEqual(request.call_count, 1)

    def test_wembley_calendar_gate_is_not_debug_saved(self):
        with patch.object(core, 'get_weather_for_date', return_value=None), patch.object(core.urllib.request, 'urlopen', return_value=Response(GATE)), patch.object(core, 'save_debug_html') as debug:
            result = core.fetch_site_result(site(domain='www.wembleygolf.com.au'), DAY, '18', None, None, None)
        self.assertEqual(result['error'], ERROR); debug.assert_not_called()

    def test_wembley_session_rejects_gate_at_either_response(self):
        for gate_first in (True, False):
            with self.subTest(gate_first=gate_first):
                responses = [Response(GATE), Response(EMPTY)] if gate_first else [Response(EMPTY), Response(GATE)]
                with patch.object(core.urllib.request, 'build_opener') as build:
                    build.return_value.open.side_effect = responses
                    with self.assertRaisesRegex(RuntimeError, 'MiClub public availability is inaccessible'):
                        core.fetch_site_text(site(domain='www.wembleygolf.com.au'), 'https://www.wembleygolf.com.au/public')
                    self.assertEqual(build.return_value.open.call_count, 1 if gate_first else 2)

    def run_shard(self, body, all_gated=False):
        target = site(); sites = [target] if all_gated else [target, site('Good A', domain='a.fixture.invalid'), site('Good B', domain='b.fixture.invalid')]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); fallback = root/'prior'; output = root/'out'; (fallback/DAY).mkdir(parents=True)
            for holes in ('18', '9'):
                old = make_snapshot(DAY, holes, [dict(site_name='Target', url='https://target.fixture.invalid/old', hole_label=holes+' holes', error=None, decorated_rows=[dict(minutes=480, time='8:00 am', spots=4, source_url='https://target.fixture.invalid/old?date='+DAY)])]); old['generated_at']='2026-12-31T00:00:00+00:00'
                (fallback/DAY/(holes+'.json')).write_text(json.dumps(old))
            def response(req, **kwargs):
                return Response(body if req.host=='target.fixture.invalid' else EMPTY, 'https://tenant.cloudflareaccess.com/login?token=URL_CANARY' if req.host=='target.fixture.invalid' and body==GATE else req.full_url)
            log=io.StringIO()
            with patch.object(shard,'load_sites',return_value=sites), patch.object(core,'get_weather_for_date',return_value=None), patch.object(core.urllib.request,'urlopen',side_effect=response) as request, patch('sys.argv',['refresh','--start-offset','0','--days','1','--base-date',DAY,'--output',str(output),'--fallback',str(fallback)]), contextlib.redirect_stdout(log):
                if all_gated:
                    with self.assertRaisesRegex(RuntimeError, 'Health gate failed'):
                        shard.main()
                    self.assertEqual(list(output.rglob('*.json')), [])
                    self.assertEqual(request.call_count, 1)
                    return
                self.assertEqual(shard.main(), 0)
            self.assertEqual(request.call_count, 6)
            self.assertNotIn('CANARY', log.getvalue())
            return [json.loads((output/DAY/(h+'.json')).read_text()) for h in ('18','9')]

    def test_shard_gate_preserves_prior_good_rows_as_stale(self):
        for payload in self.run_shard(GATE):
            target=next(r for r in payload['results'] if r['site_name']=='Target')
            self.assertTrue(target.get('stale')); self.assertEqual(target['stale_reason'], ERROR)
            self.assertEqual(target['decorated_rows'][0]['time'], '8:00 am')
            self.assertEqual(target['stale_since'], '2026-12-31T00:00:00+00:00')
            self.assertEqual(payload['health']['fresh_live_successes'], 2)
            self.assertEqual(payload['health']['stale_fallbacks'], 1)
            self.assertEqual(payload['health']['transient_retries'], 0)
            self.assertNotIn('CANARY', json.dumps(payload))

    def test_shard_genuine_empty_clears_prior_row(self):
        for payload in self.run_shard(EMPTY):
            target=next(r for r in payload['results'] if r['site_name']=='Target')
            self.assertIsNone(target['error']); self.assertFalse(target.get('stale'))
            self.assertEqual(target['decorated_rows'], [])
            self.assertEqual(payload['health']['fresh_live_successes'], 3)
            self.assertEqual(payload['health']['stale_fallbacks'], 0)

    def test_all_gated_still_blocks_publication(self):
        self.run_shard(GATE, all_gated=True)

if __name__ == '__main__':
    unittest.main()
