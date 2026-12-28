#!/usr/bin/env python3
"""Saves each recorded pilot run's evidence, FGD output and Temporal history under open-source-repo-experiments/.

Run from the repository root. Safe to repeat: existing files are kept.
"""
import json
import shutil
import subprocess
from pathlib import Path

pilot, work = Path("open-source-repo-experiments"), pilot / "ci-run-artifacts"
records = pilot / "records.jsonl"
for line in records.read_text().splitlines() if records.exists() else []:
    record = json.loads(line)
    run_id = record["runId"]
    for attempt in record["ciAttempts"]:
        name = f"{run_id}-a{attempt['attempt']}"
        for file in ("evidence.tar.gz", "fgd_stdout.json"):
            source, target = work / name / file, pilot / "evidence" / name / file
            if source.exists() and not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        if not (pilot / "evidence" / name / "evidence.tar.gz").exists():
            print(f"MISSING evidence for {name}")
    history = pilot / "evidence" / "temporal" / f"{run_id}.json"
    if not history.exists():
        history.parent.mkdir(parents=True, exist_ok=True)
        shown = subprocess.run(["temporal", "workflow", "show", "-w", run_id, "--output", "json"],
                               capture_output=True, text=True)
        if shown.returncode == 0:
            history.write_text(shown.stdout)
        else:
            print(f"MISSING history for {run_id}: {shown.stderr.strip()}")
    print(f"{run_id:32} ci={record['ciStatus']:8} fgd={record['fgdVerdict']:15} {','.join(record['signals'])}")
