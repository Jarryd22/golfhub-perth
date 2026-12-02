"""Read-only local evidence reconciliation; never imports application code or runs tests."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone

BASE = "b800958434d72f4c0107b4750fdda0eda5382ce8"
BRANCH = "fix/desktop-future-observation-20261202"
ORIGINAL = Path("/workspace/golfhub-perth")
BASELINE = Path("/workspace/golfhub-20261127/docs/qa/2026-11-27-subset-freshness/original-checkout.json")
PRIOR = {
    "20261127": "934ef94cd422616d12800be79e3539598b9404de",
    "20261128": "35b35d797c24d37174f272870209f4efbbdd5eac",
    "20261129": "8198afad08f4cf6297c2a143d37484d44387d09f",
    "20261130": "305523bffe8d92cb74258269757b8c59e48fc091",
    "20261201": BASE,
}
SOURCE_FIELDS = {
    "source_sha256": "app/qt_golfhub_app.py",
    "ui_source_sha256": "app/qt_golfhub_app.py",
    "observation_source_sha256": "app/cache_observations.py",
    "cache_source_sha256": "app/shared_cache.py",
    "core_source_sha256": "app/golfhub_core.py",
    "shard_source_sha256": "scripts/refresh_cache_shard.py",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args],
        text=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
    )


def state(root):
    return {
        "path": str(root), "head": git(root, "rev-parse", "HEAD").strip(),
        "tree": git(root, "rev-parse", "HEAD^{tree}").strip(),
        "branch": git(root, "branch", "--show-current").strip(),
        "status": git(root, "status", "--porcelain=v1", "--untracked-files=all"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/workspace/golfhub-20261202"))
    parser.add_argument("--aggregate-summary", type=Path)
    parser.add_argument("--source-field", action="append", default=[], metavar="FIELD=RELATIVE_PATH")
    parser.add_argument("--expected-head", default=BASE)
    parser.add_argument("--require-clean", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(Path("/workspace/scratch")):
        parser.error("Audit output must remain under /workspace/scratch")
    root = args.root.resolve()
    baseline = json.loads(BASELINE.read_text())
    original = state(ORIGINAL)
    original["reference"] = {"path": str(BASELINE), "sha256": sha(BASELINE)}
    original["head_match"] = original["head"] == baseline["head"]
    original["status_match"] = original["status"] == baseline["status"]
    original["file_checks"] = {
        name: {"expected": digest, "actual": sha(ORIGINAL / name)}
        for name, digest in baseline["files"].items()
    }
    prior = []
    for day, head in PRIOR.items():
        record = state(Path("/workspace/golfhub-" + day))
        record.update(expected_head=head, head_match=record["head"] == head, clean=not record["status"])
        prior.append(record)
    workflows = {}
    for path in sorted((root / ".github/workflows").glob("*.yml")):
        relative = str(path.relative_to(root))
        old = subprocess.check_output(
            ["git", "-C", str(root), "show", BASE + ":" + relative],
            env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
        )
        workflows[relative] = {"sha256": sha(path), "unchanged_from_PR37": path.read_bytes() == old}
    archive = root / ".github/alerts-runtime.zip"
    archive_digest = sha(archive)
    candidate = state(root)
    checks = {
        "original_head_status_preserved": original["head_match"] and original["status_match"],
        "original14files_preserved": len(original["file_checks"]) == 14 and all(x["expected"] == x["actual"] for x in original["file_checks"].values()),
        "five_prior_worktrees_clean_exact": all(x["head_match"] and x["clean"] for x in prior),
        "all5workflows_unchanged": len(workflows) == 5 and all(x["unchanged_from_PR37"] for x in workflows.values()),
        "archive_unchanged": archive_digest == "63d7b944607ff8ce29f293adb64d647cbb6636f227da63971c0c1a181cfdaf30",
        "candidate_expected_head": candidate["head"] == args.expected_head,
        "candidate_branch": candidate["branch"] == BRANCH,
    }
    if args.require_clean:
        checks["candidate_clean"] = not candidate["status"]
    aggregate = None
    if args.aggregate_summary:
        summary_path = args.aggregate_summary.resolve()
        summary = json.loads(summary_path.read_text())
        mapping = dict(SOURCE_FIELDS)
        for option in args.source_field:
            field, relative = option.split("=", 1)
            mapping[field] = relative
        unknown = [k for k, v in summary.items() if isinstance(v, str) and (k == "source_sha256" or k.endswith("_source_sha256")) and k not in mapping]
        if unknown:
            parser.error("Supply --source-field for aggregate fields: " + ", ".join(unknown))
        sources = {field: {"path": relative, "expected": summary[field], "actual": sha(root / relative)} for field, relative in mapping.items() if field in summary}
        tests = {name: {"expected": digest, "actual": sha(root / "tests" / name)} for name, digest in summary["regression_sha256"].items()}
        modules = []
        for item in summary["modules"]:
            log = summary_path.parent / item["log"]
            results = re.findall(r"^QA_RESULT (.+)$", log.read_text(), re.M)
            result = json.loads(results[0]) if len(results) == 1 else None
            match = result is not None and all(result[k] == item[k] for k in ("run", "failures", "errors", "skipped"))
            modules.append({**item, "log_sha256": sha(log), "qa_result": result, "matches_summary": match})
        checks.update(
            all_source_hashes_match=bool(sources) and all(x["expected"] == x["actual"] for x in sources.values()),
            all_test_hashes_match=bool(tests) and all(x["expected"] == x["actual"] for x in tests.values()),
            all_module_records_pass=bool(modules) and all(x["matches_summary"] and x["exit_code"] == 0 and not any(x[k] for k in ("failures", "errors", "skipped")) for x in modules),
        )
        aggregate = {"summary_path": str(summary_path), "summary_sha256": sha(summary_path), "source_hashes": sources, "test_hashes": tests, "modules": modules, "method_count": sum(x["run"] for x in modules), "module_count": len(modules)}
    report = {
        "schema_version": 1, "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Read-only git/file/hash and saved-result comparison. No tests, app imports, remote calls, fetch, workflow trigger or worktree writes.",
        "helper_sha256": sha(Path(__file__)), "candidate": candidate,
        "original_checkout": original, "prior_worktrees": prior, "workflows": workflows,
        "archive_sha256": archive_digest, "aggregate": aggregate, "checks": checks,
        "all_checks_pass": all(checks.values()),
        "scope_limits": "Saved runner exit codes and log records are reconciled, not independently reexecuted. Workflow byte changes require a fresh static trigger review. Native/installed-device and live-service claims are excluded.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"output": str(output), "sha256": sha(output), "all_checks_pass": report["all_checks_pass"], "checks": checks}))
    return 0 if report["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
