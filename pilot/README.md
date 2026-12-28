# Pilot

These runs check that the pipeline works. They are not study data.

## First run

Needs the workflow pushed to the default branch, and GITHUB_TOKEN set in your terminal.

```bash
temporal server start-dev            # in a separate terminal

cd /Users/piyush/dev/False-Green-Detector
./gradlew :fgd-verification-v2:jar :orchestrator:installDist
export HARNESS_REPO=piyushgaikwad/fgd-experiment-analysis HARNESS_REF=main
export FGD_JAR="$(ls /Users/piyush/dev/False-Green-Detector/fgd-verification-v2/build/libs/*.jar)"

cd /Users/piyush/dev/fgd-experiment-analysis
/Users/piyush/dev/False-Green-Detector/orchestrator/build/install/orchestrator/bin/orchestrator \
  config/projects.json pilot/plan.jsonl pilot/records.jsonl
```
