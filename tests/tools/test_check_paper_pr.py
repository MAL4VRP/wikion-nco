"""tools/check_paper_pr.py ends a failed run with the name of the step that failed."""

import pytest

from tools import check_paper_pr


@pytest.mark.parametrize(
    ("failing", "named"),
    [
        ("check_pr_policy.py", "tools/check_pr_policy.py"),
        ("--assemble", "tools/build_views.py --assemble"),
        ("tests/check_docs.sh", "bash tests/check_docs.sh"),
        ("tools/check_sources.py", "tools/check_sources.py"),
    ],
)
def test_the_last_line_names_the_failed_step(monkeypatch, capsys, failing, named):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(check_paper_pr.shutil, "copytree", lambda *_a, **_k: None)
    monkeypatch.setattr(check_paper_pr, "run", lambda command, _cwd: any(part.endswith(failing) for part in command))
    assert check_paper_pr.main() == 1
    assert capsys.readouterr().err.rstrip().split("\n")[-1] == f"Paper PR check FAILED at: {named}"


@pytest.mark.parametrize("md", [["/venv/bin/rumdl"], ["uvx", "rumdl==1.0"]], ids=["installed", "through uvx"])
def test_a_rumdl_step_is_named_the_same_however_it_is_launched(md):
    assert check_paper_pr.step_name([*md, "fmt", "--check"], md) == "rumdl fmt --check"
