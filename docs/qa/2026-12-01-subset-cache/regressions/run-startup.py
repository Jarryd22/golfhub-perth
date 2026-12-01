"""Run only the requested startup module, offline and separately."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--test-file", type=Path, required=True)
args = parser.parse_args()
root, out = args.root.resolve(), args.output.resolve()
test_file = args.test_file.resolve()
out.mkdir(parents=True, exist_ok=True)
modules = ["test_startup_cache.py"]
code = '''import importlib.util, json, sys, unittest
from unittest.mock import patch
sys.path[:0] = ['.', 'tests']
def blocked(*args, **kwargs): raise AssertionError('Dec1 subset merge QA: networking/browser action blocked')
with patch('socket.create_connection', blocked), patch('socket.socket.connect', blocked), patch('socket.socket.connect_ex', blocked), patch('socket.getaddrinfo', blocked), patch('socket.gethostbyname', blocked), patch('webbrowser.open', blocked):
    spec = importlib.util.spec_from_file_location('test_startup_cache', sys.argv[1])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    from tests.qt_test_support import cleanup_qt_widgets
    cleanup_qt_widgets()
    print('QA_RESULT', json.dumps({'run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'skipped': len(result.skipped), 'failure_ids': [str(t) for t, _ in result.failures], 'error_ids': [str(t) for t, _ in result.errors], 'skip_reasons': [(str(t), reason) for t, reason in result.skipped]}), flush=True)
    sys.exit(not result.wasSuccessful())
'''
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
tracked = subprocess.check_output(["git", "ls-files", "app", "tests", ".github/workflows", "scripts"], cwd=root, text=True).splitlines()
tracked_hashes = {name: sha(root / name) for name in tracked if (root / name).is_file()}
report = {
    "started_at_utc": datetime.now(timezone.utc).isoformat(),
    "source_root": str(root),
    "code_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
    "status_before": subprocess.check_output(["git", "status", "--short"], cwd=root, text=True),
    "runner_command": [sys.executable, str(Path(__file__).resolve()), "--root", str(root), "--output", str(out), "--test-file", str(test_file)],
    "runner_sha256": sha(Path(__file__)),
    "python": sys.version,
    "pyside6": importlib.metadata.version("PySide6"),
    "platform": sys.platform,
    "module_timeout_seconds": 60,
    "source_sha256": {name: value for name, value in tracked_hashes.items() if name.startswith("app/")},
    "selected_test_sha256": {str(test_file): sha(test_file)},
    "tracked_readonly_sha256": tracked_hashes,
    "scope": "One startup test module including two new regression methods and one intentional persisted-metadata oracle update; separate Linux offscreen subprocesses with per-module isolated writable cache/temp directories and blocked sockets/DNS/browser. No lifecycle/cache_close module, full aggregate, live providers/bookings/notifications or installed-device checks.",
    "modules": [],
}
for module in modules:
    log_path = out / module.replace(".py", ".log")
    command = [sys.executable, "-X", "faulthandler", "-c", code, str(test_file)]
    entry = {"module": module, "command": command, "cwd": str(root), "log": log_path.name,
             "started_at_utc": datetime.now(timezone.utc).isoformat()}
    with tempfile.TemporaryDirectory(prefix="golfhub-dec1-startup-") as runtime:
        overrides = {"QT_QPA_PLATFORM": "offscreen", "LOCALAPPDATA": runtime,
                     "XDG_CACHE_HOME": runtime, "TMP": runtime, "TEMP": runtime,
                     "TMPDIR": runtime, "PYTHONUNBUFFERED": "1"}
        env = dict(os.environ, **overrides)
        entry["environment_overrides"] = overrides
        try:
            with log_path.open("w") as stream:
                run = subprocess.run(command, cwd=root, env=env, stdout=stream,
                                     stderr=subprocess.STDOUT, timeout=60)
            entry["exit_code"] = run.returncode
        except subprocess.TimeoutExpired:
            entry["exit_code"] = None
            entry["timeout"] = True
        log = log_path.read_text()
        match = re.search(r"^QA_RESULT (.+)$", log, re.MULTILINE)
        if match:
            entry.update(json.loads(match[1]))
        entry["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        entry["log_sha256"] = sha(log_path)
    report["modules"].append(entry)
    (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: entry[key] for key in ("module", "exit_code", "run", "failures", "errors", "skipped") if key in entry}), flush=True)
report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
report["status_after"] = subprocess.check_output(["git", "status", "--short"], cwd=root, text=True)
report["tracked_files_changed"] = [name for name, before in tracked_hashes.items() if not (root / name).is_file() or sha(root / name) != before]
report["totals"] = {key: sum(item.get(key, 0) for item in report["modules"]) for key in ("run", "failures", "errors", "skipped")}
report["successful"] = all(item.get("exit_code") == 0 and not item.get("timeout") and item.get("run", 0) > 0 for item in report["modules"]) and not report["tracked_files_changed"]
(out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({"totals": report["totals"], "successful": report["successful"], "tracked_files_changed": report["tracked_files_changed"]}), flush=True)
sys.exit(not report["successful"])
