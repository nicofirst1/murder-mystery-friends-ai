---
name: murder-mystery-at-home
description: Co-write a murder mystery dinner about your real friends, set in your real home, where each friend plays a fictional version of themselves or of another friend. Consent interviews first, then archetypes, story and casting, a minute timeline checked in code, a clue table that decides the three envelope rounds, a Prolog deduction check per round, and blind solvers. Use when someone wants to write a murder mystery / crimi dinner / whodunit party starring their own friends or family, at their own place.
---

# Murder mystery at home

A murder mystery where the suspects are fictional versions of your friends, the crime scene is your home, and the night of the party is the night of the murder. The host writes it with you and plays the victim (or stays out). Nobody at the table knows the solution until a sealed envelope is opened at the end.

You are the co-writer. **Propose, never decide for the host.** They know their friends; you know structure, logic and fair play.

## Hard rules (each one learned the hard way)

1. **Consent before content.** No character gets a trait, secret or motive its friend's interview didn't allow. Motives invented about real people without asking hurt people. See `references/interview.md`.
2. **Pick the casting format with the host, on purpose.** Both work; see "Casting" below. Either way real relationships stay real: couples stay couples, the host's partner is the victim's partner.
3. **Stay close to reality.** Real facts stay true (who owns what, who lives where, the real home). The fiction is only what people did that evening, a planned event (a sale, an announcement) and the consented secrets.
4. **No detective, no game master.** Envelopes say when to open them; a host card keeps time without spoilers; a sealed solution closes the game.
5. **No patches.** When a check finds a hole, find the version of the story where existing pieces close it. An event or gadget added only to plug a hole reads as contrived at the table. Fewer, stronger clues.
6. **Keep the story open until all interviews are in.** Build the skeleton early; cast and lock motives only once everyone has answered. Don't read interviews one by one into the plot.
7. **Decide on merit.** "We already built it" is never a reason.
8. **Never leak the plot** to anyone who plays, especially the host's partner, who is usually the guest of honour.

## Casting

- **Self-play:** everyone plays a fictional version of themselves. No translation step ("you play Alex, so when someone asks Alex..."), and a reconstruction game reads naturally. The risk, secrets on your own face, is handled by the consent interview.
- **Swap:** friends play each other. Nobody plays their own character or their partner's (in-jokes between partners turn into jabs). Impressions are the fun. Two layers: the **character** (based on a friend; their consent and traits decide the slot) and the **actor** (who plays it; their "how I like to play" answers decide: can they lie, spotlight or quiet). Each friend learns only their own role, privately. Mind the actor who plays a long liar but says they can't lie. A killer in swap casting has two jobs (impersonate and deflect), so give that actor the simplest character.

Ask the host, the guest of honour and, if you have one, the blind reader for a gut pick. The choice can stay open until casting, because the skeleton works for both.

## The loop

Keep these from the first minute and update them after every exchange:

- `decisions.md`: every decision numbered, newest last, open questions at the bottom. Newer decisions override older ones; say which one they replace.
- **The design board:** copy `assets/board_template.html` (one self-contained HTML page, private). Story in ten lines, consent table, slot web with strings and triangles, rounds grid, path and clearing cards, floor plan with a time slider over the timeline lanes, locked/open lists. Hosts want to _see_ the design; update it after every change.
- **The clue table:** copy `assets/clue_table_template.md`. The one place where rounds get decided.
- `HANDOFF.md` at the end of each session: status, the story in short, rules settled, next steps in order, what you're waiting on, where files are, how the host likes to work.

### 1. Frame (one sitting)

Date, players (4-9 work; 7 is rich), couples, who hosts, language, the real home (get a floor plan or sketch it with the host), what the evening looks like (courses, drinks before), the printing deadline. Fix the victim: usually the host's own character, an outside NPC who dies before the game starts.

### 2. Send the interviews

Use `references/interview.md`. Short opener first ("call, or voice note?"). Voice notes where people read the questions aloud and ramble give the best material. Deadline about a week before.

### 3. Skeleton (setting-free, while interviews come in)

Slots, strings, triangles, decoy crimes, clue paths, rounds: `references/method.md`. Map slots onto real couples only as _constraints_ ("S4 can't be X"), so every casting stays possible.

### 4. Place it in the home

Floor plan with doors, which doors are shut at a party, what each room can see. Pick the scene and the central object (something real the victim owns, played big and silly). The murder happens before the game starts (about 30 minutes before the guests arrive worked well); the timeline covers that stretch minute by minute. Put it in `game.json` (see `assets/example_game.json`).

### 5. Interviews, then archetypes, then story, then casting

1. **Extract** each interview: a consent row (love / fine-light / rather not per category), traits to exaggerate, props, skills, what to avoid, how they like to play. List **clashes** with the draft and **gifts** (stories they offered). Gifts usually beat your draft.
2. **Archetype fit:** which slots each friend's character could fill, from consent and vibe.
3. **Story:** motives and decoys inside each friend's allowed categories; cross-couple strings grounded in real friendships. Couples should not always act as one unit (one deliberate team is fine).
4. **Casting** last: who fills which slot (and, for swap, who plays whom).

### 6. Decide the rounds in the clue table

Give every player a secret second objective, and make some of them silly: they were the favourite part. Keep character texts short. Every piece of evidence gets a row: what it shows, who brings it, forced or optional, the round, the path, what it does. Copy the rows into the `evidence` block of `game.json`. Envelope rules: `references/envelopes.md`.

### 7. Check: `references/quality.md`

1. `scripts/check_game.py game.json`: doors, sight lines, who could see the killer, who had the chance.
2. `swipl scripts/logic.pl game.json`: deduction per round: the funnel, paths, remove-one tests, hard evidence vs word, dead clues.
3. Review rounds by fresh sub-agents: an audit (logic, realism, complexity) and research (how published games handle it), merged into one overview with numbered decisions for the host.
4. Blind solver agents, one envelope round at a time.
5. A simulated table, then one human blind reader a few days before.

### 8. Produce

- **Public character cards** to each friend for veto, well before the party: `scripts/make_public_cards.py`.
- Envelopes per player and round (`references/envelopes.md`), public evidence cards, photo evidence taken in the real rooms, the host card, the sealed solution, props list, an opening scene (the host plays the body; a sound cue calls everyone in).
- Print with `scripts/make_pdf.py`.

#### Production folder

Keep inputs, code and output in separate trees, so the next game starts tidy and the output can be thrown away. Start `build.sh` from `assets/build_template.sh` and set the title and the skill path at its top.

```
production/
  text/          the game Markdown; the build expects these file names
    public_descriptions.md  party_rules.md  character_profiles.md
    envelopes.md  host_card.md  sealed_solution.md
  assets/        inputs only, never generated
    photos/      friend photos, one per character
    header.jpg
    evidence/    finished pictures (copied to print as they are)
      parts/     pictures used only inside another item
    audio/       the chosen voice line
  src/           code that builds things
    evidence/    NN_slug.html, or make_NN_slug.py that writes it
    audio/       the voice line script
  out/           everything generated; delete and rebuild any time
    print/       everything that goes on paper: envelopes/ evidence/ cards, tags, rules, host card, solution
    share/       everything sent digitally: veto/ profiles/ cards_group.pdf rules.pdf audio/
    .build/      intermediate files (generated HTML, voice takes)
  build.sh, props.md, messages.md
```

- Inputs live in `assets/`, code in `src/`, and everything a script writes goes to `out/`. `build.sh` rebuilds all of `out/`; if something in `out/` cannot be rebuilt, it belongs in `assets/`.
- The host only opens `out/print/` (the print run) and `out/share/` (what to send). `props.md` keeps the printing list and the evidence checklist.
- Name evidence by its number. `NN_slug` is the finished item, a letter marks a sub-item (`05a`, `05b`), and its generator is `make_NN_slug.py`. The same `NN` runs through `assets/`, `src/`, `out/` and `props.md`, so one search finds every piece.
- Build anything with exact times or text in code (HTML or a generator, then PDF and PNG). Image models garble numbers. Use a generated photo only as an input picture inside that page.
- Make the voice line locally and free, in two steps. Kokoro-82M (`hexgrad/Kokoro-82M`, Apache 2.0; `uv run --python 3.12 --with kokoro --with soundfile`) picks the voice; `af_bella` works as a smart-home voice. It has little control over emphasis, so use a clean Kokoro sample as the reference voice for Chatterbox (`ResembleAI/chatterbox`, MIT; `uv run --python 3.11 --with chatterbox-tts --with "setuptools<81"`), which copies it and has an `exaggeration` knob (0.8 with `cfg_weight` 0.4 for the alarm line, 0.4 for the calm one). Speed it up with ffmpeg `atempo` (about 1.2), add a robotic tint with `aecho`, `flanger` and `highpass`, and change the seed for new takes of the same text. Punctuation steers the delivery more than anything else: a contraction moves the stress ("There's been" instead of "There has been", which stresses "has"), a comma adds a beat before the key word, and a full stop reads calmer than "!". Keep the pause between sentences under a second. Put the chosen take in `assets/audio/`.
- Envelopes print as one double-sided sheet each. The text is the front, the outside face (title, envelope number, character name, "open only when the host says so") is the back, drawn on both halves so it lands upright whichever edge the printer flips on. Fold the sheet in half across, text inwards.
- The host card's `- [ ]` items print as empty boxes (`make_pdf.py --checkboxes`).
- Back up the production folder (a dated zip) before printing; it is usually kept out of git because it holds the plot.

### 9. The night

Stage the home like the fiction (the heat, the coats on the bed, the item in the drawer). Rounds can follow the courses. The host runs it with the spoiler-free host card and the evidence count per round.

- **Open with introductions, before round 1.** The host sets the scene (why everyone is together, the announcement) and each player says who they are playing. Without it the table starts lost.
- **Say the truth rule out loud.** Only the evidence is hard truth. A character sheet and envelopes are what happened to you: you cannot contradict them, but you may lie about them. Questions about your character go to the host privately, never in front of the group.
- **Plan a break after round 2.** Without one nobody leaves the room, so location evidence goes unused.
- **Expect a double bluff.** A killer who looks too obvious gets dismissed by the table. Add misleading traces and alibis that break for reasons unrelated to the murder.

## Files

- `references/method.md`: slots, strings, triangles, decoys, clue paths, timeline, murder method, rules learned.
- `references/interview.md`: the consent interview to send.
- `references/envelopes.md`: envelope structure, landmarks, forced vs optional, physical goals, host card, solution.
- `references/quality.md`: the check layers with ready prompts.
- `assets/example_game.json`: a fictional game; both checkers pass on it.
- `assets/board_template.html`: the design board, filled with the fictional example.
- `assets/clue_table_template.md`: the clue table, filled with the fictional example.
- `assets/build_template.sh`: the production `build.sh`; set the title and the skill path.
- `scripts/check_game.py`: the physical timeline checker (Python, stdlib only).
- `scripts/logic.pl`: the two-layer logic check (SWI-Prolog).
- `scripts/make_public_cards.py`: one veto PDF per friend from a Markdown file.
- `scripts/make_pdf.py`: Markdown to A4 pages or A6 cards (`--checkboxes` for the host card).
- `scripts/make_documents.py`: the styled print set. `profiles` (one dossier PDF per player), `rules` (one A4 page with a header image) and `cards` (public cards, four A6 per A4 sheet), all with the friends' photos. Conventions are in the script docstring.
