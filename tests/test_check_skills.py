from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_skills import check_skill


class SkillMetadataTest(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.file = Path(workspace.name) / "example-skill" / "SKILL.md"
        self.file.parent.mkdir()

    def write_skill(self, metadata):
        self.file.write_text(f"---\n{metadata}\n---\n\nInstructions.\n", encoding="utf-8")

    def test_one_value_per_field(self):
        self.write_skill("name: example-skill\ndescription: A concrete task")
        check_skill(self.file)

    def test_duplicate_required_fields_are_rejected(self):
        base = "name: example-skill\ndescription: A concrete task"
        for key, value in (("name", "example-skill"), ("description", "A concrete task")):
            with self.subTest(key=key):
                self.write_skill(f"{key}: {value}\n{base}")
                with self.assertRaisesRegex(ValueError, f"duplicate YAML key '{key}'"):
                    check_skill(self.file)


if __name__ == "__main__":
    unittest.main()
