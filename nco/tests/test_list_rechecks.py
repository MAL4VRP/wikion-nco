"""Tests of nco/tools/list_rechecks.py: the shared pages due for a check, read from their `text-check` lines."""

from __future__ import annotations

from nco.tools import list_rechecks as tool

SINCE = "Text last checked 2026-01-02 by an AI agent. Papers added or changed since: "


def page(wiki, name, line):
    path = wiki / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# x\n\n<!-- generated:begin text-check -->\n{line}\n<!-- generated:end text-check -->\n")


def test_the_order_is_unchecked_then_most_papers_then_oldest(tmp_path):
    page(tmp_path, "a.md", SINCE + "[`A_B_2000`](x.md).")
    page(tmp_path, "b.md", SINCE + "[`A_B_2000`](x.md), [`C_D_2001`](https://arxiv.org/abs/0000.00000).")
    page(tmp_path, "c.md", "Text last checked 2025-01-02 by a person. Papers added or changed since: [a](x.md).")
    page(tmp_path, "d.md", "Text changed since its last check.")
    page(tmp_path, "e.md", "Text last checked 2026-01-02 by an AI agent.")
    (tmp_path / "f.md").write_text("no block\n")
    assert [(p, n) for p, _, n in tool.due(tmp_path)] == [("d.md", 0), ("b.md", 2), ("c.md", 1), ("a.md", 1)]


def test_it_reads_the_line_the_build_writes():
    """The words the tool looks for are those of the generator."""
    source = (tool.ROOT / "nco/tools/build_views.py").read_text(encoding="utf-8")
    for words in ("Text last checked ", tool.SINCE.strip()):
        assert words in source


def test_it_runs_on_the_wiki(capsys):
    assert tool.main([]) == 0
    assert "page(s) to check again" in capsys.readouterr().out
