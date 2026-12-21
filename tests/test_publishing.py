"""Run with python3 -m unittest discover -s tests (Hugo on PATH)."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET


class PublishingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.site = Path(temp.name) / "site"
        self.output = Path(temp.name) / "output"
        root = Path(__file__).resolve().parents[1]
        for directory in ("assets", "content", "layouts", "static"):
            shutil.copytree(root / directory, self.site / directory)
        shutil.copy(root / "hugo.toml", self.site)

    def article(self, slug, front_matter, body="Opening paragraph."):
        path = self.site / "content" / "writing" / (slug + ".md")
        path.write_text(f'---\ntitle: "{slug}"\n{front_matter}\n---\n\n{body}\n')

    def build(self, *args, success=True):
        result = subprocess.run(
            [os.environ.get("HUGO", "hugo"), "--source", self.site,
             "--destination", self.output, "--cleanDestinationDir", *args],
            capture_output=True, text=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, "Hugo accepted an undated article")
        return result.stdout + result.stderr

    def test_undated_writing_fails_production(self):
        self.article("missing-date", "draft: false")
        log = self.build("--environment", "production", success=False)
        self.assertIn("writing/missing-date", log)
        self.assertIn("Missing publication date", log)

    def test_draft_labels_and_undated_cases(self):
        self.article("undated-draft", "draft: true")
        self.article("dated-draft", "date: 2020-01-02\ndraft: true")
        self.build("--environment", "production")
        self.assertTrue((self.output / "work/kubernetes-platform-architecture/index.html").exists())
        self.assertFalse((self.output / "writing/undated-draft").exists())
        self.assertFalse((self.output / "writing/dated-draft").exists())
        self.article("unfinished-date", "draft: false")
        self.build("--environment", "development", "--buildDrafts")
        for slug in ["undated-draft", "dated-draft", "unfinished-date"]:
            page = (self.output / "writing" / slug / "index.html").read_text()
            with self.subTest(slug=slug):
                self.assertEqual(">Draft<" in page, slug.endswith("-draft"))
                self.assertNotIn("0001-01-01", page)

    def test_figures_do_not_supply_the_excerpt(self):
        chart = """date: 2020-01-02
visual:
  kind: chart
  title: Chart title
  subtitle: Chart subtitle
  caption: Chart caption
  rows: [{label: One, value: 1}]"""
        figure = (
            "{{< visual >}}\n\n<figure><figure><p>Inner caption</p></figure>"
            "<figcaption><p>Outer caption</p></figcaption></figure>"
        )
        self.article("chart-first", chart, figure + "\n\nThe **opening** prose.")
        self.article("explicit-summary", chart + '\nsummary: "Chosen excerpt."', figure)
        self.article("figure-only", chart, figure)
        self.build()
        items = ET.parse(self.output / "writing/index.xml").findall(".//item")
        excerpts = {item.findtext("title"): item.findtext("description") for item in items}
        self.assertEqual(excerpts["chart-first"], "The opening prose.")
        self.assertEqual(excerpts["explicit-summary"], "Chosen excerpt.")
        self.assertEqual(excerpts["figure-only"], "")


if __name__ == "__main__":
    unittest.main()
