"""Local integrity and behavior checks. Python 3.9+, standard library only."""
import importlib.util
import io
import json
import subprocess
import tempfile
import re
import sys
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "deskflow-design"
ARCHIVE = ROOT / "deskflow-design-2.0.zip"
spec = importlib.util.spec_from_file_location("idle_report", SKILL / "scripts/idle_report.py")
idle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(idle)


class Package(unittest.TestCase):
    def test_zip_matches_source(self):
        expected = {p.relative_to(ROOT).as_posix(): p for p in SKILL.rglob("*")
                    if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts}
        with zipfile.ZipFile(ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            self.assertCountEqual(archive.namelist(), expected.keys())
            for name, source in expected.items():
                self.assertFalse(source.is_symlink())
                self.assertEqual(archive.read(name), source.read_bytes())

    def test_references_reachable(self):
        seen = set()
        pending = [SKILL / "SKILL.md"]
        while pending:
            doc = pending.pop()
            if doc in seen:
                continue
            seen.add(doc)
            for url in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if url.startswith("https://"):
                    continue
                target = (doc.parent / url.split("#")[0]).resolve()
                self.assertIn(SKILL, target.parents)
                self.assertTrue(target.is_file(), target)
                if target.suffix == ".md":
                    pending.append(target)
        self.assertEqual(seen, set(SKILL.rglob("*.md")))


class Report(unittest.TestCase):
    def test_documented_example(self):
        checks = (SKILL / "references/performance.md").read_text(encoding="utf-8")
        data = checks.split("```csv\n", 1)[1].split("```", 1)[0]
        row, = idle.summarize(io.StringIO(data))
        self.assertEqual(row["加权CPU%"], .35)
        self.assertEqual(row["最高区间CPU%"], .6)
        self.assertEqual(row["时长秒"], 10)

    def table(self, rows):
        return io.StringIO(",".join(idle.FIELDS) + "\n" + rows)

    def test_unequal_duration_and_groups(self):
        data = self.table("A,全开1,8,1,4,1,1\nA,全开1,8,1,4,2,1\n"
                          "A,全开2,5,4,17,1,4\nA,基础1,5,0,,1,0\nB,全开1,5,7,2,1,7\n")
        full, base, other = idle.summarize(data)
        self.assertEqual(full["加权CPU%"], round(28 / 13, 3))
        self.assertEqual(full["加权唤醒/秒"], 9)
        self.assertEqual((full["轮数"], full["区间数"], full["峰值轮次"]), (2, 3, 2))
        self.assertIsNone(base["加权唤醒/秒"])
        self.assertEqual(other["加权CPU%"], 7)

    def test_reject_invalid_inputs(self):
        good = "A,live1,5,1,2,1,1\n"
        for bad in ("", good * 2, "A,live1,5,1,2,2,1\n", "A,live1,0,1,2,1,1\n",
                    "A,live1,5,NaN,2,1,1\n", "A,live1,5,1,2,1,-1\n",
                    good + "A,live1,5,3,2,2,1\n"):
            with self.subTest(rows=bad), self.assertRaises(ValueError):
                idle.summarize(self.table(bad))


class Layout(unittest.TestCase):
    header = "frame,target,x,y,w,h,hit\n"
    start = "0,1,40,20,28,28,1\n"

    def run_csv(self, data, *options, script="layout_report.py"):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            p = Path(temp) / "数据.csv"
            p.write_text(data, encoding="utf-8-sig")
            proc = subprocess.run([sys.executable, "-B", str(SKILL / "scripts" / script),
                                   str(p), *options], capture_output=True, timeout=10)
            self.assertEqual(p.read_text(encoding="utf-8-sig"), data)
            return proc

    def test_documented_hit_blocked_without_motion(self):
        doc = (SKILL / "references/checks.md").read_text(encoding="utf-8")
        case = doc.split("```csv\n", 1)[1].split("```", 1)[0]
        proc = self.run_csv(case)
        self.assertEqual(proc.returncode, 1)
        change, = json.loads(proc.stdout)["review"]
        self.assertTrue(change["hit_changed"])
        self.assertFalse(change["geometry_changed"])

    def test_controls_stable_unordered(self):
        proc = self.run_csv(self.header + self.start + "0,2,8,2,6,8,2\n1,2,8,2,6,8,2\n1,1,40,20,28,28,1\n")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout), {"frames": 2, "targets": 2, "review": []})

    def test_transient_drift_and_tolerance(self):
        case = self.header + self.start + "1,1,40.5,20,28,28,1\n2,1,40,20,28,28,1\n"
        proc = self.run_csv(case)
        self.assertEqual(proc.returncode, 1)
        record, = json.loads(proc.stdout)["review"]
        self.assertEqual((record["frame"], record["max_delta"]), (1, .5))
        self.assertFalse(record["hit_changed"])
        self.assertEqual(self.run_csv(case, "--tolerance", "0.5").returncode, 0)

    def test_wrong_command_even_with_tolerance(self):
        proc = self.run_csv(self.header + self.start + "1,1,41,20,28,28,2\n", "--tolerance", "2")
        self.assertEqual(proc.returncode, 1)
        self.assertTrue(json.loads(proc.stdout)["review"][0]["hit_changed"])

    def test_reject_incomplete_and_invalid(self):
        for tail in ("", self.start, "1,2,1,1,2,2,2", "2,1,2,3,4,4,1", "1,1,nan,2,3,4,1",
                     "1,1,1,2,0,1,1", "1,1,1,2,3,4,1,SECRET", "1,SECRET,1,2,3,4,1"):
            with self.subTest(tail=tail):
                proc = self.run_csv(self.header + self.start + tail)
                self.assertEqual(proc.returncode, 2)
                self.assertNotIn(b"SECRET", proc.stdout + proc.stderr)

    def test_idle_reject_extra_column_and_redact(self):
        for data in (",".join(idle.FIELDS) + ",SECRET\n", ",".join(idle.FIELDS) + "\nA,live1,1,SECRET,1,1,1\n"):
            proc = self.run_csv(data, script="idle_report.py")
            self.assertEqual(proc.returncode, 2)
            self.assertNotIn(b"SECRET", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
