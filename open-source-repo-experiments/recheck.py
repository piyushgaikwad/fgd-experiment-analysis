#!/usr/bin/env python3
"""Re-runs FGD on saved pilot evidence, without new CI runs.

Writes open-source-repo-experiments/recheck.jsonl; records.jsonl keeps the original verdicts.
Optional --inject adds each fault to a copy of one saved run (local test only).
--inject-all does the same on one clean run of every configured project.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, "experiment_code")
import inject  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("jar", type=Path)
parser.add_argument("--inject", metavar="RUN_ID", help="test all faults on this run")
parser.add_argument("--inject-all", action="store_true", help="test all faults on every project")
args = parser.parse_args()

pilot = Path("open-source-repo-experiments")
jar = args.jar.resolve()
sha = hashlib.sha256(jar.read_bytes()).hexdigest()
projects = {p["name"]: p for p in json.load(open("config/projects.json"))}
records = [json.loads(line) for line in open(pilot / "records.jsonl")]


def verify(record, fault=None):
    tar = pilot / "evidence" / f"{record['runId']}-a{record['attempts']}" / "evidence.tar.gz"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        subprocess.run(["tar", "-xzf", tar.resolve(), "-C", root], check=True)
        # The artifact name comes from the evidence itself: project settings may have changed since.
        artifact = next(f.name for f in (root / "artifacts").iterdir()
                        if f.is_file() and f.name != "provenance.json" and f.suffix != ".sha256")
        if fault:
            inject.CATALOG[fault](root, artifact)
        run = subprocess.run(
            ["java", "-jar", jar, "--commit", record["commit"], "--test-report", "reports",
             "--required", f"provenance.json,{artifact}", "--require-provenance",
             "--run-start", (root / "run-start.txt").read_text().strip()],
            cwd=root, capture_output=True, text=True)
        if run.returncode not in (0, 2):
            raise RuntimeError(f"{record['runId']}: FGD exit {run.returncode}: {run.stderr}")
        return json.loads(run.stdout)


EXPECTED = {
    "missing_test_evidence": "MISSING_TEST_REPORT",
    "log_exit_inconsistency": "LOG_EXIT_CODE_INCONSISTENCY",
    "artifact_integrity": "CORRUPT_ARTIFACT",
    "cache_induced": "CACHE_SANITY_FAIL",
    "provenance_mismatch": "PROVENANCE_MISMATCH",
}


def clean_run(name):
    """Latest successful, uninjected run of a project whose saved evidence passes FGD."""
    for r in reversed(records):
        if r["project"] == name and r["ciStatus"] == "success" \
                and r["injection"] in (None, "", "none"):
            if verify(r)["verdict"] != "TRUE_GREEN":
                raise RuntimeError(f"{r['runId']}: unmodified evidence is not TRUE_GREEN")
            return r
    raise RuntimeError(f"{name}: no successful clean run")


if args.inject_all:
    clean = [clean_run(name) for name in projects]
    out, cases = pilot / "local_injection.jsonl", [(r, f) for r in clean for f in inject.CATALOG]
elif args.inject:
    record = next(r for r in records if r["runId"] == args.inject)
    out, cases = pilot / "local_injection.jsonl", [(record, f) for f in inject.CATALOG]
else:
    out, cases = pilot / "recheck.jsonl", [(r, None) for r in records if r["ciStatus"] == "success"]

with open(out, "w") as sink:
    for record, fault in cases:
        result = verify(record, fault)
        row = {"runId": record["runId"], "injection": fault or record["injection"],
               "originalVerdict": record["fgdVerdict"], "verdict": result["verdict"],
               "signals": result["signals"], "fgdJarSha256": sha}
        if args.inject or args.inject_all:
            row["detected"] = EXPECTED[fault] in result["signals"]
        sink.write(json.dumps(row) + "\n")
        print(f"{row['runId']:28} {row['injection']:24} {row['originalVerdict']:12}-> "
              f"{row['verdict']:12} {','.join(row['signals'])}")
