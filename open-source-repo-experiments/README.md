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
  config/projects.json open-source-repo-experiments/plan-all.jsonl open-source-repo-experiments/records.jsonl
```

## Naming

Each pilot run has a `runId` of the form `pilot-<number>-<repo>`, for example `pilot-001-commons-csv`.
The number is three digits and increases with every run, including reruns, so an ID is never reused.

| Path | Contents |
|---|---|
| `open-source-repo-experiments/evidence/temporal/<runId>.json` | Temporal workflow history |
| `open-source-repo-experiments/evidence/<runId>-a<attempt>/` | `evidence.tar.gz` and `fgd_stdout.json` for one CI attempt |

## Notes

- `dayjs` was replaced by `yargs-parser` during the pilot. At its latest commit a test passes only while New York is
  on daylight saving time, and at the earlier commit we tried, Jest exited 1 with our command although all tests passed.
  Its pilot runs stay in the records.

## Local injection test

    python3 open-source-repo-experiments/recheck.py <fgd.jar> --inject-all

Takes one successful run of each configured project, checks that its saved evidence is
TRUE_GREEN, then applies each of the five faults to a copy. A case counts as detected only
if the expected signal appears. Results go to `local_injection.jsonl`. No CI runs are made.

## 60-run trial (`s60-`)

A separate batch comparing the three strategies, stored with the pilot files. IDs have the form
`s<seed>-<repo>-r<repeat>-<strategy>`; the plan is `plan60.jsonl`. Run 10 at a time
(`PARALLEL=10`). The injected flaky test is listed as known-flaky for every project, in place
of a calibration phase.

