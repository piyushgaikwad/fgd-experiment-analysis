#!/usr/bin/env python3
"""Computes Tables 3-7 from run records. Every number comes from the records file."""
import argparse
import json
from collections import Counter, defaultdict
from statistics import median

STRATEGIES = ["NO_RETRY", "NAIVE", "POLICY"]
# Table 1 order. A run with signals from several categories is counted once, in the first.
CATEGORIES = [
    ("Missing test evidence", {"MISSING_TEST_REPORT", "EMPTY_TEST_REPORT", "TESTS_NOT_EXECUTED"}),
    ("Log-exit code inconsistency", {"LOG_EXIT_CODE_INCONSISTENCY", "MISSING_LOG", "TESTS_FAILED"}),
    ("Artifact integrity failure", {"MISSING_ARTIFACT", "EMPTY_ARTIFACT", "CORRUPT_ARTIFACT"}),
    ("Cache-induced failure", {"CACHE_SANITY_FAIL"}),
    ("Provenance mismatch", {"PROVENANCE_MISMATCH"}),
]


def pct(part, whole):
    return 100 * part / whole if whole else None


def category(record):
    for name, signals in CATEGORIES:
        if signals & set(record["signals"]):
            return name
    raise ValueError(f"unmapped signals in {record['runId']}: {record['signals']}")


def successes(records):
    return [r for r in records if r["ciStatus"] == "success"]


def false_greens(records):
    return [r for r in successes(records) if r["fgdVerdict"] == "FALSE_GREEN"]


def analyze(records):
    ids = Counter(r["runId"] for r in records)
    duplicates = [i for i, n in ids.items() if n > 1]
    if duplicates:
        raise ValueError(f"duplicate run records: {duplicates[:5]}")

    ci_failure = {"transient_error", "flaky_test", "broken_test"}
    sources = {"natural": [r for r in records if r["injection"] == "none"],
               "injected": [r for r in records if r["injection"] not in ci_failure | {"none"}],
               "ci_failure": [r for r in records if r["injection"] in ci_failure],
               "combined": records}
    total_success = len(successes(records))
    table3 = {name: {"runs": len(rows), "ci_success": len(successes(rows)),
                     "false_green": len(false_greens(rows)),
                     "fg_rate": pct(len(false_greens(rows)), len(successes(rows))),
                     "share_of_all_successes": pct(len(false_greens(rows)), total_success)}
              for name, rows in sources.items()}

    by_source = {name: Counter(category(r) for r in false_greens(sources[name]))
                 for name in ("natural", "injected")}
    table4 = {name: {s: by_source[s][name] for s in by_source} for name, _ in CATEGORIES}

    combined = Counter(category(r) for r in false_greens(records))
    total_fg = sum(combined.values())
    table5 = {name: {"count": combined[name], "share_of_fg": pct(combined[name], total_fg),
                     "share_of_ci_success": pct(combined[name], total_success)}
              for name, _ in CATEGORIES}

    baseline = sum(r["runnerSeconds"] for r in records if r["strategy"] == "NO_RETRY")
    baseline_runs = sum(r["strategy"] == "NO_RETRY" for r in records)
    table6, table7 = {}, {}
    for strategy in STRATEGIES:
        rows = [r for r in records if r["strategy"] == strategy]
        if not rows:
            continue
        green = sum(r["fgdVerdict"] == "TRUE_GREEN" for r in successes(rows))
        # Mean cost per logical run, relative to no-retry.
        cor = (sum(r["runnerSeconds"] for r in rows) / len(rows)) / (baseline / baseline_runs) \
            if baseline else None
        tg = pct(green, len(rows))
        table6[strategy] = {
            "runs": len(rows), "tg": tg,
            "fg": pct(len(false_greens(rows)), len(successes(rows))),
            "amplification": sum(r["attempts"] - 1 for r in rows) / len(rows),
            "cor": cor,
            "ttvs_median_s": median(r["ttvsSeconds"] for r in rows),
            "quarantine_rate": pct(sum(r["quarantined"] for r in rows), len(rows)),
        }
        table7[strategy] = {"cor": cor, "tg": tg,
                            "cptg": cor / (tg / 100) if cor is not None and tg else None}
    return {"table3": table3, "table4": table4, "table5": table5, "table6": table6, "table7": table7}


def known_flaky(records):
    """Tests seen failing on a commit that also passed. Use calibration records only."""
    passed = {(r["project"], r["commit"]) for r in successes(records)}
    flaky = defaultdict(set)
    for r in records:
        if (r["project"], r["commit"]) in passed:
            flaky[r["project"]].update(r["failedTests"])
    return {project: sorted(tests) for project, tests in flaky.items() if tests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records")
    parser.add_argument("--flaky-out", help="write the known-flaky list from these records")
    args = parser.parse_args()
    with open(args.records) as f:
        records = [json.loads(line) for line in f if line.strip()]
    if args.flaky_out:
        with open(args.flaky_out, "w") as f:
            json.dump(known_flaky(records), f, indent=2)
    print(json.dumps(analyze(records), indent=2))


if __name__ == "__main__":
    main()
