"""The README is the only list of the 4 skill groups. Its own file, because the
mutation tests rerun test_validate_skills.py in a tree that has no README."""

import re

from conftest import REPO_ROOT


def test_each_readme_group_command_installs_the_skills_its_table_names() -> None:
    """`npx skills add` skips a name it does not know and says nothing, so a
    command that drifts from its table leaves a reader short with no error.
    A blank template is listed and never installed: Claude Code ignores
    `applies_to` and would load it as a real guide.
    """
    text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    groups = {}
    for section in re.split(r"^(?=##+ )", text, flags=re.M):
        for command in re.findall(r"^npx skills add \S+ --skill \\\n((?:.*\\\n)*.*)$", section, re.M):
            named = re.findall(r"^\|.*\(skills/([a-z0-9-]+)/SKILL\.md\)", section, re.M)
            groups[section.splitlines()[0]] = (command.replace("\\", " ").split(), named)
    assert list(groups) == ["### Design", "### Review", "### Agents", "### Writing"]
    blank = {
        path.parent.name
        for path in (REPO_ROOT / "skills").glob("*/SKILL.md")
        if "\n  author: _REPLACE_ME_\n" in path.read_text(encoding="utf-8")
    }
    assert blank  # or a renamed placeholder would let a template in
    for group, (installed, named) in groups.items():
        assert sorted(installed) == sorted(set(named) - blank), group
