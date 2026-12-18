"""Run offline after generating public/. No access to the live site is needed."""
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from catalogue import PROJECTS, PUBLIC, ROOT, safe_url, validate
from check import Page
from layout import layout


def tree(root):
    return {p.relative_to(root).as_posix(): sha256(p.read_bytes()).digest()
            for p in root.rglob("*") if p.is_file()}


class PortalTests(unittest.TestCase):
    def test_rebuild_from_sources(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            for name in ("tools", "src"):
                shutil.copytree(ROOT / name, folder / name, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(ROOT / "site.json", folder / "site.json")
            subprocess.run([sys.executable, "tools/build.py"], cwd=directory, check=True,
                           env={**os.environ, "PYTHONHASHSEED": "77"})
            self.assertEqual(tree(PUBLIC), tree(folder / "public"))

    def test_unpublishable(self):
        for change in ({"private": True}, {"visibility": "private"}, {"public": False},
                       {"fork": True}, {"repo": "RufusTheDwarf"}, {"slug": "../bad"},
                       {"category": "bogus"}, {"repo": PROJECTS[1]["repo"].upper()},
                       {"section": "//example.org"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate([{**PROJECTS[0], **change}, *PROJECTS[1:]])
        with self.assertRaises(ValueError):
            validate(PROJECTS + [PROJECTS[0]])

    def test_asset_paths(self):
        for change in ("../../site.json", "bad?name", 'file" onclick="x', "//elsewhere"):
            projects = deepcopy(PROJECTS)
            p = next(row for row in projects if row.get("downloads"))
            p["downloads"][0]["asset"] = change
            with self.assertRaises(ValueError):
                validate(projects)

    def test_external_addresses(self):
        for url in ("//example.org", "javascript:alert(1)", "https://user@example.org",
                    "https://example.org/\npath", "http://insecure.invalid"):
            with self.assertRaises(ValueError):
                safe_url(url)

    def test_json_and_html_escaping(self):
        title = '</script><img src=x onerror="test()">'
        html = layout("/test/", title, title, "<h1>Test</h1>")
        self.assertNotIn(title, html)
        parsed = Page()
        parsed.feed(html)
        self.assertEqual(parsed.meta["description"], title)
        self.assertEqual(parsed.ld[0]["@graph"][1]["description"], title)

    def test_policy_scope(self):
        common, lab = (PUBLIC / "_headers").read_text().split("/lab/*")
        for text in (common, lab):
            self.assertIn("object-src 'none'", text)
            self.assertIn("frame-ancestors 'none'", text)
            self.assertNotIn("'unsafe-inline'", text)
            self.assertNotIn("'unsafe-eval'", text)
        self.assertNotIn("worker-src data:", common)
        self.assertIn("worker-src data:", lab)


if __name__ == "__main__":
    unittest.main()
