"""Tests of nco/tools/export_listed.py: the draft entries of `content/meta/listed.yaml` made from paper pages.

The pages here are made up, except one test that takes the first real paper page there is (whatever it is).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("export_listed", ROOT / "nco" / "tools" / "export_listed.py")
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

PAGE = {
    "title": "A made-up solver (Other et al., 2021)",
    "sources": [
        {"id": "arxiv", "resource": "https://arxiv.org/abs/2101.00001", "title": "arXiv:2101.00001v3, 5 Jan 2021"},
        {"id": "code", "resource": "https://github.com/other/code", "title": "official repository"},
    ],
    "facets": {
        "scope": "neuro-co",
        "domains": ["routing"],
        "problems": ["tsp", "cvrp"],
        "solver": {
            "role": ["construct"],
            "learner": ["task-model"],
            "learned_output": ["node-or-edge-choice"],
            "composition": ["standalone"],
            "generality": ["single-problem"],
            "generation": "autoregressive",
        },
        "environment": {"fleet": ["single-tour"]},
        "training": {"paradigm": ["rl"]},
        "inference": ["greedy"],
        "components": {
            "embedding": ["linear-projection"],
            "encoder": ["self-attention"],
            "decoder": ["context-node"],
            "decision-head": ["dot-product-pointer"],
            "feasibility": ["mask"],
        },
        "unrelated": "dropped",
    },
}


def test_source_version_comes_from_the_title_in_either_form():
    assert ex.source_address(PAGE) == "https://arxiv.org/abs/2101.00001v3"
    other = {"sources": [{"resource": "https://arxiv.org/abs/1803.08475", "title": "Attention, Learn (arXiv v3)"}]}
    assert ex.source_address(other) == "https://arxiv.org/abs/1803.08475v3"


def test_source_is_a_todo_when_no_version_is_named_or_the_source_is_not_arxiv():
    no_version = {
        "sources": [{"resource": "https://arxiv.org/abs/2310.07985", "title": "arXiv:2310.07985, NeurIPS 2023"}]
    }
    elsewhere = {"sources": [{"resource": "https://proceedings.neurips.cc/x", "title": "Camera-ready v2"}]}
    assert ex.source_address(no_version) == ex.TODO
    assert ex.source_address(elsewhere) == ex.TODO
    assert ex.source_address({}) == ex.TODO


@pytest.mark.parametrize(
    ("page_title", "entry_title"),
    [
        ("Pointer Networks (Vinyals et al., NeurIPS 2015)", "Pointer Networks (Vinyals et al.)"),
        ("Multi-Action Self-Improvement (Luttmann and Xie, 2025)", "Multi-Action Self-Improvement (Luttmann and Xie)"),
        ("Learning over Graphs (Dai, Khalil et al., NIPS 2017)", "Learning over Graphs (Dai, Khalil et al.)"),
        ("A Foundation Model (Gui et al., arXiv 2026)", "A Foundation Model (Gui et al.)"),
        ("A Benchmark (Berto et al.)", "A Benchmark (Berto et al.)"),
        ("Attention Is All You Need", "Attention Is All You Need"),
    ],
)
def test_the_venue_and_the_year_are_dropped_from_the_brackets_of_a_title(page_title: str, entry_title: str) -> None:
    assert ex.entry_title(page_title) == entry_title


def test_an_entry_has_the_fields_of_4_8_and_only_the_facets_an_entry_may_hold():
    entry = ex.draft_entry("Other_Author_2021", PAGE)
    assert list(entry) == ["key", "title", "year", "source", "facets", "described_in", "checked"]
    assert entry["year"] == 2021 and entry["title"] == "A made-up solver (Other et al.)"
    assert set(entry["facets"]) == {"scope", "domains", "problems", "solver", "training", "inference", "components"}
    assert entry["described_in"] == {"tsp": "TODO", "cvrp": "TODO"}
    assert entry["checked"] == {"by": "TODO", "at": "TODO"}


def test_todos_name_what_is_left_and_nothing_else():
    entry = ex.draft_entry("Other_Author_2021", PAGE)
    assert ex.todos(entry) == ["described_in.tsp", "described_in.cvrp", "checked.by", "checked.at"]
    entry["described_in"] = {"tsp": "Sec. 3", "cvrp": "Sec. 4"}
    entry["checked"] = {"by": "tool/m#second-agent", "at": "2026-12-12"}
    assert ex.todos(entry) == []
    entry["source"] = ex.TODO
    assert ex.todos(entry) == ["source"]


def test_the_default_leaves_out_the_paper_the_public_wiki_keeps_and_the_rest_are_in_key_order():
    papers = {"B_Two_2021": PAGE, "RLOPTW_Gama_2021": PAGE, "A_One_2020": PAGE}
    assert [e["key"] for e in ex.draft(papers)] == ["A_One_2020", "B_Two_2021"]
    assert [e["key"] for e in ex.draft(papers, exclude=())] == ["A_One_2020", "B_Two_2021", "RLOPTW_Gama_2021"]


REAL = sorted((ROOT / "content" / "wiki" / "papers").glob("*_*.md"))


@pytest.mark.skipif(not REAL, reason="no paper page")
@pytest.mark.parametrize("page", REAL, ids=lambda p: p.stem)
def test_every_real_page_gives_an_entry_the_builder_takes_once_the_todos_are_filled(page):
    """The facets copied from a page are all values the builder accepts for an entry, and a TODO is refused by it."""
    fm = yaml.safe_load(page.read_text(encoding="utf-8").split("---")[1])
    entry = ex.draft_entry(page.stem, fm)
    with pytest.raises(SystemExit, match="source|checked"):
        ex.wiki.check_listed_entry("listed.yaml", entry)
    assert ex.refusal(entry) is None


def test_refusal_says_why_the_builder_would_not_take_an_entry():
    assert ex.refusal(ex.draft_entry("Other_Author_2021", PAGE)) is None
    bad = {**PAGE, "facets": {**PAGE["facets"], "solver": {"role": ["construct"]}}}
    assert "facets.solver" in ex.refusal(ex.draft_entry("Other_Author_2021", bad))


def test_an_address_that_carries_its_version_is_taken_and_a_different_title_version_is_a_todo():
    carried = {"sources": [{"resource": "https://arxiv.org/abs/2308.14104v3", "title": "ELG (arXiv v3)"}]}
    only_address = {"sources": [{"resource": "https://arxiv.org/abs/2308.14104v3", "title": "ELG, NeurIPS 2024"}]}
    differ = {"sources": [{"resource": "https://arxiv.org/abs/2308.14104v3", "title": "ELG (arXiv v2)"}]}
    assert ex.source_address(carried) == ex.source_address(only_address) == "https://arxiv.org/abs/2308.14104v3"
    assert ex.source_address(differ) == ex.TODO


def test_notes_name_a_missing_second_check_and_a_year_that_is_not_the_keys():
    fm = {
        **PAGE,
        "status": "draft",
        "sources": [{"resource": "https://arxiv.org/abs/2101.00001", "title": "v2, 5 Jan 2026"}],
    }
    text = " ".join(ex.notes(fm, ex.draft_entry("Other_Author_2021", fm)))
    assert "no `verified`" in text and "key's year 2021" in text
    fm["verified"] = [{"by": "x", "at": "2026-01-01"}]
    assert "no `verified`" not in " ".join(ex.notes(fm, ex.draft_entry("Other_Author_2021", fm)))


def test_check_lists_the_todos_and_its_exit_code_says_whether_any_is_left(tmp_path, capsys):
    path = tmp_path / "draft.yaml"
    path.write_text(ex.dump(ex.draft({"A_One_2020": PAGE, "B_Two_2021": PAGE})), encoding="utf-8")
    assert ex.main(["--check", str(path)]) == 1
    out = capsys.readouterr().out
    assert "A_One_2020: source" not in out and "A_One_2020: described_in.tsp" in out
    assert "2 entries, 2 to finish" in out
    done = yaml.safe_load(path.read_text(encoding="utf-8"))
    for e in done:
        e["described_in"] = dict.fromkeys(e["described_in"], "Sec. 3")
        e["checked"] = {"by": "tool/m#second-agent", "at": "2026-12-12"}
    path.write_text(ex.dump(done), encoding="utf-8")
    assert ex.main(["--check", str(path)]) == 0
    assert "2 entries, 0 to finish" in capsys.readouterr().out


def test_a_todo_in_any_case_and_an_empty_checked_still_count():
    entry = ex.draft_entry("A_One_2020", PAGE)
    entry["described_in"] = {"tsp": "todo: section?", "cvrp": "Sec. 3"}
    entry["checked"] = None
    assert ex.todos(entry) == ["described_in.tsp", "checked.by", "checked.at"]


def test_out_does_not_overwrite_a_file_without_force(tmp_path, monkeypatch):
    monkeypatch.setattr(ex.wiki, "load_papers", lambda: {"A_One_2020": PAGE})
    target = tmp_path / "draft.yaml"
    target.write_text("filled in by hand\n", encoding="utf-8")
    assert ex.main(["--out", str(target)]) == 2
    assert target.read_text(encoding="utf-8") == "filled in by hand\n"
    assert ex.main(["--out", str(target), "--force"]) == 0
    assert yaml.safe_load(target.read_text(encoding="utf-8"))[0]["key"] == "A_One_2020"


def test_exclude_adds_to_the_default_and_include_all_drops_it(monkeypatch, capsys):
    monkeypatch.setattr(
        ex.wiki, "load_papers", lambda: {"A_One_2020": PAGE, "RLOPTW_Gama_2021": PAGE, "B_Two_2021": PAGE}
    )
    keys = lambda argv: [e["key"] for e in yaml.safe_load((ex.main(argv), capsys.readouterr().out)[1])]
    assert keys(["--exclude", "A_One_2020"]) == ["B_Two_2021"]
    assert keys(["--include-all"]) == ["A_One_2020", "B_Two_2021", "RLOPTW_Gama_2021"]


def test_dump_round_trips():
    entries = ex.draft({"A_One_2020": PAGE})
    assert yaml.safe_load(ex.dump(entries)) == entries
