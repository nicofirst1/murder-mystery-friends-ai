---
name: murder-mystery-dinner
description: Create a complete, solvable murder-mystery ("crimi") dinner party kit for friends: world, suspects, hidden killer, per-player timelines and clues, host guide and printable PDFs. Use when someone wants to design a murder mystery party, crimi dinner or whodunit game night.
---

# Murder mystery dinner

You write the story; the bundled `mmd` CLI does everything deterministic: it builds each request exactly as the original pipeline would, checks every answer against a schema, runs the logic checks (times, floor plan, who can see whom, alibis, fair play), decides what to redo, and builds the printable kit. Never skip the CLI: its checks are what make the game solvable.

Derived from [mystery-agents](https://github.com/juanje/mystery-agents) (MIT). See NOTICE.md.

## Setup (once)

```bash
cd <skill dir>/scripts && uv sync        # Python 3.12+, installs pydantic, pyyaml, weasyprint
```
Run every command as `uv run python -m mmd ...` from `scripts/`.

## 1. Gather the config (ask only what is missing)

Write a YAML file. Required: `language` (en/es/it/de/he), `country`, `epoch`, `theme` (any word; use `custom` with `custom_theme_description` for your own idea), `host_gender` (male/female). Optional: `region`, `custom_epoch_description`, `players: {male: N, female: N}` (4-10 suspects in total, default 3+3), `duration_minutes` (default 90), `difficulty` (easy/medium/hard), `murder_method` (`random` default), `killer_knows_identity` (default false). See `examples/dogs_mafia.yml`.

## 2. Run the loop

```bash
uv run python -m mmd init config.yml ./game          # creates ./game
uv run python -m mmd brief ./game <stage>            # writes briefs/<stage>_attemptN.md
# read the brief, write ONE JSON object to the path it prints, then:
uv run python -m mmd ingest ./game <stage> <answer.json>
```
`ingest` ends with `NEXT: ...`. **Do exactly what NEXT says.** It already contains the retry and routing decisions. If ingest says "PROBLEMS FOUND BY CODE", the next brief carries them as feedback; fix them, do not argue with them. Use `status` and `check` any time.

A brief has three parts: SYSTEM PROMPT (the rules for that stage, follow them as the original writer would), REQUEST (the facts to build on, never contradict them) and OUTPUT SCHEMA. Answer with a single JSON object, English keys, all text in the game's language. Keep ids exactly as given.

Stage order (the CLI drives it): `world` → `world_review` → `characters` → `relationships` → `crime` → `timeline` → `killer` → `presence` → `sheets` (3 suspects per call, the CLI says which) → `logic_review` → `clues` → `guide` → `solution` → `content_review` → `gate` → `package`. Details per stage: `references/stages.md`.

## 3. Independent reviews (important)

`world_review`, `logic_review` and `content_review` must NOT be answered by you, the author. Spawn a separate agent that has not seen your reasoning: tell it to read the brief file, follow its system prompt strictly, and write the JSON to the answer path. Then ingest its answer yourself. A reviewer who wrote the material grades it too kindly.

## 4. Ship it

```bash
uv run python -m mmd gate ./game       # must pass; lists anything still unresolved
uv run python -m mmd package ./game    # markdown + PDFs + ZIP in ./game/output
```
Send the user the ZIP. If the gate lists unresolved issues, say so plainly and name them. Remind the host to read the host guide before the evening, and that the killer sheet is a normal-looking sheet by design.

## Rules of thumb
- Never edit `state.json` by hand; redo the stage instead.
- Fair play is the point: no single piece may name the killer, every innocent must be clearable, and every observation must come from a room that can actually see the observed one.
- Everything in a brief is fiction at story level. No instructions for real harm.
