#!/usr/bin/env python3
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.scripts = []
        self.buttons = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])
        if tag == "script" and "src" in attributes:
            self.scripts.append(attributes["src"])
        if tag == "button":
            self.buttons.append(attributes)


class ExplainerSiteTests(unittest.TestCase):
    def setUp(self):
        self.html = (SITE / "index.html").read_text(encoding="utf-8")
        self.css = (SITE / "styles.css").read_text(encoding="utf-8")
        self.javascript = (SITE / "app.js").read_text(encoding="utf-8")
        self.parser = DocumentParser()
        self.parser.feed(self.html)

    def test_explains_the_complete_operating_model(self):
        self.assertTrue(
            {
                "why",
                "lifecycle",
                "modes",
                "continuity",
                "artifacts",
                "start",
                "security",
            }.issubset(self.parser.ids)
        )
        for term in ("QUICK", "FOCUSED", "LIFECYCLE", "AUDIT", "PROJECT_STATE.md", "Implementation Coverage"):
            self.assertIn(term, self.html)

    def test_site_is_offline_and_uses_only_local_assets(self):
        for reference in self.parser.links + self.parser.scripts:
            self.assertFalse(reference.startswith(("http://", "https://", "//")), reference)
        self.assertIn("styles.css", self.html)
        self.assertIn("app.js", self.html)

    def test_lifecycle_controls_are_accessible(self):
        lifecycle_buttons = [item for item in self.parser.buttons if item.get("data-stage")]
        self.assertGreaterEqual(len(lifecycle_buttons), 8)
        self.assertTrue(all("aria-pressed" in item for item in lifecycle_buttons))
        self.assertIn("keydown", self.javascript)

    def test_respects_reduced_motion_and_mobile_layout(self):
        self.assertIn("prefers-reduced-motion: reduce", self.css)
        self.assertRegex(self.css, r"@media\s*\(max-width:\s*\d+px\)")
        self.assertNotIn("h-screen", self.css)

    def test_visible_copy_has_no_placeholders_or_design_tells(self):
        visible = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", self.html)
        self.assertNotRegex(visible, r"\b(?:TODO|TBD|Lorem ipsum)\b")
        self.assertNotIn("—", visible)
        self.assertNotIn("–", visible)


if __name__ == "__main__":
    unittest.main()
