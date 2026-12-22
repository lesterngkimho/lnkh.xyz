import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402


class Copy(unittest.TestCase):
    def copy(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(build.ROOT, tmp, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(".git", ".superpowers", "__pycache__"))
        return Path(tmp)


class BuildTests(Copy):
    def test_outputs_match_committed_files(self):
        for path, text in build.build().items():
            self.assertEqual((build.ROOT / path).read_text(encoding="utf-8"), text, path)

    def test_check_reports_hand_edit(self):
        tmp = self.copy()
        self.assertEqual(build.main(["--check", "--root", str(tmp)]), 0)
        with (tmp / "about/index.html").open("a", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(build.main(["--check", "--root", str(tmp)]), 1)

    def test_missing_content_stops_build(self):
        tmp = self.copy()
        (tmp / "src/pages/about/en.html").unlink()
        with self.assertRaises(SystemExit) as e:
            build.build(tmp)
        self.assertIn("src/pages/about/en.html", str(e.exception))


if __name__ == "__main__":
    unittest.main()
