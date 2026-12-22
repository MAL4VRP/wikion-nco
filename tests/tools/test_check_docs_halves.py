"""The wiki checker is split in a core half and a topic half that tests/check_docs.sh runs in one list: a half or a
check that goes missing must fail, not leave fewer lines and "All checks passed." """

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
CORE, TOPIC, COMMAND = "core/tools/check_wiki.sh", "nco/tools/check_topic.sh", "tests/check_docs.sh"
RESULT = re.compile(r"(?m)^  (ok|FAIL|warn\w*)\s+(.*)$")
IGNORE = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache", "*.pt", ".venv")
# What the command reads, so that a copy for a test stays small whatever else the checkout holds.
READ = ("wikion.yaml", "AGENTS.md", "content", "core", "nco", "tools", "tests")

pytestmark = pytest.mark.skipif(shutil.which("uv") is None or shutil.which("perl") is None, reason="needs uv and perl")


def bash(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", *args], cwd=cwd, capture_output=True, text=True, timeout=600)


def calls(text: str) -> list[str]:
    return re.findall(r"(?m)^\s*run (check_\w+)", text)


def checks(path: str) -> list[str]:
    return re.findall(r"(?m)^(check_\w+)\(\) \{", (ROOT / path).read_text(encoding="utf-8"))


def test_the_command_runs_every_check_of_both_halves_once():
    called = calls((ROOT / COMMAND).read_text(encoding="utf-8"))
    assert sorted(called) == sorted(checks(CORE) + checks(TOPIC)) != []


@pytest.mark.parametrize("half", [CORE, TOPIC])
def test_a_half_run_alone_runs_every_check_of_its_own(half):
    assert sorted(calls((ROOT / half).read_text(encoding="utf-8"))) == sorted(checks(half))


@pytest.fixture(scope="module")
def runs() -> dict[str, subprocess.CompletedProcess]:
    return {name: bash(name, *args) for name, args in [(COMMAND, []), (CORE, [str(ROOT)]), (TOPIC, [str(ROOT)])]}


@pytest.mark.parametrize("name", [COMMAND, CORE, TOPIC])
def test_a_run_uses_nothing_that_is_not_defined(runs, name):
    """An unset variable or a missing helper inside `$( )` empties a check, which then passes. The checks may fail here:
    on a paper branch they do until the derived files are assembled."""
    done = runs[name]
    assert done.returncode in (0, 1) and re.search(r"(All checks passed\.|Some checks FAILED\.)\n\Z", done.stdout), done
    assert not re.search(r"unbound variable|command not found|syntax error", done.stderr), done.stderr


@pytest.mark.parametrize("path", [COMMAND, CORE, TOPIC])
def test_every_check_is_called_plainly(path):
    """In a pipeline, a background job or a substitution a check prints FAIL and the failure is forgotten."""
    text = (ROOT / path).read_text(encoding="utf-8")
    lines = [line.strip() for line in text.split("\n") if re.match(r"\s*run check_", line)]
    assert lines and [line for line in lines if re.search(r"[|;&<>`]|\$\(", line)] == []


def test_a_half_is_never_read_without_a_guard():
    """Without one, a missing half leaves every one of its checks unrun."""
    read = [line.strip() for path in (COMMAND, TOPIC) for line in (ROOT / path).read_text(encoding="utf-8").split("\n")]
    sourced = [line for line in read if line.startswith(". ")]
    assert len(sourced) >= 3 and [line for line in sourced if "||" not in line] == []


def test_a_failure_is_cleared_in_one_place_only():
    """A second `fail=0` would forget the failures before it."""
    found = [
        path
        for path in (COMMAND, CORE, TOPIC)
        for line in (ROOT / path).read_text(encoding="utf-8").split("\n")
        if re.search(r"\bfail=0\b", line)
    ]
    assert found == [CORE]


def test_the_two_halves_give_the_lines_of_the_command(runs):
    def lines(name: str) -> list[tuple[str, str]]:
        return RESULT.findall(runs[name].stdout)

    core = {text for _, text in lines(CORE)}
    # run alone, the core half names only its own rule folders in the tool-path line
    alone = {t for t in core if t.endswith("name no tool adapter path")}
    whole = {text for _, text in lines(COMMAND)}
    assert core and lines(TOPIC)
    assert (core - alone) | {text for _, text in lines(TOPIC)} <= whole
    assert len(lines(CORE)) + len(lines(TOPIC)) == len(lines(COMMAND))


@pytest.mark.parametrize("papers", ["listed", "none"])
def test_an_empty_list_of_keys_matches_no_empty_mention(tmp_path, papers):
    """With no review, or no processed paper, the keys must hold no empty one, which matches two backticks."""
    for name in READ:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, tmp_path / name, ignore=IGNORE)
        else:
            shutil.copy(source, tmp_path / name)
    shutil.rmtree(tmp_path / "content" / "wiki" / "reviews", ignore_errors=True)
    if papers == "none":
        registry = tmp_path / "content" / "wiki" / "papers" / "index.md"
        rows = registry.read_text(encoding="utf-8").split("\n")
        registry.write_text("\n".join(r for r in rows if not r.startswith("| [")), encoding="utf-8")
    index = tmp_path / "content" / "wiki" / "index.md"
    index.write_text(index.read_text(encoding="utf-8") + "\nAn empty pair: ```` and ``.\n", encoding="utf-8")
    done = bash(CORE, str(tmp_path), cwd=tmp_path)
    assert "every code-style mention of a processed paper is linked" in {
        text for _, text in RESULT.findall(done.stdout)
    }


def stub(tmp_path: Path, core: str, topic: str | None) -> Path:
    """The command on made-up halves."""
    (tmp_path / "wikion.yaml").write_text("topic: made-up\n", encoding="utf-8")
    for path, text in [(CORE, core), (TOPIC, topic)]:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        if text is not None:
            (tmp_path / path).write_text(text, encoding="utf-8")
    command = tmp_path / COMMAND
    command.parent.mkdir(exist_ok=True)
    shutil.copy(ROOT / COMMAND, command)
    return command


def stub_halves(without: str = "", silent: str = "", failing: str = "") -> tuple[str, str]:
    """The real helpers of the core half with every check replaced by one that prints a line."""
    real = (ROOT / CORE).read_text(encoding="utf-8")
    helpers = real[: real.index("# The paths and registries")] + "core_setup() { :; }\ntopic_setup() { :; }\n"
    body = {silent: ":", failing: 'bad "stub failure"'}
    found = [f"{n}() {{ {body.get(n, 'pass stub')}; }}" for n in checks(CORE) + checks(TOPIC) if n != without]
    return helpers + "\n".join(found) + "\n", "# made-up topic half\n"


def test_a_stub_of_every_check_passes(tmp_path):
    done = bash(str(stub(tmp_path, *stub_halves())), cwd=tmp_path)
    assert done.returncode == 0 and "All checks passed." in done.stdout, done.stdout + done.stderr


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"without": "check_links"}, "the check check_links is missing"),
        ({"silent": "check_tables"}, "the check check_tables printed no result"),
        ({"failing": "check_registry_lists"}, "stub failure"),
    ],
    ids=["missing", "prints nothing", "an early failure is kept"],
)
def test_a_check_that_does_not_report_fails_the_command(tmp_path, change, message):
    done = bash(str(stub(tmp_path, *stub_halves(**change))), cwd=tmp_path)
    assert done.returncode == 1 and message in done.stdout, done.stdout + done.stderr


@pytest.mark.parametrize("which", ["missing", "broken"])
def test_a_half_that_cannot_be_read_stops_the_command(tmp_path, which):
    core, _ = stub_halves()
    done = bash(str(stub(tmp_path, core, None if which == "missing" else "check_x() {\n")), cwd=tmp_path)
    assert done.returncode == 2 and "All checks passed." not in done.stdout, done.stdout + done.stderr


@pytest.mark.parametrize("half", [CORE, TOPIC])
@pytest.mark.parametrize("args", [[], ["core"]], ids=["no root", "not a root"])
def test_a_half_refuses_what_is_not_a_repository(half, args):
    done = bash(half, *args)
    assert done.returncode == 2 and done.stdout == ""


def copy(tmp_path: Path) -> Path:
    tree = tmp_path / "repo"
    tree.mkdir()
    for name in READ:
        if (ROOT / name).is_dir():
            shutil.copytree(ROOT / name, tree / name, ignore=IGNORE)
        else:
            shutil.copy(ROOT / name, tree / name)
    return tree


def test_a_trust_report_that_cannot_be_made_fails(tmp_path):
    tree = copy(tmp_path)
    vocabulary = tree / "nco" / "vocabulary.yaml"
    text = vocabulary.read_text(encoding="utf-8")
    vocabulary.write_text(re.sub(r"(?m)^geometry:", "geometry: {", text), encoding="utf-8")
    done = bash(COMMAND, cwd=tree)
    assert done.returncode == 1 and "  FAIL  trust report could not be made" in done.stdout, done.stdout


def test_a_rule_folder_that_is_gone_fails(tmp_path):
    tree = copy(tmp_path)
    shutil.rmtree(tree / "nco" / "agents")
    done = bash(COMMAND, cwd=tree)
    assert done.returncode == 1
    assert "FAIL  rules named to the tool-path check but missing: nco/agents" in done.stdout, done.stdout
