"""The generator reads the wiki's check results from the printed output of tests/check_docs.sh: a format it no longer understands
must stop the generation, not show "0 of 0 checks" on the site."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from check_output import parse_checks  # noqa: E402


def test_groups_and_states_are_read():
    out = "Paper registry\n  ok    no duplicate keys\n  FAIL  broken\n\nTrust (OKF 0.3)\n  warn  stale\nAll checks passed.\n"
    assert parse_checks(out) == [
        {"name": "Paper registry", "items": [{"state": "ok", "text": "no duplicate keys"}, {"state": "FAIL", "text": "broken"}]},
        {"name": "Trust (OKF 0.3)", "items": [{"state": "warn", "text": "stale"}]},
    ]


@pytest.mark.parametrize("out", ["", "All checks passed.\n", "[ok] no duplicate keys\n[ok] another\n", "Group\n    ok indented otherwise\n"])
def test_output_without_a_single_readable_result_stops_the_generation(out):
    with pytest.raises(SystemExit, match="no check results"):
        parse_checks(out)
