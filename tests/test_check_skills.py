from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from check_codex_invocation import selected_skill_matches
from check_skills import check_skill, main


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


class SkillCollectionTest(unittest.TestCase):
    def test_missing_required_skill_fails_validation(self):
        expected_skills = {
            "case-analysis",
            "case-coding",
            "citation-audit",
            "legal-source-check",
            "literature-authenticity",
            "literature-review",
        }
        for missing in sorted(expected_skills):
            with self.subTest(missing=missing), TemporaryDirectory() as workspace:
                skills = Path(workspace) / "skills"
                for name in expected_skills - {missing}:
                    file = skills / name / "SKILL.md"
                    file.parent.mkdir(parents=True)
                    file.write_text(
                        f"---\nname: {name}\ndescription: A concrete task\n---\n\nInstructions.\n",
                        encoding="utf-8",
                    )
                output = StringIO()
                with patch("check_skills.SKILLS", skills), redirect_stdout(output):
                    self.assertEqual(main(), 1)
                self.assertEqual(
                    output.getvalue(),
                    f"skills/{missing}/SKILL.md: required file missing\n",
                )


class SkillInvocationTest(unittest.TestCase):
    def test_selected_skill_must_be_the_only_skill_block(self):
        with TemporaryDirectory() as workspace:
            file = Path(workspace) / "example-skill" / "SKILL.md"
            file.parent.mkdir()
            file.write_text("---\nname: example-skill\n---\n\nInstructions.\n", encoding="utf-8")
            selected = (
                f"<skill>\n<name>example-skill</name>\n<path>{file}</path>\n"
                "Instructions.\n</skill>"
            )
            unexpected = "<skill>\n<name>extra-skill</name>\n</skill>"

            self.assertTrue(selected_skill_matches([selected, "Test prompt"], file))
            self.assertFalse(selected_skill_matches([selected + "\n" + unexpected], file))
            self.assertFalse(selected_skill_matches([selected, unexpected], file))


if __name__ == "__main__":
    unittest.main()
