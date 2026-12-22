"""The site lists what the wiki's checks leave to a person. It reads that list from the checklist under one sentence: a
checklist it no longer understands must stop the generation, not drop the list from the site silently."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from hand_checks import hand_checked  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TEXT = "## Checked by hand\n\nThese items are still checked by hand:\n\n- claim traceability;\n- a long item\n  on two lines;\n- the last one.\n\nNext paragraph.\n"


def test_the_items_are_read_with_their_continued_lines():
    assert hand_checked(TEXT) == ["claim traceability", "a long item on two lines", "the last one"]


@pytest.mark.parametrize(
    "text",
    [
        "",
        "## Checked by hand\n\n- claim traceability;\n- the last one.\n",  # the sentence changed or went
        "These items are checked by hand:\n\n- claim traceability;\n",  # a reworded sentence
        "These items are still checked by hand:\n\nNo list follows.\n",  # the sentence without items
    ],
)
def test_a_checklist_without_a_readable_list_stops_the_generation(text):
    with pytest.raises(SystemExit, match="checked by hand"):
        hand_checked(text)


def test_the_real_checklist_has_its_list():
    items = hand_checked((ROOT / "core/rules/verification-checklist.md").read_text())
    assert items[0] == "claim traceability" and len(items) >= 5
