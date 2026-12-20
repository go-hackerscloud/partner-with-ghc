from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
class DocumentationChecks(unittest.TestCase):
    def test_local_markdown_links(self):
        for file in ROOT.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if "://" in target or target.startswith("#"):
                    continue
                path = (file.parent / target.split("#", 1)[0]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), (file, target))
    def test_roadmap(self):
        text = (ROOT / "docs/CURRICULUM.md").read_text()
        self.assertEqual(re.findall(r"^\| (P\d\d) ", text, re.M), [f"P{i:02d}" for i in range(1, 21)])
    def test_intake_disabled(self):
        text = (ROOT / "application/README.md").read_text()
        self.assertIn("Application intake is disabled", text)
        self.assertNotIn("<form", text.lower())
        self.assertNotIn("mailto:", text.lower())
    def test_private_data_notice(self):
        self.assertIn("Do not commit", (ROOT / "templates/PARTNER-WORKBOOK.md").read_text())
        self.assertIn("Never post applicant details", (ROOT / "CONTRIBUTING.md").read_text())
if __name__ == "__main__":
    unittest.main()
