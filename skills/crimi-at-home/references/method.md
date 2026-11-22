# The method: skeleton, timeline, clues

## Slots (7 suspects)

Slots are story positions. Friends fill them only after the interviews. The pattern comes from boxed party games (an archetype web with a decoy crime per innocent), extended to a seventh slot and adapted to real couples.

| Slot | Role | Public face | Decoy (what they hide) | Function |
| --- | --- | --- | --- | --- |
| S1 | Spouse / heir | Gains most from the death | A secret act at the time (e.g. forging a document) | Primary red herring; cleared by a timestamp late |
| S2 | Witness | Owes the victim / is squeezed by them | A small theft right before the murder | Saw the killer, stays quiet because talking admits the theft |
| S3 | Insider | Trusted by the victim | Secretly helps an outsider | Holds timestamped records that break alibis |
| S4 | Scapegoat | Public fight with the victim | Lies about where they were | Looks most guilty; cleared only by S5's confession |
| S5 | Catalyst | Partner of S4 | Shares S4's secret | Confesses in round 2; holds the fact that links the killer to the motive |
| S6 | Killer | Spotless, helpful | The motive secret | Knows from the start; hides behind S7's honest testimony |
| S7 | Unwitting alibi | Partner of S6 | A private reason to lie about where they were | Their lie protects the killer by accident; breaks in round 3 |

Pairs: S2+S3, S4+S5 and S6+S7 are real couples; S1 is the victim's real partner. Derive casting constraints from the host ("S4 can't be X") and enumerate the couple layouts that survive; keep several alive until the interviews decide.

## Strings and triangles

- A **string** is a secret or tension between two slots (cross-couple where possible).
- Every slot sits in at least **two triangles** of strings, so no subplot stands alone and any confession drags two other people in.
- The killer has **no more strings than anyone else**; the web must not give them away.
- Couples should not always act as one unit. One deliberate team (S4+S5) is enough.

## Decoy crimes

Every innocent hides something non-lethal that makes them lie, act guilty, and later clears them when it comes out. A good decoy:

- is inside the friend's consented categories;
- explains a specific lie on the timeline (where they say they were);
- comes with proof that clears them once confessed (a log, a photo, a witness from _another_ couple).

## Clue paths

- **Three independent paths** to the killer; no single clue names them alone. Typical trio: a witness, an alibi gap from records, the motive decoded.
- **Every innocent cleared by hard evidence**, not by their partner's word.
- Paths should not all depend on one player showing their phone.
- Spread them: after round 1 suspicion is wide, after round 2 it narrows to two or three people (the killer among them), after round 3 it is solvable with a clear argument.

## Rounds

1. **Envelope 1** (start): who you are, your secret, what you did in the pre-party (your own timeline only), your goals. Public: the death, the method, time of death.
2. **Envelope 2** (main course): pressure. Records break the first false alibi; the scapegoat couple confesses; the witness admits seeing "someone".
3. **Envelope 3** (dessert): the alibi gap, the witness names the killer (and the killer gets a counter), the motive surfaces. Then accusations, personal goals, sealed solution.

## Timeline

- Minute-by-minute lanes for every suspect and the victim, ~30 minutes before the body is found. Each lane only describes what happens in that block (no future leaks).
- Every move goes through a real door; check it with `scripts/check_game.py`.
- Know who could see whom: closed doors at parties, glass doors, corners hidden from the hallway, a straight line of open doors that lets one room see far, darkness outside in winter.
- A reconstruction game: nobody acts the movements out; each player reads their part.

## Murder method lessons

- **Poison separates the moment of poisoning from the moment of death.** If the poison is in the victim's own glass, it could have gone in any time and every alibi stops mattering. Design the vehicle's history (e.g. the killer brings the glass) instead of patching it with extra evidence.
- **Pin the time of death with something real** the host owns: a smartwatch heart-rate log, a home-automation log, a phone.
- A blow makes noise; strangling is physical and dark for friends; poison makes the cheapest body scene (a spilled glass).
- If the killer's motive is gain, ask "does the death actually give it to them?" Often the real motive must be "stop him from talking".

## Real-world anchors

Story details that match the real home and night: the heating cranked up because the story says it is broken, coats collected on the bed because a character searches "their coat", a borrowed valuable in the real drawer, photos taken in the real rooms, the host's real gadgets as evidence. They make the fiction feel lived in and cost little.
