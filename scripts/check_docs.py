from pathlib import Path
import re
import json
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
    def test_complete_playbooks(self):
        index = (ROOT / "playbooks/README.md").read_text()
        modules = sorted((ROOT / "playbooks").glob("p[0-9][0-9]-*.md"))
        self.assertEqual(len(modules), 20)
        for i, file in enumerate(modules, 1):
            self.assertTrue(file.name.startswith(f"p{i:02d}-"))
            self.assertIn(f"({file.name})", index)
            body = file.read_text()
            for section in ("Learning objective", "Practical method", "Worked example", "DIY exercise", "Review and improvement"):
                self.assertIn(f"## {section}", body, file.name)
            self.assertIn("Keep all completed exercises private", body)
        curriculum = (ROOT / "docs/CURRICULUM.md").read_text()
        self.assertEqual(curriculum.count("[Full playbook]"), 20)
    def test_worksheets(self):
        index = (ROOT / "templates/README.md").read_text()
        for item in ("ROLE-FIT", "GOAL-PLANNER", "CONTENT-CALENDAR", "CLAIMS-AND-OUTREACH", "METRICS-REVIEW", "INSTITUTIONAL-BRIEF"):
            self.assertIn(f"({item}.md)", index)
            self.assertTrue((ROOT / "templates" / f"{item}.md").is_file())
        self.assertIn("Never submit completed worksheets", index)
    def test_learning_map(self):
        data = json.loads((ROOT / "docs/partner-learning-map-v1.json").read_text())
        self.assertEqual(data["version"], "GHC-PARTNER-PREPARATION-1")
        self.assertEqual(set(data), {"version", "modules", "core", "tracks", "reflection"})
        expected = [f"P{i:02d}" for i in range(1, 21)]
        self.assertEqual([m["id"] for m in data["modules"]], expected)
        listed = {m["id"]: m["path"] for m in data["modules"]}
        page = (ROOT / "learning-paths/README.md").read_text()
        for module in data["modules"]:
            self.assertEqual(set(module), {"id", "title", "path"})
            self.assertRegex(module["path"], r"^playbooks/p[0-9]{2}-[a-z0-9-]+\.md$")
            self.assertTrue(module["path"].startswith("playbooks/" + module["id"].lower() + "-"))
            self.assertTrue((ROOT / module["path"]).is_file())
            self.assertIn(module["title"], (ROOT / "playbooks/README.md").read_text())
        labels = ["Campus ambassador", "Creator partner", "Affiliate partner",
                  "Technical partner", "Academic partner", "Business partner"]
        self.assertEqual([t["category"] for t in data["tracks"]], labels)
        self.assertEqual([t["id"] for t in data["tracks"]],
                         ["campus", "creator", "affiliate", "technical", "academic", "business"])
        covered = set()
        for track in data["tracks"]:
            ids = data["core"] + track["focus"] + data["reflection"]
            self.assertEqual(set(track), {"id", "category", "focus", "exercise"})
            self.assertEqual(len(track["focus"]), 4)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(set(ids) <= set(expected))
            self.assertIn(track["category"], page)
            self.assertIn(track["exercise"], page)
            for module_id in ids:
                self.assertIn("../" + listed[module_id], page)
            covered.update(ids)
        self.assertEqual(covered, set(expected))
        self.assertIn("Never publish or submit completed worksheets",
                      (ROOT / "templates/READINESS-REFLECTION.md").read_text())

    def test_campaign_toolkit(self):
        data = json.loads((ROOT / "docs/partner-campaign-map-v1.json").read_text())
        self.assertEqual(set(data), {"version", "common", "tracks"})
        self.assertEqual(data["version"], "GHC-PARTNER-CAMPAIGN-1")
        learning = json.loads((ROOT / "docs/partner-learning-map-v1.json").read_text())
        self.assertEqual([(t["id"], t["category"]) for t in data["tracks"]],
                         [(t["id"], t["category"]) for t in learning["tracks"]])
        body = (ROOT / "campaigns/README.md").read_text()
        self.assertEqual(len(data["common"]), 5)
        for prompt in data["common"]:
            self.assertIn(prompt, body)
        for track in data["tracks"]:
            self.assertEqual(set(track), {"id", "category", "title", "channel", "deliverable", "copy", "measure", "stop"})
            for key in ("category", "title", "channel", "deliverable", "copy", "measure", "stop"):
                self.assertIn(track[key], body)
            self.assertTrue(track["copy"].startswith("Draft only:"))
            self.assertTrue(track["stop"].startswith("Stop if"))
        self.assertNotIn("https://", body)
        self.assertNotIn("<form", body.lower())
        for item in ("CAMPAIGN-BRIEF", "CAMPAIGN-REVIEW"):
            self.assertIn(f"({item}.md)", (ROOT / "templates/README.md").read_text())
            self.assertTrue((ROOT / "templates" / f"{item}.md").is_file())
    def test_sales_enablement(self):
        data = json.loads((ROOT / "docs/partner-sales-map-v1.json").read_text())
        campaigns = json.loads((ROOT / "docs/partner-campaign-map-v1.json").read_text())
        self.assertEqual(set(data), {"version", "rules", "tracks"})
        self.assertEqual(data["version"], "GHC-PARTNER-SALES-1")
        self.assertEqual([(t["id"], t["category"]) for t in data["tracks"]],
                         [(t["id"], t["category"]) for t in campaigns["tracks"]])
        body = (ROOT / "sales-playbooks/ENABLEMENT.md").read_text()
        for rule in data["rules"]:
            self.assertIn(rule, body)
        for track in data["tracks"]:
            self.assertEqual(set(track), {"id", "category", "question", "objection", "response", "handoff"})
            for key in ("category", "question", "objection", "response", "handoff"):
                self.assertIn(track[key], body)
            self.assertTrue(track["response"].startswith("Practice response:"))
        self.assertNotIn("https://", body)
        self.assertNotIn("<form", body.lower())
        self.assertIn("No sales activity", body)
        for item in ("SALES-DISCOVERY", "SALES-REVIEW"):
            self.assertIn(f"({item}.md)", (ROOT / "templates/README.md").read_text())
            self.assertTrue((ROOT / "templates" / f"{item}.md").is_file())
    def test_success_handbook(self):
        data = json.loads((ROOT / "docs/partner-success-map-v1.json").read_text())
        sales = json.loads((ROOT / "docs/partner-sales-map-v1.json").read_text())
        self.assertEqual(set(data), {"version", "cadence", "rules", "tracks"})
        self.assertEqual(data["version"], "GHC-PARTNER-SUCCESS-1")
        self.assertEqual([(t["id"], t["category"]) for t in data["tracks"]],
                         [(t["id"], t["category"]) for t in sales["tracks"]])
        self.assertEqual([c["id"] for c in data["cadence"]], ["weekly", "monthly"])
        body = (ROOT / "success-roadmaps/HANDBOOK.md").read_text()
        for item in data["cadence"]:
            self.assertEqual(set(item), {"id", "label", "prompt"})
            self.assertIn(item["label"], body)
            self.assertIn(item["prompt"], body)
        for rule in data["rules"]:
            self.assertIn(rule, body)
        for track in data["tracks"]:
            self.assertEqual(set(track), {"id", "category", "day30", "day60", "day90", "support"})
            for key in ("category", "day30", "day60", "day90", "support"):
                self.assertIn(track[key], body)
        self.assertIn("not verified attendance", body)
        self.assertNotIn("https://", body)
        self.assertNotIn("<form", body.lower())
        for item in ("SUCCESS-REVIEW", "SUCCESS-PLAN"):
            self.assertIn(f"({item}.md)", (ROOT / "templates/README.md").read_text())
            self.assertTrue((ROOT / "templates" / f"{item}.md").is_file())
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
