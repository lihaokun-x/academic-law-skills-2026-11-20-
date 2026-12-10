from pathlib import Path
import re

import yaml


SKILLS = Path(__file__).resolve().parents[1] / "skills"
REQUIRED_SKILLS = {
    "case-analysis",
    "case-coding",
    "citation-audit",
    "legal-source-check",
    "literature-authenticity",
    "literature-review",
}
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class SkillMetadataLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        keys = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("YAML mapping keys must be strings")
            if key in keys:
                raise ValueError(f"duplicate YAML key {key!r}")
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


def check_skill(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("expected opening YAML delimiter on line 1")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError("missing closing YAML delimiter") from None

    metadata = yaml.load("\n".join(lines[1:end]), Loader=SkillMetadataLoader)
    if not isinstance(metadata, dict):
        raise ValueError("front matter must be a YAML mapping")
    name = metadata.get("name")
    if not isinstance(name, str) or len(name) > 64 or not NAME_PATTERN.fullmatch(name):
        raise ValueError("name must be lowercase letters or digits separated by hyphens")
    if name != path.parent.name:
        raise ValueError(f"name must match directory {path.parent.name!r}")
    description = metadata.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        raise ValueError("description must contain 1 to 1024 characters")
    if not any(line.strip() for line in lines[end + 1:]):
        raise ValueError("missing skill instructions after front matter")


def main():
    files = sorted(SKILLS.glob("*/SKILL.md"))
    missing = REQUIRED_SKILLS - {path.parent.name for path in files}
    errors = [f"skills/{name}/SKILL.md: required file missing" for name in sorted(missing)]
    for path in files:
        try:
            check_skill(path)
        except (OSError, ValueError, yaml.YAMLError) as error:
            errors.append(f"{path.relative_to(SKILLS.parent)}: {error}")
    if errors:
        for error in errors:
            print(error)
        return 1

    print(f"Checked {len(files)} skill files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
