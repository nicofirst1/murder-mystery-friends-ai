"""Self-check for check_game.py: the example passes, and broken copies are caught.

Run: python3 tests/test_check_game.py   (or pytest)
"""

import copy
import json
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "murder-mystery-at-home"
sys.path.insert(0, str(SKILL / "scripts"))
from check_game import check  # noqa: E402

GAME = json.loads((SKILL / "assets" / "example_game.json").read_text())


def broken(edit) -> list[str]:
    game = copy.deepcopy(GAME)
    edit(game)
    return check(game)[0]


def test_example_is_clean():
    assert check(GAME)[0] == []


def test_unplanned_witness_is_caught():
    # S3 steps into the bedroom while S6 is on the terrace.
    def edit(g):
        g["timeline"]["S3"] = [[0, 8, "lounge", ""], [8, 9, "hall", ""], [9, 10, "bedroom", ""], [10, 11, "hall", ""], [11, 20, "lounge", ""]]
    assert any("S3" in p and "unplanned" in p for p in broken(edit))


def test_walking_through_walls_is_caught():
    def edit(g):
        g["timeline"]["S4"] = [[0, 10, "lounge", ""], [10, 20, "kitchen", ""]]
    assert any("no door between" in p for p in broken(edit))


def test_innocent_in_the_scene_is_caught():
    def edit(g):
        g["timeline"]["S5"] = [[0, 8, "lounge", ""], [8, 9, "hall", ""], [9, 10, "study", ""], [10, 11, "hall", ""], [11, 20, "lounge", ""]]
    assert any("had the chance" in p for p in broken(edit))


def test_killer_must_be_at_the_scene():
    def edit(g):
        g["murder"]["minute"] = 3
    assert any("not in the study" in p for p in broken(edit))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
