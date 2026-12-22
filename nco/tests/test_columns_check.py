"""Tests of the check of a page's cells (nco/tools/columns.py, nco/rules/wiki-structure.md 4.11).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import copy
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "nco" / "tools" / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


col = module("columns")
bv = module("build_views")
COLUMNS = col.load_columns(bv.VOCABULARY["component_roles"])
KEY = "Example_Author_2020"
PAGE = f"content/wiki/papers/{KEY}.md"  # never read or written; only names the page
FILLER, CHECKER, PERSON = (
    "claude-code/claude-sonnet-5-5",
    "claude-code/claude-fable-5-2#scientific-validator",
    "human:ab",
)


def page(**cells) -> dict:
    cells = cells or {"reencodes": {"answer": "no", "source": "Sec. 3"}}
    return {
        "facets": {"components": {"decoder": ["context-node"]}},
        "generated": {"by": "claude-code/claude-sonnet-5-5", "at": "2026-12-10T10:00:00+00:00"},
        "columns": cells,
        "columns_generated": {"by": FILLER, "at": "2026-12-11T10:00:00+00:00"},
    }


def entry(fm: dict, by: str = CHECKER, at: str = "2026-12-12T10:00:00+00:00") -> dict:
    return {"by": by, "at": at, "cells": col.fingerprints(KEY, fm, COLUMNS)}


def checked(fm: dict, *entries: dict) -> dict:
    return {**fm, "columns_verified": list(entries) or [entry(fm)]}


CANCELS = {"page_edit_cancels_check": True}  # the tests state the setting; they do not read the shipped file


def state(fm: dict) -> dict:
    col.check_columns(PAGE, fm, COLUMNS)
    return col.columns_check(KEY, fm, COLUMNS, CANCELS)


# ------------------------------------------------------------------------------------------ what counts
def test_a_page_with_no_cell_and_no_check_has_none():
    fm = {"facets": {"components": {"decoder": ["lstm"]}}}
    assert state(fm) == {"state": "none", "trust": None, "reasons": []}
    assert col.lower("machine-confirmed", state(fm)) == "machine-confirmed"


def test_filled_cells_with_no_check_are_unchecked():
    got = state(page())
    assert got["state"] == "unchecked" and col.lower("machine-confirmed", got) == "unverified"


def test_a_check_of_exactly_these_cells_is_current():
    got = state(checked(page()))
    assert got == {"state": "current", "trust": "machine-confirmed", "reasons": []}


def test_a_person_gives_the_higher_tier_and_the_lower_of_two_wins():
    got = state(checked(page(), entry(page(), by=PERSON)))
    assert got["trust"] == "human-reviewed"
    assert col.lower("machine-confirmed", got) == "machine-confirmed"
    assert col.lower("human-reviewed", state(checked(page()))) == "machine-confirmed"
    assert col.lower("human-reviewed", got) == "human-reviewed"


@pytest.mark.parametrize(
    "change, reason",
    [
        (lambda fm: fm["columns"].update(keys_updated={"answer": "yes", "source": "Eq. 2"}), "`keys_updated` added"),
        (lambda fm: fm["columns"]["reencodes"].update(answer="yes"), "`reencodes` changed"),
        (lambda fm: fm["columns"]["reencodes"].update(differs="the code does otherwise"), "`reencodes` changed"),
        (lambda fm: fm.update(columns_model="ExampleNet"), "`reencodes` changed"),
    ],
)
def test_an_edit_of_a_cell_makes_the_check_stale_with_the_reason(change, reason: str):
    fm = checked(page())
    change(fm)
    got = state(fm)
    assert got["state"] == "outdated" and reason + " since the last check" in got["reasons"]
    assert got["trust"] == "unverified"


def test_a_removal_cannot_turn_a_checked_answer_into_unknown_unnoticed():
    fm = checked(page())
    fm["columns"] = {}
    got = col.columns_check(KEY, fm, COLUMNS, CANCELS)
    assert got["state"] == "outdated" and got["reasons"] == ["`reencodes` removed since the last check"]


def test_a_reworded_column_makes_the_check_stale_and_a_new_unfilled_one_does_not():
    fm = checked(page())
    changed = copy.deepcopy(COLUMNS)
    changed["reencodes"]["question"] += " Reworded."
    assert col.columns_check(KEY, fm, changed, CANCELS)["state"] == "outdated"
    changed = copy.deepcopy(COLUMNS)
    changed["reencodes"]["needs"] = "something else"
    assert col.columns_check(KEY, fm, changed, CANCELS)["state"] == "outdated"
    changed = copy.deepcopy(COLUMNS)
    changed["reencodes"]["belongs_to"] = {"block": "context-node"}
    assert col.columns_check(KEY, fm, changed, CANCELS)["state"] == "outdated"
    changed = copy.deepcopy(COLUMNS)
    changed["reencodes"]["provisional"] = not changed["reencodes"]["provisional"]
    assert col.columns_check(KEY, fm, changed, CANCELS)["state"] == "current"
    changed = {**COLUMNS, "brand_new": {**COLUMNS["reencodes"], "belongs_to": {"role": "decoder"}}}
    assert col.columns_check(KEY, fm, changed, CANCELS)["state"] == "current"


def test_a_change_to_the_rest_of_the_page_makes_it_stale_though_the_cells_match():
    fm = checked(page())
    fm["generated"] = {"by": FILLER, "at": "2026-12-13T10:00:00+00:00"}
    got = state(fm)
    assert got["state"] == "outdated" and got["reasons"] == [col.PAGE_EDITED]


def test_a_check_before_generated_at_counts_for_nothing_and_an_equal_time_counts():
    fm = checked(page(), entry(page(), at="2026-12-10T10:00:00+00:00"))
    assert state(fm)["state"] == "current"
    fm["columns_verified"] = [entry(page(), at="2026-12-09T10:00:00+00:00")]
    assert state(fm)["state"] == "outdated"


def test_an_old_check_may_name_a_column_since_removed():
    fm = page()
    fm["columns_verified"] = [{**entry(fm), "cells": {**entry(fm)["cells"], "gone_column": "c0123456789a"}}]
    assert state(fm)["reasons"] == ["`gone_column` removed since the last check"]
    fm["columns_verified"].append(entry(fm, at="2026-12-14T10:00:00+00:00"))
    assert state(fm)["state"] == "current"


# ----------------------------------------------------------------------------------------- the fingerprint
def test_a_fingerprint_is_pinned_and_ignores_key_order_and_whitespace():
    column = {
        "belongs_to": {"role": "decoder"},
        "question": "Q?",
        "answers": ["yes", "no"],
        "needs": "n",
        "provisional": True,
    }
    cell = {"answer": "no", "source": "Sec. 3"}
    pinned = col.fingerprint(KEY, "reencodes", column, cell, None)
    assert pinned == "cd9aa8561c29"
    other = {"source": "  Sec.   3 ", "answer": "no"}
    assert col.fingerprint(KEY, "reencodes", {**column, "provisional": False}, other, None) == pinned
    assert col.fingerprint(KEY, "reencodes", column, cell, "ExampleNet") != pinned
    assert col.fingerprint("Other_Author_2021", "reencodes", column, cell, None) != pinned


def test_a_check_copied_from_another_page_never_counts():
    fm = checked(page())
    elsewhere = {**fm, "columns_verified": [{**entry(fm), "cells": col.fingerprints("Other_Author_2021", fm, COLUMNS)}]}
    assert state(elsewhere)["state"] == "outdated"


def test_the_command_reports_a_missing_page_and_prints_the_cells():
    out = subprocess.run(
        [sys.executable, str(ROOT / "nco/tools/columns.py"), "NoSuch_Author_2020"], capture_output=True, text=True
    )
    assert out.returncode == 1 and "no paper page" in out.stderr
    fm = page()
    line = col.cells_line(KEY, fm, COLUMNS)
    assert line == "cells: {reencodes: '" + col.fingerprints(KEY, fm, COLUMNS)["reencodes"] + "'}"
    assert col.cells_line(KEY, {"facets": {}}, COLUMNS) == "cells: {}"


# ------------------------------------------------------------------------------------------ the record
@pytest.mark.parametrize(
    "change, message",
    [
        (lambda fm: fm.pop("columns_generated"), "need `columns_generated"),
        (lambda fm: fm["columns_generated"].update(by="somebody"), "need `columns_generated"),
        (lambda fm: fm.update(columns_verified={"by": CHECKER}), "list of checks"),
        (
            lambda fm: fm.update(columns_verified=[{"by": CHECKER, "at": "2026-12-12T10:00:00+00:00"}]),
            "is {by, at, cells}",
        ),
        (lambda fm: fm.update(columns_verified=[entry(fm, by=FILLER)]), "cannot check them"),
        (lambda fm: fm.update(columns_verified=[entry(fm, at="soon")]), "`at` a time"),
        (lambda fm: fm.update(columns_verified=[entry(fm, at="2026-12-12T10:00:00")]), "`at` a time"),
        (lambda fm: fm["columns_generated"].update(at="2026-12-11"), "need `columns_generated"),
        (lambda fm: fm.update(columns_verified=[{**entry(fm), "cells": {"reencodes": 123456789012}}]), "in quotes"),
        (lambda fm: fm.update(columns_verified=[{**entry(fm), "cells": {"reencodes": "short"}}]), "in quotes"),
        (lambda fm: fm.update(columns_verified=[{**entry(fm), "cells": {"reencodes": "012345678901"}}]), "in quotes"),
        (lambda fm: fm.update(columns_verified=[{**entry(fm), "cells": ["reencodes"]}]), "maps a column"),
    ],
)
def test_a_malformed_record_fails_the_build(change, message: str):
    fm = page()
    change(fm)
    with pytest.raises(SystemExit, match=message):
        col.check_columns(PAGE, fm, COLUMNS)


def test_columns_generated_belongs_to_a_page_with_cells():
    fm = {"facets": {"components": {"decoder": ["lstm"]}}, "columns_generated": {"by": FILLER, "at": "2026-12-11"}}
    with pytest.raises(SystemExit, match="for a page with `columns`"):
        col.check_columns(PAGE, fm, COLUMNS)


# ------------------------------------------------------------------------------------------ the registry
def test_the_registry_keeps_the_pages_own_trust_fields():
    fm = checked(page())
    fm["verified"] = [{"by": CHECKER, "at": "2026-12-12T10:00:00+00:00"}]
    got = bv.page_trust(KEY, fm)
    assert got["page_trust"] == got["trust"] == "machine-confirmed" and got["verified_current"] is True
    fm["columns"]["reencodes"]["answer"] = "yes"
    got = bv.page_trust(KEY, fm)
    assert got["page_trust"] == "machine-confirmed" and got["trust"] == "unverified"
    assert got["verified_current"] is True and got["columns_check"]["state"] == "outdated"


def test_a_page_with_no_cells_keeps_its_level():
    for key, fm in bv.load_papers().items():
        got = bv.page_trust(key, fm)
        if not fm.get("columns") and not fm.get("columns_verified"):
            assert got["trust"] == bv.trust(fm)["trust"]


# ------------------------------------------------------------------- what a cell was checked against, and the policy
SOURCES = [
    {"id": "arxiv", "resource": "https://arxiv.org/abs/2011.03647v2", "title": "arXiv v2"},
    {"id": "code", "resource": "https://github.com/o/r/tree/abc", "title": "code"},
]
CODE = {"url": "https://github.com/o/r", "commit": "abc", "checked": "2026-12-10"}


def sourced(**more) -> dict:
    return {**page(), "sources": copy.deepcopy(SOURCES), "artifacts": {"official_code": dict(CODE)}, **more}


@pytest.mark.parametrize(
    "change",
    [
        lambda fm: fm["sources"][0].update(resource="https://arxiv.org/abs/2011.03647v3"),
        lambda fm: fm["sources"].pop(0),
        lambda fm: fm["sources"].append({"id": "doi", "resource": "https://doi.org/10.1000/x"}),
        lambda fm: fm["artifacts"]["official_code"].update(commit="def"),
        lambda fm: fm["artifacts"]["official_code"].update(url="https://github.com/o/other"),
        lambda fm: fm.pop("artifacts"),
    ],
)
def test_a_new_source_version_or_code_commit_makes_the_check_stale_under_either_policy(change):
    for cancels in (True, False):
        policy = {"page_edit_cancels_check": cancels}
        fm = checked(sourced())
        assert col.columns_check(KEY, fm, COLUMNS, policy)["state"] == "current"
        change(fm)
        got = col.columns_check(KEY, fm, COLUMNS, policy)
        assert got["state"] == "outdated" and "`reencodes` changed since the last check" in got["reasons"]


def test_the_title_the_order_of_the_sources_and_the_check_date_of_a_pinned_commit_change_nothing():
    fm = checked(sourced())
    fm["sources"].reverse()
    fm["sources"][0]["title"] = "another title"
    fm["artifacts"]["official_code"]["checked"] = "2027-01-01"
    assert state(fm)["state"] == "current"
    unpinned = sourced()
    unpinned["artifacts"]["official_code"].pop("commit")
    fm = checked(unpinned)
    fm["artifacts"]["official_code"]["checked"] = "2027-01-01"
    assert state(fm)["state"] == "outdated", "with no commit, the date the code was looked at is what is known"


def test_with_the_policy_off_a_page_edit_does_not_cancel_a_check_but_an_edit_of_a_cell_does():
    keep = {"page_edit_cancels_check": False}
    fm = checked(page())
    fm["generated"] = {"by": FILLER, "at": "2026-12-20T10:00:00+00:00"}
    assert col.columns_check(KEY, fm, COLUMNS, CANCELS)["state"] == "outdated"
    assert col.columns_check(KEY, fm, COLUMNS, keep)["state"] == "current"
    fm["columns"]["reencodes"]["answer"] = "yes"
    assert col.columns_check(KEY, fm, COLUMNS, keep)["state"] == "outdated"
    unchecked = page()
    assert col.columns_check(KEY, unchecked, COLUMNS, keep)["state"] == "unchecked"


def test_the_setting_is_one_boolean(tmp_path):
    assert isinstance(col.load_policy()["page_edit_cancels_check"], bool)  # its value is the maintainers' to set
    for text, message in (
        ("", "the only setting"),
        ("page_edit_cancels_check: 1\n", "true or false"),
        ("page_edit_cancels_check: true\nother: 1\n", "the only setting"),
        ("- true\n", "the only setting"),
    ):
        path = tmp_path / "policy.yaml"
        path.write_text(text, encoding="utf-8")
        with pytest.raises(SystemExit, match=message):
            col.load_policy(path)


def test_a_source_that_is_not_the_paper_changes_nothing_and_the_paper_address_counts():
    fm = checked(sourced())
    fm["sources"].append({"id": "instances", "resource": "https://example.org/instances.zip"})
    fm["sources"].append({"id": "lib", "resource": "https://github.com/o/lib"})
    fm["sources"].append({"id": "bad", "resource": None})
    assert state(fm)["state"] == "current"
    for address in ("https://doi.org/10.1000/x", "https://openreview.net/forum?id=abc"):
        changed = checked(sourced(sources=[{"id": "p", "resource": address}]))
        changed["sources"][0]["resource"] += "v2"
        assert state(changed)["state"] == "outdated"


def test_the_default_policy_is_read_from_the_file_each_time(tmp_path, monkeypatch):
    fm = checked(page())
    fm["generated"] = {"by": FILLER, "at": "2026-12-20T10:00:00+00:00"}
    path = tmp_path / "policy.yaml"
    for value, expected in (("true", "outdated"), ("false", "current")):
        path.write_text(f"page_edit_cancels_check: {value}\n", encoding="utf-8")
        monkeypatch.setattr(col, "POLICY_FILE", path)
        assert col.columns_check(KEY, fm, COLUMNS)["state"] == expected


def test_the_reason_the_site_matches_is_the_one_the_check_gives():
    fm = checked(page())
    fm["generated"] = {"by": FILLER, "at": "2026-12-20T10:00:00+00:00"}
    assert col.PAGE_EDITED == "the page changed since the last check"
    assert state(fm)["reasons"] == [col.PAGE_EDITED]


@pytest.mark.parametrize(
    "address, counts",
    [
        ("https://arxiv.org/abs/2011.03647v2", True),
        ("https://www.arxiv.org/abs/2011.03647v2", True),
        ("https://export.arxiv.org/abs/2011.03647v2", True),
        ("https://dx.doi.org/10.1000/x", True),
        ("https://doi.org/10.1000/x", True),
        ("https://openreview.net/forum?id=a", True),
        ("https://notarxiv.org/abs/1", False),
        ("https://arxiv.org.evil.example/abs/1", False),
        ("arxiv.org/abs/1", False),
        ("https://[bad", False),
        ("https://example.org/a", False),
        (None, False),
    ],
)
def test_which_addresses_are_the_paper(address, counts):
    assert col._is_paper_address(address) is counts
    fm = checked(sourced(sources=[{"id": "s", "resource": address}]))
    assert col.origin(fm)["sources"] == ([address] if counts else [])
    state(fm)  # never raises, whatever the address
