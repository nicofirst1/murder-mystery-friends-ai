# Quality: the check layers

Two co-writers can't judge their own mystery. Run the layers in order; each catches what the one before can't. Rerun the two code checks after every story change.

## 1. Physical timeline: `scripts/check_game.py`

Write the timeline and floor plan as `game.json` (see `assets/example_game.json`) and run `python3 scripts/check_game.py game.json`. It checks:

- every room is reachable; every lane covers the whole window without gaps;
- every move goes through a door;
- the killer is in the murder room at the murder minute;
- who could see the killer while the killer is off their claimed spot (unplanned witnesses solve the case alone);
- who was in or next to the murder room during the poisoning/death window.

Exit code 1 means problems. Fix them by redesigning the story, not by adding patches.

## 2. Deduction per round: `scripts/logic.pl`

`swipl scripts/logic.pl game.json` (SWI-Prolog). It reads the same file plus an `evidence` block copied from the clue table: each clue's round, who brings it, hard or word, forced or not, its path, and what it does (narrows the window, places someone somewhere at a time, clears someone). Usage and fields are at the top of the script.

- **Layer 1** repeats the physical checks in Prolog: lanes, doors, the killer at the scene, sightings, who could reach the scene.
- **Layer 2** uses only the evidence out so far:
  - the **window** the table can deduce, round by round;
  - the **funnel**: who is still standing after each round, and what took each person out. Target: wide, then 2-3 with the killer, then the killer alone;
  - **each path alone** names the killer; **remove one path** and it's still solved; **no single round-3 clue** solves it on top of rounds 1-2;
  - **remove one item**: the clues the solution leans on must be public or forced;
  - each innocent **cleared by hard evidence, or only by word** (and whose word: a partner's is flagged);
  - **dead clues**: removing them changes nothing; cut them or give them a job;
  - the **envelope load** (more than 3 clues per player per round is flagged) and the **evidence count per round** for the host card;
  - the evidence agrees with the true timeline.

To move a clue, change its round in the clue table and in `game.json`, then rerun. It's cheap: try several placements and compare the funnels.

## 3. Review rounds (sub-agents)

After each big story change, start fresh agents that have not seen your reasoning, in parallel:

- **Audit:** logic, realism and complexity. Brief:

  > You are an independent reviewer for a home murder-mystery dinner. Be adversarial: find holes a sharp table of players would exploit, places where the intended solution fails, innocents who can't be cleared, and detail players won't hold. Check at least: when and where the weapon/poison could have been applied; what pins the time of death; whether each innocent is cleared by hard evidence or only by word; sight lines in the real home (could anyone have seen the killer who shouldn't?); whether the paths are independent and none names the killer alone; how many items each player holds per round; anything a player would have to say as a clock time. Output a numbered list, most severe first: the problem, the exploit ("a player says..."), and one fix that deletes or moves detail rather than adding an event. Then a one-line verdict.

- **Research:** how published games and host guides handle the open questions (detail level, clocks, clearing innocents, how rounds are run). Primary sources, short notes.

Merge their reports into one `OVERVIEW.md` per review: findings, then a "decide here" checklist for the host. The host decides; log the outcome in `decisions.md`.

## 4. Blind solvers

Fresh agents get only what the players get, one envelope round at a time, and must name the killer with reasons after each round. Run several. Targets: after round 1 suspicion spread over several people; after round 2 two or three suspects including the killer; after round 3 solvable with a clear argument. Solved after round 1 means too easy; unsolved after round 3 means unfair. Compare with the `logic.pl` funnel: where they disagree, the story says something the evidence block doesn't (or the other way round).

## 5. Simulated table, then a human

- **Simulated table:** one agent per player, each holding only their own envelopes, plays the rounds in conversation. Check that everyone has something to do every round, every secret surfaces, and clues actually get said aloud.
- **Human blind reader:** one trusted person who isn't playing reads the envelopes a few days before and tries to solve it. Agents test logic; a human tells you whether it is fun and clear.

## Checklist

- [ ] Three independent paths to the killer; no single clue solves it.
- [ ] Every innocent cleared by hard evidence, or knowingly accepted as a witness.
- [ ] Every player gets a moment where their secret comes out.
- [ ] Nothing in any character is outside that friend's interview; every friend has seen their public card.
- [ ] No envelope instruction says "if pushed"; nobody says a clock time.
- [ ] At most ~3 clues per player per round; the host card has the evidence count.
