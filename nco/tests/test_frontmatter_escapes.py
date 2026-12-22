"""Damaged math escapes in frontmatter and page text.

In a double-quoted YAML string `\\t` becomes a TAB, so "$C\\tanh$" loads as "$C<TAB>anh$"; in a single-quoted one
`\\\\tanh` stays two backslashes. nco/tools/build_views.py refuses both in every frontmatter string, and
tests/check_docs.sh refuses them in the text of every wiki page (where the generated tables copy them).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGE = (
    ROOT / "content" / "wiki" / "papers" / "Example_Author_2020.md"
)  # never read or written; only names the page in messages


def problems(fm_text: str) -> str:
    """The SystemExit message of parse_frontmatter, or '' when the frontmatter is accepted."""
    try:
        bv.parse_frontmatter(fm_text, PAGE)
    except SystemExit as e:
        return str(e)
    return ""


def test_tab_from_double_quotes_is_refused_with_the_fix():
    msg = problems('rows:\n  view:\n    - [a, "Scaled dot product, $C\\tanh$ with $C=10$"]\n')
    assert "TAB" in msg and "single-quoted" in msg
    assert "frontmatter /rows/view[0][1]" in msg and "Example_Author_2020.md" in msg


@pytest.mark.parametrize("escape", ["\\b", "\\f", "\\r", "\\n"])  # \beta, \frac, \rho, \nabla in double quotes
def test_other_control_characters_are_refused(escape):
    assert "single-quoted" in problems(f'title: "${escape}eta$"\n')


def test_any_backslash_in_double_quoted_math_is_refused():
    """Even a correctly escaped double-quoted string: math is written one way, single-quoted."""
    msg = problems('title: "$C\\\\tanh$"\n')
    assert "double-quoted" in msg and "line 1" in msg


def test_double_quotes_without_math_or_backslash_pass():
    assert problems('a: "plain, with: a colon"\nb: "$x$ and $y$"\nc: "C:\\\\path"\n') == ""


def test_doubled_backslash_in_single_quotes_is_refused():
    msg = problems("rows:\n  view:\n    - ['minus edge cost/$\\\\sqrt{2}$']\n")
    assert "doubled backslash" in msg and "\\tanh" in msg


@pytest.mark.parametrize(
    "fm_text",
    [
        "title: '$C\\tanh$ with $C=10$'\n",  # single quotes, single backslash
        "title: '$\\begin{matrix} a \\\\ b \\end{matrix}$'\n",  # a real LaTeX line break before a space
        "title: plain text\nkeys: [1, 2]\n",
        "notes: |\n  first line\n  $x$ on the second line\n",  # real newlines of a block string
    ],
)
def test_good_math_passes(fm_text):
    assert problems(fm_text) == ""


def test_real_wiki_frontmatter_passes():
    """Every wiki page's frontmatter is clean (four pages once had damaged escapes)."""
    bv.check_all_frontmatter()


@pytest.mark.skipif(shutil.which("bash") is None or shutil.which("perl") is None, reason="needs bash and perl")
@pytest.mark.parametrize(
    "line, found",
    [
        ("| a | $C\tanh$ | c |", "TAB"),  # the damage as the generated tables copy it
        ("| a | $C\\\\tanh$ | c |", "doubled backslash"),
        ("| a | `print('\\\\n')` | c |", None),  # inline code is skipped
        ("| a | $a \\\\ b$ | c |", None),  # a LaTeX line break before a space is fine
    ],
)
def test_check_docs_scans_page_text(tmp_path: Path, line: str, found: str | None):
    """The math check of core/tools/check_wiki.sh, run on one page in a copy of the wiki layout."""
    script = (ROOT / "core" / "tools" / "check_wiki.sh").read_text(encoding="utf-8")
    start = script.index('escapes=$(cd "$DOCS" && perl')
    end = script.index("$(find . -name '*.md' | sort))", start) + len("$(find . -name '*.md' | sort))")
    (tmp_path / "page.md").write_text(f"# Page\n\n| A | B | C |\n|---|---|---|\n{line}\n", encoding="utf-8")
    snippet = f'DOCS="{tmp_path.as_posix()}"\n{script[start:end]}\nprintf "%s" "$escapes"\n'
    out = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True).stdout
    if found is None:
        assert out == ""
    else:
        assert found in out and "page.md:5" in out


def test_frontmatter_that_is_not_yaml_names_the_page_and_the_line_of_the_file():
    msg = problems("title: fine\nnote: 'a \\' quote'\n")  # the second line of the frontmatter, line 3 of the file
    assert "Example_Author_2020.md: frontmatter does not parse (line 3): " in msg
    assert "\n" not in msg


def test_an_impossible_date_names_the_page_too():
    assert "Example_Author_2020.md: frontmatter does not parse: " in problems("date: 2020-13-45\n")
