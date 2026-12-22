"""The paper issue form offers the ways in that "Who may add a page" allows, and no other."""

from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
FORM = yaml.safe_load((ROOT / ".github/ISSUE_TEMPLATE/process-paper.yml").read_text(encoding="utf-8"))
FIELDS = {field["id"]: field for field in FORM["body"] if "id" in field}


def test_the_paper_and_the_relation_to_it_are_asked_for():
    assert all(FIELDS[name]["validations"]["required"] for name in ("link", "wanted", "relation"))
    assert "Creative Commons" in FIELDS["link"]["attributes"]["description"]


def test_only_an_author_or_a_maintainer_is_offered_as_adding_a_page():
    assert FIELDS["relation"]["attributes"]["options"] == [
        "I am an author of the paper",
        "I am a maintainer and have the authors' authorization (say who and when below)",
        "I am a maintainer and see no rights issue",
        "None of these",
    ]
