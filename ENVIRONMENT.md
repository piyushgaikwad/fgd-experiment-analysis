# Environment

Fill in before each batch of runs.

## Pilot batch (pilot-001 to pilot-037)

| Item | Value |
|---|---|
| Detector and orchestrator commit | Not fixed: uncommitted working tree on top of `d56cbb2` |
| FGD jar SHA-256 | `eade5e8c…` (20 runs, before the log-rule change), `133f088c…` (17 runs) |
| Harness commits (this repo) | `bd20566` (22 CI attempts), `00f904f` (4), `f871e81` (14) |
| Temporal | CLI 1.11.0, Server 1.33.0, UI 2.61.0; Java SDK 1.25.2 |
| Orchestrator and FGD host | macOS 27.3.1, JDK 24 (build 24+36); code targets Java 21; Gradle 9.0.0 |
| Runner type and count | GitHub-hosted, one job per CI attempt, runs started one at a time |
| Runner OS | `ubuntu-latest` |
| JDK on runner | Temurin 21 (exact build not recorded) |
| Python on runner | 3.14.4 |
| Node on runner | `lts/*` (exact version not recorded) |
| Go on runner | Runner default, not pinned (age downloaded go1.27.0; others not recorded) |
| Date range | 2026-12-27 (Pacific); 2026-12-28 03:25 UTC onward |

Before the study: commit both repos, pin the runner image and tool versions, and
print the versions in the CI log so they are recorded.
