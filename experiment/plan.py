#!/usr/bin/env python3
"""Generates the seeded run plan.

The same (project, repetition) pairs receive the same fault under all three strategies,
so no strategy faces an easier workload.
"""
import argparse
import json
import random

from inject import CATALOG

STRATEGIES = ["NO_RETRY", "NAIVE", "POLICY"]


def make_plan(projects, repetitions, fraction, seed):
    rng = random.Random(seed)
    pairs = [(p, r) for p in projects for r in range(1, repetitions + 1)]
    chosen = rng.sample(pairs, round(len(pairs) * fraction))
    categories = list(CATALOG)
    fault = {pair: categories[i % len(categories)] for i, pair in enumerate(chosen)}
    plan = [
        {"runId": f"s{seed}-{p}-r{r}-{s.lower()}", "strategy": s, "repetition": r,
         "injection": fault.get((p, r), "none"), "project": p}
        for p, r in pairs for s in STRATEGIES
    ]
    rng.shuffle(plan)  # spreads strategies over time
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects")
    parser.add_argument("--repetitions", type=int, default=10)
    parser.add_argument("--fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    with open(args.projects) as f:
        names = [p["name"] for p in json.load(f)]
    for row in make_plan(names, args.repetitions, args.fraction, args.seed):
        print(json.dumps(row))


if __name__ == "__main__":
    main()
