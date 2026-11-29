"""Run the same external identity suite against a specified source checkout."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, required=True)
parser.add_argument("--test-file", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
root, test_file, out = args.root.resolve(), args.test_file.resolve(), args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
code = '''import importlib.util, json, sys, unittest
from unittest.mock import patch
sys.dont_write_bytecode = True
sys.path.insert(0, '.')
def blocked(*args, **kwargs): raise AssertionError('Nov29 identity regression: network/browser action blocked')
class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.successful_methods = []
        self.subtests = []
    def addSuccess(self, test):
        self.successful_methods.append(test.id())
        super().addSuccess(test)
    def addSubTest(self, test, subtest, err):
        self.subtests.append({'method': test.id(), 'subtest': str(subtest), 'passed': err is None})
        super().addSubTest(test, subtest, err)
with patch('socket.create_connection', blocked), patch('socket.socket.connect', blocked), patch('socket.socket.connect_ex', blocked), patch('socket.getaddrinfo', blocked), patch('socket.gethostbyname', blocked), patch('webbrowser.open', blocked), patch('webbrowser.open_new', blocked), patch('webbrowser.open_new_tab', blocked), patch('urllib.request.urlopen', blocked):
    spec = importlib.util.spec_from_file_location('test_cache_course_identity', sys.argv[1])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    print('QA_RESULT', json.dumps({'run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'skipped': len(result.skipped), 'successful_methods': result.successful_methods, 'subtests': result.subtests, 'failure_ids': [str(t) for t, _ in result.failures], 'error_ids': [str(t) for t, _ in result.errors], 'skip_reasons': [(str(t), reason) for t, reason in result.skipped]}), flush=True)
    sys.exit(not result.wasSuccessful())
'''
tracked = subprocess.check_output(["git", "ls-files", "app", "tests", "scripts", ".github/workflows"], cwd=root, text=True).splitlines()
hashes = {name: sha(root / name) for name in tracked if (root / name).is_file()}
archive = root / ".github/alerts-runtime.zip"
with zipfile.ZipFile(archive) as bundle:
    contract_bytes = bundle.read("app/cache_schema.py")
report = {
    "started_at_utc": datetime.now(timezone.utc).isoformat(),
    "source_root": str(root),
    "code_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
    "status_before": subprocess.check_output(["git", "status", "--short"], cwd=root, text=True),
    "runner_command": [sys.executable, str(Path(__file__).resolve()), "--root", str(root), "--test-file", str(test_file), "--output", str(out)],
    "runner_sha256": sha(Path(__file__)),
    "test_file": str(test_file), "test_sha256": sha(test_file),
    "source_sha256": hashes,
    "archive_sha256": sha(archive),
    "archived_cache_schema_sha256": hashlib.sha256(contract_bytes).hexdigest(),
    "python": sys.version, "platform": sys.platform,
    "module_timeout_seconds": 60,
    "scope": "External synthetic cache-boundary unittest suite; actual desktop shared_cache module, isolated filesystem before imports, no UI/native device/provider/worker/booking/delivery tests. ZIP member read for provenance only, never imported or executed.",
}
command = [sys.executable, "-B", "-X", "faulthandler", "-c", code, str(test_file)]
report["test_command"] = command
report["cwd"] = str(root)
log_path = out / "tests.log"
with tempfile.TemporaryDirectory(prefix="golfhub-nov29-identity-") as runtime:
    overrides = {"QT_QPA_PLATFORM": "offscreen", "LOCALAPPDATA": runtime, "XDG_CACHE_HOME": runtime,
                 "TMP": runtime, "TEMP": runtime, "TMPDIR": runtime, "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    report["environment_overrides"] = overrides
    try:
        with log_path.open("w") as stream:
            run = subprocess.run(command, cwd=root, env=dict(os.environ, **overrides), stdout=stream,
                                 stderr=subprocess.STDOUT, timeout=60)
        report["exit_code"] = run.returncode
    except subprocess.TimeoutExpired:
        report["exit_code"] = None
        report["timeout"] = True
match = re.search(r"^QA_RESULT (.+)$", log_path.read_text(), re.MULTILINE)
if match:
    report.update(json.loads(match[1]))
report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
report["log_sha256"] = sha(log_path)
report["status_after"] = subprocess.check_output(["git", "status", "--short"], cwd=root, text=True)
report["tracked_files_changed"] = [name for name, before in hashes.items() if not (root / name).is_file() or sha(root / name) != before]
report["archive_unchanged"] = sha(archive) == report["archive_sha256"]
report["test_unchanged"] = sha(test_file) == report["test_sha256"]
report["successful"] = report.get("exit_code") == 0 and report.get("run", 0) > 0 and not report["tracked_files_changed"] and report["archive_unchanged"] and report["test_unchanged"]
(out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({key: report[key] for key in ("code_commit", "test_sha256", "run", "failures", "errors", "skipped", "exit_code", "tracked_files_changed", "successful") if key in report}), flush=True)
sys.exit(not report["successful"])
