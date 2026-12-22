"""Tests of the OKF 0.3 rules in nco/tools/build_views.py: current verification, trust tier, YAML 1.2.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import datetime
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

GEN = {"by": "claude-code/claude-opus-5-5", "at": "2026-11-20T10:00:00+00:00"}


@pytest.mark.parametrize(
    "verified, tier, current",
    [
        (None, "unverified", False),
        ([{"by": "opencode/x#scientific-validator", "at": "2026-11-19T10:00:00+00:00"}], "unverified", False),
        ([{"by": "opencode/x#scientific-validator", "at": "2026-11-20T10:00:00+00:00"}], "machine-confirmed", True),
        ([{"by": "human:example", "at": "2026-11-21T08:00:00+02:00"}], "human-reviewed", True),
        ({"by": "human:example", "at": "2026-11-21T09:00:00Z"}, "human-reviewed", True),  # a bare mapping is one event
        (
            [{"by": "human:a", "at": "2026-11-01T00:00:00Z"}, {"by": "team:b", "at": "2026-11-22"}],
            "machine-confirmed",
            True,
        ),
        ([{"by": "process:ci"}], "unverified", False),  # an event without `at` is ignored
    ],
)
def test_trust(verified, tier, current):
    fm = {"generated": GEN, **({"verified": verified} if verified is not None else {})}
    t = bv.trust(fm)
    assert t["trust"] == tier and t["verified_current"] is current


def test_date_only_timestamps_are_utc_start_of_day():
    assert bv.to_instant(datetime.date(2026, 11, 20)) == datetime.datetime(2026, 11, 20, tzinfo=datetime.timezone.utc)
    assert bv.to_instant("2026-11-20") < bv.to_instant(GEN["at"])


@pytest.mark.parametrize(
    "line, bad",
    [
        ("flag: on", True),
        ("flag: 'on'", False),
        ("flag: Yes", True),
        ("list: [a, no, c]", True),
        ("- off", True),
        ("summary: 'switch it on: yes'", False),
        ("time: 1:20", True),
        ("time: '1:20'", False),
        ("at: 2026-11-16T10:00:00+00:00", False),
        ("note: one, two", False),
    ],
)
def test_yaml_portability(line, bad):
    assert bool(bv.yaml_portability_errors(line)) is bad


def test_registry_reports_current_trust():
    entries = json.loads((ROOT / "content" / "meta" / "papers.json").read_text(encoding="utf-8"))["papers"]
    processed = [e for e in entries if e["status"] == "processed"]
    assert processed and all({"verified_current", "trust", "verified_events"} <= set(e) for e in processed)
    assert all(e["trust"] in ("human-reviewed", "machine-confirmed", "unverified") for e in processed)


def test_every_wiki_page_has_portable_yaml():
    bad = []
    for path in sorted((ROOT / "content" / "wiki").rglob("*.md")):
        fm_text, _ = bv.split_frontmatter(path.read_text(encoding="utf-8"))
        bad += [f"{path.relative_to(ROOT)}: {e}" for e in bv.yaml_portability_errors(fm_text)]
    assert not bad, "\n".join(bad)


def test_root_index_declares_okf_03():
    fm_text, _ = bv.split_frontmatter((ROOT / "content" / "wiki" / "index.md").read_text(encoding="utf-8"))
    assert 'okf_version: "0.3"' in fm_text.split("\n")
