"""Replay the saved dogs-in-a-mafia game through the CLI.

Feeds the stored answers to `ingest` in order and checks that the deterministic checks stay
quiet and the routing reaches the expected next step. No model is involved.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "murder-mystery-dinner" / "scripts"
EXAMPLE = ROOT / "examples" / "dogs_mafia"
STEPS = [  # (stage, answer file, expected NEXT prefix)
    ("world", "world.json", "brief world_review"),
    ("world_review", "world_review.json", "brief characters"),
    ("characters", "characters.json", "brief relationships"),
    ("relationships", "relationships.json", "brief crime"),
    ("crime", "crime.json", "brief timeline"),
    ("timeline", "timeline.json", "brief killer"),
    ("killer", "killer.json", "brief presence"),
    ("presence", "presence.json", "brief sheets"),
    ("sheets", "sheets_c2-c1-c3.json", "brief sheets"),
    ("sheets", "sheets_c4-c5-c6.json", "brief logic_review"),
]


def mmd(*args):
    return subprocess.run(
        [sys.executable, "-m", "mmd", *map(str, args)], cwd=SCRIPTS, capture_output=True, text=True
    )


@pytest.fixture(scope="module")
def game(tmp_path_factory):
    g = tmp_path_factory.mktemp("g") / "game"
    r = mmd("init", ROOT / "examples" / "dogs_mafia.yml", g)
    assert r.returncode == 0, r.stderr
    return g


@pytest.mark.skipif(not EXAMPLE.exists(), reason="example answers not present")
def test_replay_reaches_logic_review(game):
    for stage, name, expected in STEPS:
        r = mmd("ingest", game, stage, EXAMPLE / "answers" / name)
        assert r.returncode == 0, f"{stage}: {r.stderr}"
        assert "PROBLEMS FOUND" not in r.stdout, f"{stage}: {r.stdout}"
        assert f"NEXT: {expected}" in r.stdout, f"{stage}: {r.stdout}"


def test_bad_answer_is_rejected(game, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"characters": []}))
    r = mmd("ingest", game, "world", bad)
    assert r.returncode != 0 and "does not match the schema" in r.stderr


def test_gate_blocks_incomplete_game(game):
    r = mmd("gate", game)
    assert r.returncode == 1 and "GATE FAILED" in r.stdout


def test_init_rejects_missing_fields(tmp_path):
    cfg = tmp_path / "c.yml"
    cfg.write_text("language: en\n")
    r = mmd("init", cfg, tmp_path / "g")
    assert r.returncode == 2 and "missing required fields" in r.stderr
