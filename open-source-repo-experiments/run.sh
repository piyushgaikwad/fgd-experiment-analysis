#!/usr/bin/env bash
# Runs every planned pilot run not yet recorded, then saves its files under open-source-repo-experiments/.
# Needs: a Temporal server on localhost:7233 and GITHUB_TOKEN in the environment.
set -u
cd "$(dirname "$0")/.."
FGD_REPO="${FGD_REPO:-$PWD/../False-Green-Detector}"
: "${GITHUB_TOKEN:?export GITHUB_TOKEN first}"
export HARNESS_REPO="${HARNESS_REPO:-piyushgaikwad/fgd-experiment-analysis}" HARNESS_REF="${HARNESS_REF:-main}"
export FGD_JAR="$(ls "$FGD_REPO"/fgd-verification-v2/build/libs/*.jar)"

"$FGD_REPO/orchestrator/build/install/orchestrator/bin/orchestrator" \
  config/projects.json open-source-repo-experiments/plan-all.jsonl open-source-repo-experiments/records.jsonl open-source-repo-experiments/known_flaky.json
status=$?
python3 open-source-repo-experiments/collect.py
[ $status -eq 0 ] || echo "Orchestrator stopped early (exit $status). Fix the error above and run again."
exit $status
