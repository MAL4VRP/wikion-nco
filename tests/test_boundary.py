"""`core` never depends on the topic.

It searches the files of core for the topic's words. The lines found must be exactly those of
tests/boundary_accepted.txt, which is empty (`test_no_line_of_core_is_accepted`): a line that names the topic is
reworded, not listed. A word list catches names, not every dependency.
"""

import re
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
# What is core: `core/`, and the two pull request tools that stay in root `tools/` because workflows and checks name
# them there. The code step is the topic's (its roles, workflow, rules and
# checks, under nco/). The OpenCode template and its check are root glue, which may name both: they hold adapters for
# the roles.
CORE = [
    "core/**/*",
    "tools/check_pr_base.py",
    "tools/check_pr_policy.py",
]
# The lines of core that name the topic, as `path: line` without their numbers, which edits would move. None today.
ACCEPTED = ROOT / "tests" / "boundary_accepted.txt"
USE_VOCABULARY = True  # also search the words of nco/vocabulary.yaml
# Words of the vocabulary that are not searched, each only because a line of core uses it as ordinary English today.
COMMON = {
    "move": "a file is moved (okf-conventions.md, a path changed after a move)",
    "other": "any other (okf-conventions.md)",
    "single": "a single place, def single() (okf-conventions.md, check_pr_base.py)",
}
FIXED = [
    r"\bnco\b",
    r"neuro.?co",
    r"neural.co\b",
    r"combinatorial",
    r"modular.decomposition",
    r"tsp",  # inside words too: TSPs, ATSP
    r"vrp",  # inside words too: CVRP, SDVRP, CVRPTW
    r"routing",
    # Names of problems that the vocabulary does not hold; a test keeps every page under content/wiki/problems/ found.
    r"ffsp",
    r"optw",
    r"team.op",
    r"fjsp",
    r"jssp",
    r"knapsack",
    r"salesman",
    r"max.?cut\b",
    r"\bmvc\b",
    r"\bscp\b",
    r"prize.collecting",
    r"\breinforce\b",
]
TEXT = {".py", ".sh", ".js", ".mjs", ".ts", ".astro", ".md", ".yaml", ".yml", ".json", ".jsonc", ".toml", ".css"}
SKIP = {"node_modules", "dist", ".astro", "__pycache__", ".DS_Store"}


def leaves(value: object) -> Iterator[object]:
    """The values of a vocabulary file, however deeply they are nested; keys are not words of the topic."""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            yield from leaves(item)
    else:
        yield value


def vocabulary_words(path: Path) -> set[str]:
    """Every value of the file, each of which must be a word: an empty one would match every line, and what YAML reads
    as nothing, a boolean or a number would be searched as a word nobody wrote."""
    words = list(leaves(yaml.safe_load(path.read_text(encoding="utf-8"))))
    wrong = [w for w in words if not isinstance(w, str) or not w.strip()]
    assert not wrong, f"values of {path.name} that are not words (quote or remove them): {wrong}"
    assert words, f"{path.name} holds no word, so nothing of it is searched"
    return set(words)


def forbidden(root: Path = ROOT, use_vocabulary: bool = USE_VOCABULARY, common: dict[str, str] = COMMON) -> re.Pattern:
    words: list[str] = []
    if use_vocabulary:
        found = vocabulary_words(root / "nco" / "vocabulary.yaml")
        stale = sorted(set(common) - found)
        assert not stale, f"exceptions that are no longer in the vocabulary, remove them from COMMON: {stale}"
        words = sorted(found - set(common))
    # Not `\b`, which never matches after a word that ends in punctuation.
    return re.compile("|".join(FIXED + [rf"(?<!\w){re.escape(w)}(?!\w)" for w in words]), re.I)


def core_files(root: Path, patterns: list[str]) -> list[Path]:
    """Every file of the patterns. Each pattern must still match one, and each file must be of a kind that is read."""
    found = set()
    for pattern in patterns:
        matched = [
            f for f in root.glob(pattern) if f.is_file() and not SKIP.intersection(f.relative_to(root).parts)
        ]  # only inside the repository: its own location must not matter
        assert matched, f"{pattern} matches no file, so nothing of it was checked: update CORE"
        found.update(matched)
    unread = sorted(f.relative_to(root).as_posix() for f in found if f.suffix not in TEXT)
    assert not unread, f"files of core that are not read, add their kind to TEXT: {unread}"
    return sorted(found)


def references(root: Path, patterns: list[str], words: re.Pattern) -> list[str]:
    return [
        f"{f.relative_to(root).as_posix()}:{n}: {line.strip()}"
        for f in core_files(root, patterns)
        for n, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1)
        if words.search(line)
    ]


def listed(text: str) -> Counter:
    """The accepted lines: one `path: line` per line of the file; blank lines and lines starting with # are not."""
    return Counter(line.strip() for line in text.split("\n") if line.strip() and not line.startswith("#"))


def problems(root: Path, patterns: list[str], words: re.Pattern, accepted: Counter) -> list[str]:
    """What differs from the accepted lines, each occurrence counted: `new:` with its line number, `gone:` without."""
    found = [(re.sub(r":\d+: ", ": ", ref, count=1), ref) for ref in references(root, patterns, words)]
    left = accepted.copy()
    new = []
    for plain, ref in found:
        if left[plain] > 0:
            left[plain] -= 1
        else:
            new.append(f"new: {ref}")
    return new + [f"gone: {plain}" for plain in sorted(left.elements())]


def test_core_never_depends_on_the_topic():
    wrong = problems(ROOT, CORE, forbidden(), listed(ACCEPTED.read_text(encoding="utf-8")))
    assert not wrong, (
        f"core does not name the topic, and {ACCEPTED.name} accepts no line. For a `new:` line, remove or reword the "
        f"reference.\n" + "\n".join(wrong)
    )


def test_no_line_of_core_is_accepted():
    """The exception that the reorganization needed is gone: the list is empty."""
    assert not listed(ACCEPTED.read_text(encoding="utf-8"))


def made_up(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    "line",
    [
        "see nco/rules.md",
        "Neuro-CO",
        "neuroco",
        "Neural Combinatorial",
        "neural CO",
        "modular decomposition",
        "TSP",
        "TSPs and ATSP",
        "cvrp",
        "VRPTW",
        "re-routing",
        "HFFSP",
        "FJSP",
        "JSSP",
        "a knapsack",
        "travelling salesman",
        "MaxCut",
        "Max-Cut",
        "MVC",
        "SCP",
        "prize-collecting",
        "REINFORCE",
    ],
)
def test_a_line_naming_the_topic_is_found(tmp_path, line):
    root = made_up(tmp_path, {"core/a.md": f"fine\n{line}\n"})
    assert references(root, ["core/**/*"], forbidden(root, use_vocabulary=False)) == [f"core/a.md:2: {line}"]


def test_words_that_only_look_like_a_short_name_are_not_found(tmp_path):
    root = made_up(tmp_path, {"core/a.md": "encode ancona, a neural cortex\nit reinforces a mvcc descp max cutoff\n"})
    assert references(root, ["core/**/*"], forbidden(root, use_vocabulary=False)) == []


def test_every_problem_page_of_this_wiki_is_found():
    pages = {p.stem for p in (ROOT / "content" / "wiki" / "problems").rglob("*.md")} - {"index", "taxonomy"}
    assert pages, "no problem page found, so nothing was checked"
    words = forbidden()
    assert not sorted(name for name in pages if not words.search(name)), "add these problem names to FIXED"


def test_the_words_of_the_vocabulary_are_found(tmp_path):
    files = {"core/a.md": "a gizmo and a widget\nthe key colours\n",
             "nco/vocabulary.yaml": "colours:\n  - gizmo\n  - nested: [widget]\n"}  # fmt: skip
    root = made_up(tmp_path, files)
    assert references(root, ["core/**/*"], forbidden(root, True, {})) == ["core/a.md:1: a gizmo and a widget"]


def test_an_excepted_word_is_not_searched_and_one_ending_in_punctuation_is(tmp_path):
    files = {"core/a.md": "any other line\nuses C++ here\n", "nco/vocabulary.yaml": "words: [other, C++]\n"}
    root = made_up(tmp_path, files)
    words = forbidden(root, True, {"other": "ordinary"})
    assert references(root, ["core/**/*"], words) == ["core/a.md:2: uses C++ here"]


@pytest.mark.parametrize(
    ("vocabulary", "common", "message"),
    [
        ("words: []\n", {}, "holds no word"),
        ("words: ['']\n", {}, "not words"),
        ("words: [~]\n", {}, "not words"),
        ("words: [on]\n", {}, "not words"),
        ("words: [3]\n", {}, "not words"),
        ("", {}, "not words"),
        ("words: [gizmo]\n", {"widget": "gone"}, "no longer in the vocabulary"),
    ],
    ids=["no word", "empty", "null", "boolean", "number", "empty file", "stale exception"],
)
def test_a_vocabulary_that_cannot_be_searched_as_written_fails(tmp_path, vocabulary, common, message):
    root = made_up(tmp_path, {"nco/vocabulary.yaml": vocabulary})
    with pytest.raises(AssertionError, match=message):
        forbidden(root, True, common)


@pytest.mark.parametrize(
    ("files", "pattern", "message"),
    [
        ({"core/a.md": "x\n"}, "core/gone.py", "matches no file"),
        ({"core/__pycache__/a.py": "x\n"}, "core/**/*", "matches no file"),
        ({"core/a.md": "x\n", "core/b.ini": "tsp\n"}, "core/**/*", "are not read"),
    ],
    ids=["a listed file is gone", "only skipped files", "an unknown kind of file"],
)
def test_the_search_fails_rather_than_check_nothing(tmp_path, files, pattern, message):
    root = made_up(tmp_path, files)
    with pytest.raises(AssertionError, match=message):
        references(root, [pattern], forbidden(root, use_vocabulary=False))


KNOWN = "# why\n\ncore/a.md: a tsp\ncore/a.md: a tsp\ncore/b.md: routing\n"


def compare(tmp_path: Path, files: dict[str, str], accepted: str = KNOWN) -> list[str]:
    root = made_up(tmp_path, files)
    return problems(root, ["core/**/*"], forbidden(root, use_vocabulary=False), listed(accepted))


SAME = {"core/a.md": "a tsp\nfine\na tsp\n", "core/b.md": "routing\n"}


def test_the_accepted_lines_pass_wherever_they_are_in_their_file(tmp_path):
    assert compare(tmp_path, SAME | {"core/b.md": "one\ntwo\n  routing  \n"}) == []


@pytest.mark.parametrize(
    ("files", "wrong"),
    [
        ({"core/b.md": "routing\nnco\n"}, ["new: core/b.md:2: nco"]),
        ({"core/b.md": "fine\n"}, ["gone: core/b.md: routing"]),
        ({"core/b.md": "nco\n"}, ["new: core/b.md:1: nco", "gone: core/b.md: routing"]),
        ({"core/a.md": "a tsp\n"}, ["gone: core/a.md: a tsp"]),
        ({"core/a.md": "a tsp\na tsp\na tsp\n"}, ["new: core/a.md:3: a tsp"]),
        ({"core/b.md": "routing, and more\n"}, ["new: core/b.md:1: routing, and more", "gone: core/b.md: routing"]),
        ({"core/c.md": "routing\n"}, ["new: core/c.md:1: routing"]),
    ],
    ids=["added", "removed", "swapped", "one of two removed", "a third copy", "edited", "in another file"],
)
def test_any_other_line_is_named(tmp_path, files, wrong):
    assert compare(tmp_path, SAME | files) == wrong


def test_trailing_spaces_in_an_entry_do_not_matter(tmp_path):
    assert compare(tmp_path, SAME, KNOWN.replace("routing\n", "routing  \n")) == []
