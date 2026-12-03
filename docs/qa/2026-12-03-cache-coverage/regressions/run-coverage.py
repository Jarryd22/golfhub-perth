"""Run one frozen external coverage class against an explicitly chosen source tree."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from datetime import datetime, timezone

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, required=True)
parser.add_argument("--test-file", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--child", action="store_true")
args = parser.parse_args()
args.root = args.root.resolve()
args.test_file = args.test_file.resolve()
args.output = args.output.resolve()
args.output.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(args.root))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes():
    return {str(path.relative_to(args.root)): sha(path) for path in (args.root / "app").glob("*.py")}


if args.child:
    spec = importlib.util.spec_from_file_location("cache_coverage_regressions", args.test_file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    class RecordedResult(unittest.TextTestResult):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self.successful_methods = []
            self.subtests = []

        def addSuccess(self, test):
            self.successful_methods.append(test.id())
            super().addSuccess(test)

        def addSubTest(self, test, subtest, err):
            self.subtests.append({"method": test.id(), "subtest": str(subtest), "passed": err is None})
            super().addSubTest(test, subtest, err)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.CacheCourseCoverageTests)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    payload = {"run": result.testsRun, "successful_methods": result.successful_methods,
               "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
               "failure_ids": [str(test) for test, _ in result.failures],
               "error_ids": [str(test) for test, _ in result.errors], "subtests": result.subtests,
               "test_sha256": sha(args.test_file), "source_sha256": source_hashes()}
    (args.output / "result.json").write_text(json.dumps(payload, indent=2) + "\n")
    sys.exit(0 if result.wasSuccessful() else 1)

before = source_hashes()
record = {"started_at_utc": datetime.now(timezone.utc).isoformat(), "root": str(args.root),
          "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.root, text=True).strip(),
          "status_before": subprocess.check_output(["git", "status", "--short"], cwd=args.root, text=True),
          "test_file": str(args.test_file), "test_sha256": sha(args.test_file),
          "runner_sha256": sha(Path(__file__)), "source_sha256_before": before,
          "timeout_seconds": 60, "scope": "Offline Qt source-widget regression class; external boundaries blocked in fixture"}
command = [sys.executable, "-X", "faulthandler", str(Path(__file__).resolve()), "--child", "--root", str(args.root),
           "--test-file", str(args.test_file), "--output", str(args.output)]
record["command"] = command
env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONPATH=str(args.root))
with (args.output / "tests.log").open("w") as log:
    try:
        run = subprocess.run(command, cwd=args.root, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=60)
        record["exit_code"] = run.returncode
    except subprocess.TimeoutExpired:
        record["exit_code"] = 124
        record["timeout"] = True
record["source_sha256_after"] = source_hashes()
record["source_unchanged"] = before == record["source_sha256_after"]
record["test_unchanged"] = record["test_sha256"] == sha(args.test_file)
record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
record["log_sha256"] = sha(args.output / "tests.log")
record["status_after"] = subprocess.check_output(["git", "status", "--short"], cwd=args.root, text=True)
result_file = args.output / "result.json"
if result_file.exists():
    record["result"] = json.loads(result_file.read_text())
(args.output / "summary.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({"exit_code": record["exit_code"], "source_unchanged": record["source_unchanged"],
                  "test_unchanged": record["test_unchanged"], "run": record.get("result", {}).get("run"),
                  "failures": record.get("result", {}).get("failures"), "errors": record.get("result", {}).get("errors")}))
sys.exit(record["exit_code"])
