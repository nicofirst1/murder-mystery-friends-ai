"""Deterministic logic check for a murder-mystery-at-home game (stdlib only).

Usage: python3 check_game.py game.json      (exit 1 if problems)

game.json (see ../assets/example_game.json):
  start      clock of minute 0, e.g. "18:00"
  end        last minute of the window; every lane must cover 0..end
  rooms      {room: {"doors": [rooms], "sees": [rooms visible from here]}}; doors are two-way
  victim     lane id of the victim; killer: lane id of the killer
  murder     {"room": ..., "minute": ...}
  window     [from, to] minutes when the poison/blow could have been applied
  hidden     [[from, to], ...] minutes the killer is away from where they claim to be
  witnesses  [[observer, minute], ...] planned sightings of the killer
  timeline   {lane: [[from, to, room, text], ...]}  (from inclusive, to exclusive)

Ideas from mystery-agents (MIT): reachable floor plan, sightings from a presence grid,
unplanned witnesses of the killer flagged because they would solve the case alone.
"""

import json
import sys

WITNESS_SLACK = 1  # minutes a planned sighting may be off


def clock(game: dict, minute: int) -> str:
    h, m = map(int, game.get("start", "00:00").split(":"))
    total = h * 60 + m + minute
    return f"{total // 60 % 24:02d}:{total % 60:02d}"


def links(game: dict) -> set[tuple[str, str]]:
    pairs = {(a, b) for a, room in game["rooms"].items() for b in room.get("doors", [])}
    return pairs | {(b, a) for a, b in pairs}


def room_at(lane: list, minute: int) -> str | None:
    return next((r for a, b, r, *_ in lane if a <= minute < b), None)


def check(game: dict) -> tuple[list[str], list[str]]:
    """Return (problems, notes)."""
    rooms, tl, end = game["rooms"], game["timeline"], game["end"]
    linked = links(game)
    problems, notes = [], []

    # Floor plan: every room reachable from the first one.
    start = next(iter(rooms))
    seen, todo = {start}, [start]
    while todo:
        here = todo.pop()
        for a, b in linked:
            if a == here and b not in seen:
                seen.add(b)
                todo.append(b)
    if missing := [r for r in rooms if r not in seen]:
        problems.append(f"Floor plan: no door leads to {', '.join(missing)}.")

    # Lanes: known rooms, no gaps, moves through doors.
    for who, lane in tl.items():
        prev = 0
        for a, b, r, *_ in lane:
            if r not in rooms:
                problems.append(f"{who}: unknown room '{r}' at {clock(game, a)}.")
            if a != prev:
                problems.append(f"{who}: gap or overlap at {clock(game, a)}.")
            prev = b
        if prev != end:
            problems.append(f"{who}: lane ends at {clock(game, prev)}, not {clock(game, end)}.")
        for (_, _, r1, *_), (a2, _, r2, *_) in zip(lane, lane[1:]):
            if r1 != r2 and (r1, r2) not in linked:
                problems.append(f"{who}: walks {r1} -> {r2} at {clock(game, a2)} with no door between.")

    killer, victim, murder = game["killer"], game["victim"], game["murder"]
    if room_at(tl[killer], murder["minute"]) != murder["room"]:
        problems.append(f"Killer {killer} is not in the {murder['room']} at {clock(game, murder['minute'])}.")

    # Unplanned witnesses: anyone who can see the killer while they are off their claimed spot.
    planned = {(w, m) for w, m in game.get("witnesses", [])}
    for a, b in game.get("hidden", []):
        for m in range(a, b + 1):
            k = room_at(tl[killer], m)
            for who, lane in tl.items():
                if who == killer or (who == victim and m >= murder["minute"]):
                    continue
                r = room_at(lane, m)
                if r is None or not (r == k or k in rooms[r].get("sees", [])):
                    continue
                if who == victim or any((who, m + d) in planned for d in range(-WITNESS_SLACK, WITNESS_SLACK + 1)):
                    continue
                problems.append(f"{clock(game, m)}: {who} in the {r} can see the killer in the {k} (unplanned witness).")

    # Opportunity in the window: innocents in the murder room are a hole; next door is a note.
    if window := game.get("window"):
        a, b = window
        scene = murder["room"]
        for who, lane in tl.items():
            if who in (killer, victim):
                continue
            inside = [m for m in range(a, b + 1) if room_at(lane, m) == scene]
            near = [m for m in range(a, b + 1) if (room_at(lane, m), scene) in linked]
            if inside:
                problems.append(f"{who} is in the {scene} during the window ({clock(game, inside[0])}): they had the chance.")
            elif near:
                notes.append(f"{who} is one door from the {scene} at {clock(game, near[0])}: make sure evidence clears them.")
    return problems, notes


def main(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        game = json.load(f)
    problems, notes = check(game)
    for n in notes:
        print("note:", n)
    for p in problems:
        print("PROBLEM:", p)
    print(f"{len(problems)} problem(s), {len(notes)} note(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
