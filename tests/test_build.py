import json
import re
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

    def test_pages_are_paired(self):
        out = build.build()
        en, ms = out["about/index.html"], out["ms/about/index.html"]
        self.assertIn('<html lang="ms"', ms)
        self.assertIn('href="/ms/about/" lang="ms" hreflang="ms">Bahasa Malaysia<', en)
        self.assertIn('href="/about/" lang="en" hreflang="en">English<', ms)
        for page in (en, ms):
            for code, url in (("en", "/about/"), ("ms", "/ms/about/"), ("x-default", "/about/")):
                self.assertIn(f'<link rel="alternate" hreflang="{code}" href="https://lnkh.xyz{url}">', page)
        self.assertIn('<link rel="canonical" href="https://lnkh.xyz/ms/about/">', ms)

    def test_malay_links_stay_in_malay(self):
        pages = {k: v for k, v in build.build().items() if k.startswith("ms/")}
        self.assertEqual(len(pages), 7)
        for path, page in pages.items():
            body = re.sub(r'<(li|a) class="(nav-lang|lang-link)".*?</(li|a)>', "", page.split("<body>")[1])
            for href in re.findall(r'href="(/[^"]*)"', body):
                ok = href.startswith(("/ms/", "/assets/")) or (
                    href.startswith(("/games/simplesudoku/", "/games/simplesos/")) and href.endswith(("privacy/#ms", "terms/#ms")))
                self.assertTrue(ok, f"{path}: {href}")

    def test_string_files_have_same_keys(self):
        load = lambda lang: json.loads((build.ROOT / f"src/strings/{lang}.json").read_text(encoding="utf-8"))
        self.assertEqual(set(load("en")), set(load("ms")))

    def test_sitemap_lists_both(self):
        self.assertIn("<loc>https://lnkh.xyz/ms/about/</loc>", build.build()["sitemap.xml"])

    def test_legal_pages_are_bilingual(self):
        out = build.build()
        for name in [f"{game}/{doc}" for game in ("simplesudoku", "simplesos") for doc in ("privacy", "terms")]:
            page = out[f"games/{name}/index.html"]
            for piece in ('id="en"', 'id="ms"', 'href="#ms" lang="ms" data-lang-jump', "/assets/js/lang.js",
                          "versi bahasa Inggeris akan diguna pakai"):
                self.assertIn(piece, page)
            self.assertNotIn(f"ms/games/{name}/index.html", out)
            malay = page.split('id="ms"')[1].split("</section>")[0]
            for href in re.findall(r'href="(/[^"]*)"', malay):
                self.assertTrue(href.startswith("/ms/"), f"{name}: {href}")

    def test_malay_privacy_wording_keeps_english_meaning(self):
        for game in ("simplesudoku", "simplesos"):
            page = build.build()[f"games/{game}/privacy/index.html"]
            self.assertNotIn("tidak sengaja", page)  # reads as "accidentally", not "not knowingly"
            self.assertIn("secara sedar", page)
            self.assertNotIn("dirahsiakan identitinya", page)  # "identity kept secret", not "anonymised"
            self.assertIn("dianonimkan", page)


if __name__ == "__main__":
    unittest.main()
