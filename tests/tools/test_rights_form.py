"""The way to report a copyright or attribution concern (RIGHTS.md, "Reporting a problem") stays usable."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
FORM = ".github/ISSUE_TEMPLATE/copyright-or-attribution.yml"


def test_the_form_asks_for_what_is_needed():
    form = yaml.safe_load((ROOT / FORM).read_text(encoding="utf-8"))
    fields = {f["id"]: f for f in form["body"] if "id" in f}
    assert form["name"] and form["description"]
    assert set(fields) == {"where", "source", "relation", "problem", "request"}
    assert all(f["validations"]["required"] for f in fields.values())
    assert all(f["attributes"]["options"] for f in fields.values() if f["type"] == "dropdown")


def test_the_form_warns_that_it_is_public():
    form = yaml.safe_load((ROOT / FORM).read_text(encoding="utf-8"))
    assert "visible to everyone" in form["body"][0]["attributes"]["value"]


def test_the_documents_lead_to_it():
    rights = (ROOT / "RIGHTS.md").read_text(encoding="utf-8")
    assert "## Reporting a problem" in rights and FORM in rights
    assert "RIGHTS.md#reporting-a-problem" in (ROOT / "README.md").read_text(encoding="utf-8")
