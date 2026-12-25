"""tests/run.py: every file is run, in a folder of its own, and one that fails is told and ends the whole with 1."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALONE = "import os, time\n\ndef test_it():\n    os.close(os.open('taken', os.O_CREAT | os.O_EXCL))\n    time.sleep(1)\n    os.unlink('taken')\n"


class Run(unittest.TestCase):
    def test_each_file_runs_alone_in_its_folder_and_a_fault_is_told(self):
        with tempfile.TemporaryDirectory() as place:
            tests = Path(place) / "tests"
            tests.mkdir()
            (tests / "run.py").write_bytes((ROOT / "tests/run.py").read_bytes())
            (tests / "test-times.json").write_text(json.dumps({"tests/test_b.py": 99}))
            for name in "abcd":
                (tests / f"test_{name}.py").write_text(ALONE)
            go = lambda: subprocess.run([sys.executable, "tests/run.py", "2"], cwd=place, capture_output=True, text=True, timeout=100)
            right = go()
            self.assertEqual((right.returncode, right.stdout.splitlines()[-1].partition(",")[0]), (0, "4 passed in 4 files"), right.stdout)
            (tests / "test_c.py").write_text("def test_it():\n    assert 1 == 2\n")
            (tests / "test_d.py").write_text("import nothing_like_this\n")
            wrong = go()
            self.assertEqual((wrong.returncode, wrong.stdout.splitlines()[-2:]), (1, ["FAILED tests/test_c.py", "FAILED tests/test_d.py"]), wrong.stdout)
            self.assertIn("assert 1 == 2", wrong.stdout)


if __name__ == "__main__":
    unittest.main()
