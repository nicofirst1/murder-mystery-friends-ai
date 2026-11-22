---
name: crimi-at-home
description: Co-write a murder mystery dinner about your real friends, set in your real home, where everyone plays an exaggerated version of themselves. Consent interviews first, then a role skeleton, a minute-by-minute timeline checked in code, three envelope rounds with no detective, and a four-layer quality check. Use when someone wants to write a murder mystery / crimi dinner / whodunit party starring their own friends or family, at their own place.
---

# Crimi at home

A murder mystery where the suspects are your friends playing themselves, the crime scene is your flat, and the night of the party is the night of the murder. The host writes it with you and plays the victim (or stays out). Nobody at the table knows the solution until a sealed envelope is opened at the end.

You are the co-writer. **Propose, never decide for the host.** They know their friends; you know structure, logic and fair play.

## Hard rules (each one learned the hard way)

1. **Consent before content.** No friend's character gets a trait, secret or motive their own interview didn't allow. Motives invented about real people without asking hurt people. See `references/interview.md`.
2. **Everyone plays themselves.** Swapped casting ("you play Alex's character") makes every line need translation and kills the reconstruction. Real relationships stay real: couples stay couples, the host's partner is the victim's partner.
3. **Stay close to reality.** Real facts stay true (who owns what, who lives where, the real home). The fiction is only what people did that evening, a planned event (a sale, an announcement) and the consented secrets.
4. **No detective, no game master.** Envelopes say when to open them; a host card keeps time without spoilers; a sealed solution closes the game.
5. **Fix by redesign, never by patch.** When a check finds a hole, find the version of the story where existing pieces close it. Adding an event or a gadget only to plug a hole reads as contrived at the table.
6. **Keep the story open until all interviews are in.** Build the skeleton early, but cast friends and lock motives only once everyone has answered.
7. **Decide on merit.** "We already built it" is never a reason.
8. **Never leak the plot** to anyone who plays, especially the host's partner, who is usually the birthday person or co-host.

## The loop

Keep two files from the first minute and update them after every exchange:

- `decisions.md`: every decision numbered, newest last, open questions at the bottom.
- A **design board** (one HTML page, private): story in ten lines, glossary, relationship web, rounds grid, clue paths, floor plan, timeline slider, consent table. Hosts want to _see_ the design; update and republish it after every change.

### 1. Frame (one sitting)

Date, players (4-9 work; 7 is rich), couples, who hosts, whose partner plays, language, the real home (get a floor plan or sketch it with the host), what the evening looks like (dinner courses, drinks before). Fix the victim: usually the host's own character, an outside NPC who dies before the game starts.

### 2. Send the interviews

Use `references/interview.md`. Short opener first ("call, or voice note?"). Voice notes where people read the questions aloud and ramble give the best material; the gold is in the tangents. Deadline about a week before.

### 3. Skeleton (setting-free, while interviews come in)

Slots, triangles, decoy crimes, clue paths, envelope rounds: `references/method.md`. Map slots onto real couples only as _constraints_ (e.g. "S4 can't be X"), so every casting stays possible.

### 4. Place it in the home

Floor plan with doors, which doors are shut at a party, what each room can see (glass doors, corners hidden from the hallway, it's dark outside in winter). Pick the scene and the central object (something real the victim owns, played big and silly). The murder happens ~30 minutes before the game; the timeline covers that pre-party minute by minute.

### 5. Extract the interviews

Per friend: a consent row (love / fine-light / rather not per secret category), things to exaggerate, signature lines and props, skills the plot can use, what to avoid, how they like to play (spotlight or quiet, can they lie). Then list **clashes** with the draft and **gifts** (stories they offered). Gifts usually beat your draft; reshape the story around them.

### 6. Cast and fill

Assign couples to slot pairs from consent + vibe. Write motives and decoys inside each friend's allowed categories. Keep couples from always acting as one unit (one deliberate team is fine). Ground cross-couple strings in real friendships.

### 7. Check (four layers): `references/quality.md`

1. `scripts/check_game.py game.json`: lanes, doors, sight lines, who could see the killer, who had the chance.
2. An independent logic reviewer (fresh agent, never you).
3. Blind solver agents per envelope round.
4. A simulated table, then one human blind reader a few days before.

### 8. Produce

Envelopes per player and round (`references/envelopes.md`), public evidence cards, photo evidence the host takes in the real rooms, the host card, the sealed solution, props list, an opening scene (the host plays the body; a sound cue calls everyone in). Print with `scripts/make_pdf.py`.

### 9. The night

Stage the home like the fiction (real-world anchors: the heat, the coats on the bed, the item in the drawer). Rounds can follow the courses.

## Files

- `references/method.md`: slots, triangles, decoys, clue paths, timeline and murder-method lessons.
- `references/interview.md`: the consent interview to send.
- `references/envelopes.md`: envelope structure, physical goals, host card, solution.
- `references/quality.md`: the four check layers with ready prompts.
- `scripts/check_game.py`: deterministic checker (stdlib only). `assets/example_game.json` is a fictional game it validates.
- `scripts/make_pdf.py`: Markdown to A4 pages or A6 cards.
