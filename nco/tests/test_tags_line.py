"""Tests of the generated `tags:` line of a paper page (nco/tools/build_views.py, `update_tags`).

A paper page whose frontmatter had no `tags: [...]` line used to pass the build unchanged, so its tags stayed missing
until tests/check_docs.sh failed on the category checks (found while porting RADAR_Yi_2026). The build now
refuses such a page.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

FM = {"keywords": ["example"], "facets": {"scope": "neuro-co", "domains": ["routing"]}}


def page(tmp_path: Path, frontmatter: str) -> Path:
    path = tmp_path / "Example_Author_2020.md"
    path.write_text(f"---\ntype: paper\n{frontmatter}---\n# Example\n\ntags: [not, frontmatter]\n", encoding="utf-8")
    return path


@pytest.fixture(autouse=True)
def _root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bv, "ROOT", tmp_path)


def test_tags_line_is_regenerated_from_the_facets(tmp_path: Path):
    new = bv.update_tags(page(tmp_path, "tags: [paper]\n"), FM)
    assert "tags: [paper, example, scope/neuro-co, domain/routing]\n" in new
    assert new.endswith("tags: [not, frontmatter]\n")  # the body is left alone


@pytest.mark.parametrize("frontmatter", ["", "tags: [paper]\ntags: [paper]\n"])
def test_page_without_exactly_one_tags_line_is_refused(tmp_path: Path, frontmatter: str):
    with pytest.raises(SystemExit, match="exactly one one-line `tags: \\[...\\]`"):
        bv.update_tags(page(tmp_path, frontmatter), FM)


def test_every_paper_page_has_one_tags_line():
    for path in sorted((ROOT / "content" / "wiki" / "papers").glob("*_*.md")):
        fm_text, _ = bv.split_frontmatter(path.read_text(encoding="utf-8"))
        assert fm_text.count("\ntags: [") + fm_text.startswith("tags: [") == 1, path.name
