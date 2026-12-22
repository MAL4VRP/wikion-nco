"""Tests of nco/tools/model_entry.py helpers.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("model_entry", ROOT / "nco" / "tools" / "model_entry.py")
me = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(me)


def test_code_hash_ignores_line_endings(tmp_path: Path) -> None:
    """A Windows checkout (CRLF) and the CI checkout (LF) give the same code_sha256, so content/meta/models/<key>.json
    regenerated on either machine is not stale on the other."""
    lf, crlf = tmp_path / "lf", tmp_path / "crlf"
    lf.mkdir()
    crlf.mkdir()
    text = "import torch\n\n\ndef f():\n    return 1\n"
    (lf / "model.py").write_bytes(text.encode())
    (crlf / "model.py").write_bytes(text.replace("\n", "\r\n").encode())
    assert me.code_hash(lf) == me.code_hash(crlf)


def test_code_hash_sees_content_changes(tmp_path: Path) -> None:
    (tmp_path / "model.py").write_text("x = 1\n", encoding="utf-8")
    before = me.code_hash(tmp_path)
    (tmp_path / "model.py").write_text("x = 2\n", encoding="utf-8")
    assert me.code_hash(tmp_path) != before
