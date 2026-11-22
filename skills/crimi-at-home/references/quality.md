# Quality: four layers

Two co-writers can't judge their own mystery. Run the layers in order; each catches what the one before can't.

## 1. Code: `scripts/check_game.py`

Write the timeline and floor plan as `game.json` (see `assets/example_game.json`) and run `python3 scripts/check_game.py game.json`. It checks:

- every room is reachable; every lane covers the whole window without gaps;
- every move goes through a door;
- the killer is in the murder room at the murder minute;
- who could see the killer while the killer is off their claimed spot (unplanned witnesses solve the case alone);
- who was in or next to the murder room during the poisoning/death window. Exit code 1 means problems. Fix them by redesigning the story, not by adding patches.

## 2. Independent logic reviewer

A fresh agent that has not seen your reasoning. Give it the story file, the timeline and the decisions, and this brief:

> You are an independent logic reviewer for a home murder-mystery dinner. Be adversarial: find holes a sharp table of players would exploit, places where the intended solution fails, and innocents who can't be cleared. Check at least: when and where the weapon/poison could have been applied; what pins the time of death; whether each innocent is cleared by hard evidence or only by a partner's word; sight lines (could anyone have seen the killer who shouldn't?); whether the three killer paths are independent and none names the killer alone; contradictions between story, timeline and rounds. Output a numbered list, most severe first: the problem, the exploit ("a player says…"), one minimal fix. Then a one-line verdict.

## 3. Blind solvers

Fresh agents get only what the players get, one envelope round at a time, and must name the killer with reasons after each round. Run several. Targets: after round 1 suspicion spread over several people; after round 2 two or three suspects including the killer; after round 3 solvable with a clear argument. Solved after round 1 means too easy; unsolved after round 3 means unfair.

## 4. Simulated table, then a human

- **Simulated table:** one agent per player, each holding only their own envelopes, plays the rounds in conversation. Check that everyone has something to do every round, every secret surfaces, and clues actually get said aloud.
- **Human blind reader:** one trusted person who isn't playing reads the envelopes a few days before and tries to solve it. Agents test logic; a human tells you whether it is fun and clear.

## Checklist

- [ ] Three independent paths to the killer; no single clue solves it.
- [ ] Every innocent cleared by hard evidence.
- [ ] Every player gets a moment where their secret comes out.
- [ ] Nothing in any character is outside that friend's interview.
- [ ] No envelope instruction says "if pushed".
