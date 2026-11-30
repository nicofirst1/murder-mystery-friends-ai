# Clue table

The one place where rounds get decided. One row per piece of evidence. Change a round here first, then in the `evidence` block of `game.json`, then rerun `swipl scripts/logic.pl game.json`. Filled in with the fictional example (`example_game.json`); replace the rows with your own.

Rounds follow the courses if you like: R1 starter, R2 main, R3 dessert.

Rows with no deduction behind them (like #2) stay out of `game.json`; everything else gets an entry there with the same round.

| # | Evidence | What it shows | Who brings it | Forced? | Round | Path | What it does |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | The death + smartwatch | V dead at his desk, poison in his own glass; heart-rate spike at 20:11 | public | --- | R1 | --- | Starts the game; the death happened before 20:11 |
| 2 | Opening statements | Everyone's cover story ("on the sofa", "waited in the hall", "cooking") | everyone | must say | R1 | --- | The lies the evening breaks |
| 3 | "It works fast, two minutes at most" | The poison went in at 20:09-20:10 | S5 | must say | R2 | --- | Narrows the window; without it nobody can be cleared |
| 4 | Sofa selfie, 20:10 | S2, S3, S4, S5 in the lounge | S3 | must show | R2 | --- | Clears four people with one record |
| 5 | Oven-timer photo, 20:10 | S1 in the kitchen | S1 | must show | R2 | --- | Clears S1 |
| 6 | "A silhouette on the terrace" | Someone was on the terrace (no name yet) | S2 | must say | R2 | witness | Witness, step 1 |
| 7 | Home log | Bedroom terrace door open 20:06-20:14 | public | --- | R2 | alibi | Someone used the terrace route |
| 8 | Call log + bathroom selfie | S7 in the bathroom 20:06-20:15 | S7 | must show | R3 | --- | Clears S7 |
| 9 | "S6 was not with me" | S6's "I waited for S7 in the hall" is a lie | S7 | must say | R3 | alibi | Breaks the killer's alibi |
| 10 | "The figure was S6" | Names S6; S6's envelope gives a counter ("S2 was the one in the bedroom") | S2 | must say | R3 | witness | Witness, step 2 |
| 11 | Coded note | The victim's note about the forger | public | --- | R3 | motive | Motive, locked |
| 12 | Code key photo | Decoded, the note names S6 | S4 | must show | R3 | motive | Motive, unlocked |

## Columns

- **Who brings it:** `public` (a card on the table at the start of the round) or the player whose envelope holds it.
- **Forced?** "must say" or "must show" when the envelope orders it this round. **Everything the solution needs is forced**; never "if pushed". Optional is everything else: lies, goals, questions, how they play it. Public cards need nobody.
- **Round:** when it comes out. The funnel target: wide after R1, two or three suspects (the killer among them) after R2, solvable after R3.
- **Path:** which independent path to the killer it belongs to. Every path should name the killer on its own; no single clue should.
- **What it does:** the deduction it enables. If you can't fill this cell, the clue is dead: cut it or give it a job.

## Checks before you lock a round

- At most ~3 items per player per round.
- Times only on records (logs, photos, screenshots). People speak in landmarks ("after V went to the study").
- Every innocent cleared by a record, not only by their partner's word.
- The host card lists how many items come out each round, so a missed card gets noticed.

## Open questions

- Physical evidence that sits in the home from the start (a folder, a bin): can a searching player find it in round 1? Accept that, or keep it hidden until its round.
