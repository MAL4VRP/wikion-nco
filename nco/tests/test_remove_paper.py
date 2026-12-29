"""Tests of nco/tools/remove_paper.py: the text it takes out, and the tool itself run on a throwaway clone."""

from __future__ import annotations

import shutil
import subprocess
import sys

import pytest
import yaml

from nco.tools import remove_paper as tool

PAGE = """---
sources:
  - id: A_B_2000
    resource: ../../papers/A_B_2000.md
    title: "A"
  - id: C_D_2001
    resource: https://arxiv.org/abs/0000.00000v1
    title: "C"
    listed: true
generated: {by: x, at: 2026-01-01T00:00:00+00:00}
---
Text.

[^A_B_2000]: [`A_B_2000`](../../papers/A_B_2000.md), Sec. 1,
    continued.
[^C_D_2001]: [`C_D_2001`](https://arxiv.org/abs/0000.00000v1).
"""
HERE, TARGET = "problems/routing/tsp.md", "papers/A_B_2000.md"


def test_only_the_sources_and_footnotes_of_the_page_go():
    new = tool.drop_footnotes(tool.drop_sources(PAGE, HERE, TARGET), HERE, TARGET)
    assert "A_B_2000" not in new and "continued" not in new
    assert new.count("C_D_2001") == 3


def test_the_last_source_takes_its_heading():
    only = PAGE.replace("  - id: C_D_2001\n    resource: https://arxiv.org/abs/0000.00000v1\n", "")
    only = only.replace('    title: "C"\n    listed: true\n', "")
    assert "sources:" not in tool.drop_sources(only, HERE, TARGET)


def test_dropping_a_listed_entry_keeps_every_other_line():
    text = "# c\n- key: A_B_2000\n  facets:\n    domains:\n    - routing\n- key: C_D_2001\n  year: 2001\n# end\n"
    assert tool.drop_entry(text, "A_B_2000") == "# c\n- key: C_D_2001\n  year: 2001\n# end\n"
    assert tool.drop_entry(text, "A_B_20") == text


def test_a_page_with_no_counting_check_is_not_moved_down():
    fm = {
        "generated": {"at": "2026-02-01T00:00:00+00:00"},
        "verified": [{"by": "a/b", "at": "2026-01-01T00:00:00+00:00"}],
    }
    with pytest.raises(SystemExit, match="no `verified` entry that counts"):
        tool.listed_entry("A_B_2000", fm)


@pytest.mark.parametrize(
    "extra",
    [
        "Hand-written.[^A_B_2000]",  # still used
        "[^A_B_2000]: see [both](../../papers/A_B_2000.md) and [other](https://example.org).",
    ],
)
def test_a_footnote_still_needed_is_kept(extra):
    text = PAGE.replace("Text.", extra) if extra.startswith("Hand") else "---\ntitle: x\n---\n" + extra + "\n"
    assert "[^A_B_2000]:" in tool.drop_footnotes(text, HERE, TARGET)


def test_an_unusual_layout_is_refused_and_not_damaged():
    with pytest.raises(SystemExit, match="edit it by hand"):
        tool.drop_sources(PAGE.replace('    title: "A"\n', '\n    title: "A"\n'), HERE, TARGET)
    with pytest.raises(SystemExit, match="edit listed.yaml by hand"):
        tool.drop_entry('- key: "A_B_2000"\n  year: 2000\n', "A_B_2000")


def test_the_newest_counting_check_is_the_one_taken(monkeypatch):
    monkeypatch.setattr(tool.wiki, "check_listed_entry", lambda *_: None)
    fm = {
        "title": "A (B, 2000)",
        "sources": [{"resource": "https://arxiv.org/abs/0000.00000v1", "title": "arXiv v1"}],
        "facets": {"problems": ["tsp"]},
        "described_in": {"tsp": "Sec. 1"},
        "generated": {"at": "2026-02-01T00:00:00+00:00"},
        "verified": [
            {"by": "old/x", "at": "2026-01-01T00:00:00+00:00"},
            {"by": "new/x", "at": "2026-04-01T00:00:00+00:00"},
            {"by": "mid/x", "at": "2026-03-01T00:00:00+00:00"},
            "not an entry",
        ],
    }
    assert tool.listed_entry("A_B_2000", fm)["checked"] == {"by": "new/x", "at": "2026-04-01T00:00:00+00:00"}


@pytest.fixture
def clone(tmp_path):
    """A clone of the repository with the tool as it is here."""
    path = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(tool.ROOT), str(path)], check=True)
    shutil.copy(tool.__file__, path / "nco" / "tools" / "remove_paper.py")
    who = ["-c", "user.name=test", "-c", "user.email=test@example.org"]
    subprocess.run(["git", "-C", str(path), *who, "commit", "-qam", "tool as here", "--allow-empty"], check=True)
    return path


def run(clone, *args, branch):
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", "-B", branch], check=True)
    command = [sys.executable, str(clone / "nco" / "tools" / "remove_paper.py"), *args]
    return subprocess.run(command, cwd=clone, capture_output=True, text=True)


def listed_keys(clone):
    return [e["key"] for e in yaml.safe_load((clone / "content/meta/listed.yaml").read_text(encoding="utf-8"))]


def listed_only_key(clone):
    """A listed entry whose paper has no page and that no page cites: the first entry of the list may get a page, or
    be cited in code style, one day (the tool then stops on the lines that still hold the key)."""
    texts = [path.read_text(encoding="utf-8") for path in (clone / "content/wiki/papers").glob("*.md")]
    for key in listed_keys(clone):
        if not (clone / f"content/wiki/papers/{key}.md").is_file() and not any(key in text for text in texts):
            return key
    pytest.skip("every listed paper has a page or is cited by one")


def test_it_moves_a_page_down(clone):
    key = "RLOPTW_Gama_2021"
    if not (clone / f"content/wiki/papers/{key}.md").is_file():
        pytest.skip("the wiki has no page to move")
    done = run(clone, key, "--keep-listed", branch=f"move/{key}")
    assert done.returncode == 0, done.stdout + done.stderr
    assert key in listed_keys(clone)
    assert not (clone / f"content/code/{key}").exists()
    assert not (clone / f"content/wiki/papers/{key}.md").exists()


def test_it_removes_a_listed_entry(clone):
    key = listed_only_key(clone)
    done = run(clone, key, branch=f"move/{key}")
    assert done.returncode == 0, done.stdout + done.stderr
    assert key not in listed_keys(clone)


def test_it_refuses_another_branch(clone):
    done = run(clone, "A_B_2000", branch="other")
    assert done.returncode == 1 and "work on the branch move/A_B_2000" in done.stderr


def has_page(clone, key="RLOPTW_Gama_2021"):
    if not (clone / f"content/wiki/papers/{key}.md").is_file():
        pytest.skip("the wiki has no page to remove")
    return key


def test_a_full_removal_names_the_hand_written_lines(clone):
    key = has_page(clone)
    done = run(clone, key, branch=f"move/{key}")
    assert not (clone / f"content/wiki/papers/{key}.md").exists()
    assert key not in listed_keys(clone)
    assert "content/wiki/log.md" in done.stdout


@pytest.mark.parametrize(
    "arg, said",
    [("rloptw_gama_2021", "no page and no listed entry"), ("RLOPTW_Gama_2021", "would be lost")],
)
def test_it_refuses_before_any_change(clone, arg, said):
    key = has_page(clone)
    (clone / f"content/code/{key}/notes.txt").write_text("mine\n")
    done = run(clone, arg, branch=f"move/{arg}")
    assert done.returncode == 1 and said in done.stderr
    assert (clone / f"content/wiki/papers/{key}.md").is_file()
    assert (clone / f"content/code/{key}/notes.txt").is_file()


def test_it_refuses_a_changed_tree_and_a_listed_paper_to_keep(clone):
    key = listed_only_key(clone)
    done = run(clone, key, "--keep-listed", branch=f"move/{key}")
    assert done.returncode == 1 and "already only a listed entry" in done.stderr
    with (clone / "README.md").open("a") as readme:
        readme.write("x\n")
    done = run(clone, key, branch=f"move/{key}")
    assert done.returncode == 1 and "has changes" in done.stderr
    assert key in listed_keys(clone)


def test_only_the_registry_row_of_the_key_goes():
    text = "| Key | T |\n|---|---|\n| [`A_B_2000`](A_B_2000.md) | a |\n| [`C_D_2001`](C_D_2001.md) | see `A_B_2000` |\n"
    assert tool.drop_row(text, "A_B_2000") == text.replace("| [`A_B_2000`](A_B_2000.md) | a |\n", "")


def test_it_removes_a_benchmark_page(clone):
    folder = clone / "content/wiki/benchmarks"
    pages = sorted(p for p in folder.glob("*.md") if p.name != "index.md")
    if not pages:
        pytest.skip("the wiki has no benchmark page")
    key = pages[0].stem
    done = run(clone, key, "--keep-listed", branch=f"move/{key}")
    assert done.returncode == 1 and "only a paper page is moved down" in done.stderr
    assert pages[0].is_file()
    done = run(clone, key, branch=f"move/{key}")
    assert not pages[0].exists(), done.stderr
    libraries = (clone / "content/wiki/benchmarks/libraries.md").read_text(encoding="utf-8")
    assert f"- id: {key}" not in libraries
    assert f"[`{key}`]({key}.md)" not in (folder / "index.md").read_text(encoding="utf-8")
    assert f"Lines that still hold {key}" in done.stdout


def test_it_removes_a_review_page(clone):
    key = "Survey_Nobody_2000"
    folder = clone / "content/wiki/reviews"
    (folder / f"{key}.md").write_text("---\ntype: review\n---\n\n# A review\n", encoding="utf-8")
    with (folder / "index.md").open("a", encoding="utf-8") as index:
        index.write(f"| [`{key}`]({key}.md) | A review | all | nobody, 2000-01-01 |\n")
    subprocess.run(["git", "-C", str(clone), "add", "content/wiki/reviews"], check=True)
    who = ["-c", "user.name=test", "-c", "user.email=test@example.org"]
    subprocess.run(["git", "-C", str(clone), *who, "commit", "-qm", "a review"], check=True)
    done = run(clone, key, branch=f"move/{key}")
    assert done.returncode == 0, done.stdout + done.stderr
    assert not (folder / f"{key}.md").exists()
    assert key not in (folder / "index.md").read_text(encoding="utf-8")


def test_it_removes_a_listed_benchmark(clone):
    path = clone / "content/meta/listed-benchmarks.yaml"
    keys = [e["key"] for e in yaml.safe_load(path.read_text(encoding="utf-8")) or []]
    if not keys:
        pytest.skip("the wiki has no listed benchmark")
    done = run(clone, keys[0], branch=f"move/{keys[0]}")
    assert done.returncode == 0, done.stdout + done.stderr
    assert [e["key"] for e in yaml.safe_load(path.read_text(encoding="utf-8")) or []] == keys[1:], done.stderr
