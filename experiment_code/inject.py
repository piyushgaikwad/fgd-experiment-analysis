#!/usr/bin/env python3
"""Applies one fault from the fixed catalog to an evidence directory."""
import argparse
import json
import os
import shutil
from pathlib import Path


def missing_test_evidence(root, artifact):
    shutil.rmtree(root / "artifacts" / "reports", ignore_errors=True)


def log_exit_inconsistency(root, artifact):
    # What an error-swallowing wrapper leaves behind: a failure in the log, exit code 0.
    with open(root / "logs" / "ci.log", "a") as log:
        log.write("ERROR: step failed; continuing\n")


def artifact_integrity(root, artifact):
    path = root / "artifacts" / artifact
    stat = path.stat()
    os.truncate(path, stat.st_size // 2)
    os.utime(path, (stat.st_atime, stat.st_mtime))


def cache_induced(root, artifact):
    # An output restored from cache: a reported hit and a timestamp older than the run.
    (root / "cache" / "metadata.json").write_text(json.dumps({"hit": True}))
    path = root / "artifacts" / artifact
    old = path.stat().st_mtime - 86400
    os.utime(path, (old, old))


def provenance_mismatch(root, artifact):
    path = root / "artifacts" / "provenance.json"
    data = json.loads(path.read_text())
    data["commit"] = "0" * 40
    path.write_text(json.dumps(data))


CATALOG = {
    "missing_test_evidence": missing_test_evidence,
    "log_exit_inconsistency": log_exit_inconsistency,
    "artifact_integrity": artifact_integrity,
    "cache_induced": cache_induced,
    "provenance_mismatch": provenance_mismatch,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("category", choices=CATALOG)
    parser.add_argument("--artifact", required=True)
    args = parser.parse_args()
    needs_artifact = args.category in ("artifact_integrity", "cache_induced", "provenance_mismatch")
    if needs_artifact and not (args.evidence / "artifacts" / args.artifact).is_file():
        print("no artifact was produced; fault not applied")
        return
    CATALOG[args.category](args.evidence, args.artifact)


if __name__ == "__main__":
    main()
