# fgd-experiment-analysis

CI runs and experimental data for the False-Green Detector study. No runs have been recorded yet.

| Path | Contents |
|---|---|
| `.github/workflows/` | CI workflow triggered by the orchestrator |
| `experiment_code/` | Fault injection, run planning and analysis |
| `config/` | Project list and known-flaky tests |
| `open-source-repo-experiments/` | Pilot plan, records and notes (not used in the paper) |
| `orchestrator-analysis/` | Study plan, records and tables |

The detector and Temporal orchestrator live in the False-Green-Detector repository.
Record their commit in `ENVIRONMENT.md` before each batch of runs.

## Decisions

Made before the study; do not change after seeing study results.

- **Flaky tests (option A):** the policy strategy does not retry a known flaky test. It stops after that attempt,
  flags the run as quarantined, and does not count it as true-green. Known flaky tests come from a separate
  calibration phase.
