# murder-mystery-dinner

A small Claude skill that designs a complete, solvable murder-mystery ("crimi") dinner for your friends: world and floor plan, suspects, relationships, a hidden killer, per-player timelines with what each one saw, clues, a host guide and a printable PDF kit.

It is a fork of [juanje/mystery-agents](https://github.com/juanje/mystery-agents) (MIT). The LangChain/LangGraph model layer is gone: **Claude is the model**, and the original code keeps doing what code does best.

## What stayed deterministic (from the original)
- Pydantic models for every stage, so malformed answers are rejected.
- Floor-plan checks (reachable rooms, two ways between floors).
- Presence grid and timeline checks: movement along connected rooms, shared events, who can see whom, extra witnesses removed, murder sounds placed, killer tells and thin killer sheets flagged.
- Deduction-plan checks (holders, sight lines, red herrings) and content rule checks.
- Retry budgets and routing, a seeded murder method for variety, PDF and ZIP packaging.

## How it works
`mmd brief <stage>` writes the exact system prompt, request and JSON schema the original would have sent to its LLM. Claude answers with JSON, `mmd ingest` validates it, runs the checks, and prints `NEXT:`. Reviews (world, logic, content) are done by a separate agent so the author doesn't grade itself.

```bash
cd skills/murder-mystery-dinner/scripts && uv sync
uv run python -m mmd init ../../../examples/dogs_mafia.yml ./game
uv run python -m mmd brief ./game world
```
See `skills/murder-mystery-dinner/SKILL.md` for the full loop.

## Example
`examples/dogs_mafia/` is a complete game (1926 Sicily, a family of dogs, a psychological thriller) with every stage answer. `tests/test_replay.py` replays it through the CLI without any model.

## Credits and license
MIT. Original work by Juanje Ojeda; see LICENSE and NOTICE.md.
