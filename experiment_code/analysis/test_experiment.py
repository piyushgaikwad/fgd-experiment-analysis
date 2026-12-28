import json
import os
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyze  # noqa: E402
import inject  # noqa: E402
import plan  # noqa: E402


def record(run_id, strategy="NO_RETRY", status="success", verdict="TRUE_GREEN", signals=(), seconds=10):
    return {"runId": run_id, "project": "p", "commit": "c", "strategy": strategy, "injection": "none",
            "ciStatus": status, "fgdVerdict": verdict, "signals": list(signals), "attempts": 1,
            "runnerSeconds": seconds, "ttvsSeconds": 1.0, "quarantined": False, "failedTests": []}


class PlanTest(unittest.TestCase):
    def test_size_seed_and_fairness(self):
        rows = plan.make_plan([f"p{i}" for i in range(20)], 10, 0.2, 7)
        self.assertEqual(600, len(rows))
        self.assertEqual(120, sum(r["injection"] != "none" for r in rows))
        self.assertEqual(rows, plan.make_plan([f"p{i}" for i in range(20)], 10, 0.2, 7))
        faults = {}
        for r in rows:
            faults.setdefault((r["project"], r["repetition"]), set()).add(r["injection"])
        self.assertTrue(all(len(v) == 1 for v in faults.values()))
        self.assertEqual({24}, set(Counter(r["injection"] for r in rows if r["injection"] != "none").values()))


class RecoverablePlanTest(unittest.TestCase):
    def test_recoverable_faults_do_not_overlap_evidence_faults(self):
        rows = plan.make_plan([f"p{i}" for i in range(20)], 10, 0.2, 7, transient=0.1, flaky=0.05)
        counts = Counter(r["injection"] for r in rows)
        self.assertEqual(60, counts["transient_error"])
        self.assertEqual(30, counts["flaky_test"])
        self.assertEqual(120, sum(counts[c] for c in inject.CATALOG))


class InjectTest(unittest.TestCase):
    def test_each_fault_changes_the_evidence(self):
        for name, apply in inject.CATALOG.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for d in ("artifacts/reports", "logs", "cache"):
                    (root / d).mkdir(parents=True)
                (root / "artifacts/a.jar").write_bytes(b"x" * 100)
                (root / "artifacts/provenance.json").write_text('{"commit":"abc"}')
                (root / "logs/ci.log").write_text("ok\n")
                (root / "cache/metadata.json").write_text('{"hit":false}')

                def snapshot():
                    return {str(p): (p.stat().st_size, int(p.stat().st_mtime), p.read_bytes())
                            if p.is_file() else None for p in root.rglob("*")}

                os.utime(root / "artifacts/a.jar", (1_000_000, 1_000_000))
                before = snapshot()
                apply(root, "a.jar")
                self.assertNotEqual(before, snapshot())


class AnalyzeTest(unittest.TestCase):
    def test_rates(self):
        result = analyze.analyze([
            record("1"),
            record("2", verdict="FALSE_GREEN", signals=["MISSING_LOG"]),
            record("3", status="failure", verdict="NOT_APPLICABLE"),
            record("4", strategy="NAIVE", seconds=30),
        ])
        self.assertAlmostEqual(100 / 3, result["table6"]["NO_RETRY"]["tg"])
        self.assertEqual(50, result["table6"]["NO_RETRY"]["fg"])
        self.assertEqual(3, result["table6"]["NAIVE"]["cor"])
        self.assertEqual(1, result["table5"]["Log-exit code inconsistency"]["count"])
        json.dumps(result)

    def test_rejects_duplicates(self):
        with self.assertRaises(ValueError):
            analyze.analyze([record("1"), record("1")])


if __name__ == "__main__":
    unittest.main()
