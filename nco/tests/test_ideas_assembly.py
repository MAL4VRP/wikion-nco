"""Tests of the idea-row assembly of nco/tools/build_views.py: copies carried by several paper pages are merged, so an
older copy can no longer overwrite a newer one (GREAT's 2026-11-22 updates were lost under ReLD's 2026-11-21 copies).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import datetime
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)


def test_change_histories_are_merged_in_date_order():
    older = "2026-11-06: created; 2026-11-21: ReLD does not cap routes."
    newer = "2026-11-06: created; 2026-11-22: GREAT also uses one vehicle"
    merged = bv.merge_changes([older, newer])
    assert (
        merged == "2026-11-06: created; 2026-11-21: ReLD does not cap routes.; 2026-11-22: GREAT also uses one vehicle"
        # segments are kept as written (the existing rows already end segments with "."), so no row changes needlessly
    )


def test_merged_history_keeps_every_segment_once():
    text = "2026-11-06: created; 2026-11-19: RouteFinder note"
    assert bv.merge_changes([text, text, text + "."]) == text


def test_addressed_by_clauses_are_merged_once_with_one_lead():
    older = "Partly: [MatNet] solves tmat ATSP (Sec. 4); [ReLD] extends it (App. F), but calls it preliminary."
    newer = "Partly: [GREAT] gives one architecture on asymmetric matrices."
    merged = bv.merge_addressed([older, newer])
    assert merged.startswith("Partly: [MatNet]") and merged.count("Partly:") == 1
    assert "[ReLD] extends it" in merged and merged.endswith("[GREAT] gives one architecture on asymmetric matrices.")
    assert bv.merge_addressed(["—", "—"]) == "—"


TODAY = datetime.date(2026, 12, 11)


def paper(processed: str, status: str, history: str = "", corrected: str = "") -> dict:
    """A made-up paper carrying one agent row and one paper row, both with id 1."""
    changelog = [{"at": processed}] + ([{"at": corrected}] if corrected else [])
    agent = {
        "id": "A1",
        "idea": "x",
        "grounding": "g",
        "status": status,
        "last_change": f"{history or processed}: seen",
    }
    stated = {"id": "I1", "idea": "x", "source": "s", "status": status}
    return {"changelog": changelog, "ideas_from_agents": [agent], "ideas_from_papers": [stated]}


@pytest.mark.parametrize("field, ident", [("ideas_from_agents", "A1"), ("ideas_from_papers", "I1")])
def test_correcting_an_old_page_does_not_bring_its_copy_back(field, ident):
    papers = {
        "AAA_Old_2020": paper("2026-11-01", "old", corrected="2026-12-01"),
        "BBB_New_2020": paper("2026-11-20", "new"),
    }
    assert bv.newest_copies(papers, field)[ident][0] == "BBB_New_2020"


def test_an_agent_row_follows_the_newest_history_and_a_paper_row_the_newest_paper():
    papers = {
        "AAA_Old_2020": paper("2026-11-01", "edited", history="2026-12-01"),
        "BBB_New_2020": paper("2026-11-20", "new"),
    }
    assert bv.newest_copies(papers, "ideas_from_agents")["A1"][0] == "AAA_Old_2020"
    assert bv.newest_copies(papers, "ideas_from_papers")["I1"][0] == "BBB_New_2020"


def test_a_date_inside_the_prose_does_not_count():
    assert bv.history_date({"last_change": "2026-11-06: as on 2027-01-01 reported; 2026-11-09: more"}) == "2026-11-09"


def test_a_history_that_is_only_a_date_counts():
    assert bv.history_date({"last_change": datetime.date(2026, 12, 10)}) == "2026-12-10"
    with pytest.raises(SystemExit, match="in the future"):
        bv.check_dates(Path("a.md"), {"ideas_from_agents": [{"last_change": datetime.date(2027, 6, 1)}]}, TODAY)


def test_a_paper_row_ignores_a_history_on_a_copy():
    papers = {"AAA_Old_2020": paper("2026-11-01", "old"), "BBB_New_2020": paper("2026-11-20", "new")}
    papers["AAA_Old_2020"]["ideas_from_papers"][0]["last_change"] = "2026-12-01: noted"
    assert bv.newest_copies(papers, "ideas_from_papers")["I1"][0] == "BBB_New_2020"


@pytest.mark.parametrize("actions, start", [("true", "::warning::warning: row"), ("", "warning: row")])
def test_the_assembler_warns_and_refuses_before_it_writes(monkeypatch, capsys, actions, start):
    written, linked = [], []
    monkeypatch.setenv("GITHUB_ACTIONS", actions)
    monkeypatch.setattr(bv, "link_keys", lambda papers, listed=None, **_kw: linked.append((papers, listed)) or [])
    monkeypatch.setattr(bv, "write_if_changed", lambda path, _text: written.append(path))
    monkeypatch.setattr(bv, "build", lambda _check: 0)
    for name in ("assemble_backlog", "assemble_log", "assemble_from_papers", "assemble_from_agents"):
        monkeypatch.setattr(bv, name, lambda _papers: "")
    tie = {"AAA_One_2020": paper("2026-11-20", "one"), "BBB_Two_2020": paper("2026-11-20", "two")}
    monkeypatch.setattr(bv, "load_papers", lambda: tie)
    assert bv.assemble() == 0
    assert capsys.readouterr().out.startswith(start) and written and linked == [(tie, bv.load_listed(tie))]
    written.clear()
    monkeypatch.setattr(bv, "load_papers", lambda: {"AAA_One_2020": paper("2999-01-01", "x")})
    with pytest.raises(SystemExit, match="in the future"):
        bv.assemble()
    assert not written


def test_differing_copies_with_the_same_date_are_warned_about():
    papers = {"AAA_One_2020": paper("2026-11-20", "one"), "BBB_Two_2020": paper("2026-11-20", "two")}
    for field, table in (("ideas_from_agents", bv.FROM_AGENTS), ("ideas_from_papers", bv.FROM_PAPERS)):
        [warning] = bv.tied_copies(papers, field, table)
        assert "taken from BBB_Two_2020; AAA_One_2020 differ" in warning
    same = {"AAA_One_2020": paper("2026-11-20", "one"), "BBB_Two_2020": paper("2026-11-20", "one")}
    assert bv.tied_copies(same, "ideas_from_agents", bv.FROM_AGENTS) == []


def test_a_date_in_the_future_is_refused():
    bv.check_dates(Path("a.md"), paper("2026-12-12", "x"), TODAY)  # a day ahead: time zones
    for bad in (paper("2027-01-01", "x"), paper("2026-11-01", "x", history="2027-01-01")):
        with pytest.raises(SystemExit, match="in the future"):
            bv.check_dates(Path("a.md"), bad, TODAY)


def test_a_table_with_no_idea_yet_takes_the_first_rows():
    empty = "# Ideas\n\n| ID | Meaning |\n|---|---|\n\n| ID | Idea |\n|---|---|\n\nAfter.\n"
    assert bv.replace_idea_rows(empty, "A", {}) == empty
    filled = bv.replace_idea_rows(empty, "A", {"A2": ["A2", "b"], "A1": ["A1", "a"]})
    assert (
        filled
        == "# Ideas\n\n| ID | Meaning |\n|---|---|\n\n| ID | Idea |\n|---|---|\n| A1 | a |\n| A2 | b |\n\nAfter.\n"
    )
    assert bv.idea_rows(filled, "A") == {"A1": ["A1", "a"], "A2": ["A2", "b"]}


def test_a_page_without_the_idea_table_is_refused():
    with pytest.raises(SystemExit, match="no idea table"):
        bv.replace_idea_rows("# Ideas\n", "A", {})


def test_assembled_ideas_keep_every_paper_contribution():
    """On the real wiki: every dated segment and clause that a paper page carries is in the assembled table."""
    papers = bv.load_papers()
    agents, from_papers = bv.assemble_from_agents(papers), bv.assemble_from_papers(papers)
    for key, fm in papers.items():
        source = bv.PAPERS / f"{key}.md"
        for e in fm.get("ideas_from_agents") or []:
            row = next(line for line in agents.split("\n") if line.startswith(f"| {e['id']} |"))
            for s in bv.change_segments(bv.rebase_markdown_links(str(e["last_change"]), source, bv.FROM_AGENTS)):
                assert s.rstrip(". ")[:60] in row, (key, e["id"], s[:60])
        for e in fm.get("ideas_from_papers") or []:
            row = next(line for line in from_papers.split("\n") if line.startswith(f"| {e['id']} |"))
            text = bv.rebase_markdown_links(str(e.get("addressed_by", "—")), source, bv.FROM_PAPERS)
            for c in re.split(r";\s+", text):
                c = re.sub(r"^(Partly|Not tested)[:.]\s*", "", c.strip()).rstrip(". ")
                if c and c != "—":
                    assert c[:60] in row, (key, e["id"], c[:60])


@pytest.fixture
def tables(tmp_path, monkeypatch):
    """Idea tables whose rows A1 and I1 say `addressed`."""
    for name, prefix in (("FROM_PAPERS", "I"), ("FROM_AGENTS", "A")):
        path = tmp_path / f"{name}.md"
        path.write_text(
            "---\nsources:\n  - id: AAA_One_2020\n    resource: x\n---\n\n"
            f"| ID | Idea |\n|---|---|\n| {prefix}1 | x | s | addressed | h |\n"
        )
        monkeypatch.setattr(bv, name, path)


@pytest.mark.usefixtures("tables")
def test_a_status_the_assembly_changes_is_noted_with_the_paper_it_comes_from():
    papers = {"AAA_One_2020": paper("2026-11-01", "addressed"), "BBB_Two_2020": paper("2026-11-20", "open")}
    assert bv.status_changes(papers, "ideas_from_papers", bv.FROM_PAPERS, "I") == [
        "note: row I1 status addressed -> open, from BBB_Two_2020"
    ]
    assert bv.status_changes(papers, "ideas_from_agents", bv.FROM_AGENTS, "A") == [
        "note: row A1 status addressed -> open, from BBB_Two_2020"
    ]


@pytest.mark.usefixtures("tables")
def test_nothing_is_noted_when_the_status_is_kept_or_the_row_is_new():
    kept = {"AAA_One_2020": paper("2026-11-01", "addressed")}
    assert bv.status_changes(kept, "ideas_from_papers", bv.FROM_PAPERS, "I") == []
    new = paper("2026-11-01", "open")
    new["ideas_from_papers"][0]["id"] = "I2"
    assert bv.status_changes({"AAA_One_2020": new}, "ideas_from_papers", bv.FROM_PAPERS, "I") == []


@pytest.mark.usefixtures("tables")
@pytest.mark.parametrize("actions, start", [("true", "::notice::note: row"), ("", "note: row")])
def test_the_assembler_prints_the_notes(monkeypatch, capsys, actions, start):
    monkeypatch.setenv("GITHUB_ACTIONS", actions)
    monkeypatch.setattr(bv, "link_keys", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(bv, "write_if_changed", lambda _path, _text: False)
    monkeypatch.setattr(bv, "build", lambda _check: 0)
    for name in ("assemble_backlog", "assemble_log", "assemble_from_papers", "assemble_from_agents"):
        monkeypatch.setattr(bv, name, lambda _papers: "")
    monkeypatch.setattr(bv, "load_papers", lambda: {"AAA_One_2020": paper("2026-11-20", "open")})
    assert bv.assemble() == 0
    assert capsys.readouterr().out.startswith(start)


@pytest.mark.usefixtures("tables")
def test_a_paper_being_added_that_loses_with_another_status_is_noted():
    """The later-dated paper merged first, so its `open` is kept; the earlier one, merged second, says `addressed`."""
    papers = {"AAA_One_2020": paper("2026-11-20", "open"), "BBB_Two_2020": paper("2026-11-01", "addressed")}
    notes = bv.status_changes(papers, "ideas_from_papers", bv.FROM_PAPERS, "I")
    assert notes == [
        "note: row I1 status addressed -> open, from AAA_One_2020",
        "note: row I1 keeps status open from AAA_One_2020; BBB_Two_2020 says addressed",
    ]


@pytest.mark.usefixtures("tables")
def test_a_paper_already_in_the_table_is_not_noted_again():
    papers = {"AAA_One_2020": paper("2026-11-01", "addressed"), "BBB_Two_2020": paper("2026-11-20", "open")}
    notes = bv.status_changes(papers, "ideas_from_papers", bv.FROM_PAPERS, "I")
    assert notes == ["note: row I1 status addressed -> open, from BBB_Two_2020"]  # BBB is new: only the change


@pytest.mark.usefixtures("tables")
def test_spaces_around_a_status_are_not_a_change():
    assert (
        bv.status_changes({"AAA_One_2020": paper("2026-11-01", "addressed ")}, "ideas_from_papers", bv.FROM_PAPERS, "I")
        == []
    )


def reviewed_against(text: str) -> str:
    return re.search(r"^reviewed_against: (.*)$", text, re.M).group(1)


def test_reviewed_against_lists_only_the_papers_that_carry_a_review():
    """A paper agent does not review the agent-suggested ideas, so the page never says it did."""
    papers = bv.load_papers()
    key = next(iter(papers))
    plain = {k: {x: v for x, v in fm.items() if x != "ideas_review"} for k, fm in papers.items()}
    assert reviewed_against(bv.assemble_from_agents(plain)) == "[]"
    reviewed = {**plain, key: {**plain[key], "ideas_review": [{"at": "2026-12-01", "by": "x", "summary": "Re-read."}]}}
    assert reviewed_against(bv.assemble_from_agents(reviewed)) == f"[{key}]"


def test_the_real_page_names_only_processed_papers_as_reviewed():
    text = bv.FROM_AGENTS.read_text(encoding="utf-8")
    named = [k.strip() for k in reviewed_against(text).strip("[]").split(",") if k.strip()]
    assert set(named) <= set(bv.load_papers())
