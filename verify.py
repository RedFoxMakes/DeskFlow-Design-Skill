"""Local integrity and behavior checks. Python 3.9+, standard library only."""
import importlib.util
import io
import re
import sys
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "deskflow-design"
ARCHIVE = ROOT / "deskflow-design.zip"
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
        checks = (SKILL / "references/checks.md").read_text(encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
