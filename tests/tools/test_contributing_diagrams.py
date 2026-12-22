"""The diagrams that CONTRIBUTING.md repeats are the ones of the architecture map, character for character."""

import re
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
MERMAID = re.compile(r"```mermaid\n(.*?)```", re.S)


def blocks(path):
    return MERMAID.findall((ROOT / path).read_text(encoding="utf-8"))


def test_each_diagram_of_contributing_is_the_architecture_maps():
    arch, contributing = blocks("docs/ARCHITECTURE.md"), blocks("CONTRIBUTING.md")
    assert len(contributing) == 3, "the paths menu and the two agent diagrams"
    assert len(set(contributing)) == 3, "three different diagrams, not one repeated"
    for block in contributing:
        assert block in arch, (
            "this diagram differs from docs/ARCHITECTURE.md; change it there and copy it here:\n" + block
        )
