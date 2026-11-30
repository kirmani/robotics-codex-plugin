import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def test_marketplace_and_packaged_skills(self):
        listing = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())["plugins"][0]
        package = ROOT / listing["source"]["path"]
        manifest = json.loads((package / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(listing["name"], manifest["name"])
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (package / "LICENSE").read_bytes())
        self.assertEqual((ROOT / "NOTICE").read_bytes(), (package / "NOTICE").read_bytes())
        skills = list((package / manifest["skills"]).glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            with self.subTest(skill=skill.parent.name):
                head = skill.read_text().split("---\n", 2)[1]
                self.assertIn(f"name: {skill.parent.name}\n", head)
                self.assertRegex(head, r"(?m)^description: \S")

    def test_local_documentation_links(self):
        documents = list(ROOT.glob("*.md"))
        for folder in ("examples", "plugins"):
            documents.extend((ROOT / folder).rglob("*.md"))
        for document in documents:
            for target in re.findall(r"\]\(([^\s)]+)\)", document.read_text()):
                if target.startswith(("https:", "http:", "mailto:", "#", "<")):
                    continue
                path = document.parent / target.split("#")[0]
                self.assertTrue(path.exists(), f"{document.name} references missing {target}")
