# crimi-at-home

A Claude skill for writing a murder mystery dinner about **your real friends, in your real home**, where each friend plays a fictional version of themselves (or of another friend) and the night of the party is the night of the murder.

You and Claude co-write it over a week or so:

1. **Consent interviews.** Every friend says what their character may hide (debt? a secret romance? the killer?) and what is off limits. Nothing goes in a character without it.
2. **A skeleton** of seven role slots (spouse, witness, insider, scapegoat, catalyst, killer, unwitting alibi), triangles of secrets and a small non-murder secret for every innocent.
3. **Your home as the crime scendre.** A floor plan, who can see whom, a minute-by-minute timeline of the half hour before the body is found.
4. **Three envelope rounds**, decided in a clue table. No detective, no game master: a sealed solution at the end. People speak in landmarks, only records carry times. Physical goals in the real flat ("take back your item from the bedroom drawer unseen").
5. **Layered quality checks:** a Python checker for doors, sight lines and opportunity; a Prolog check of what the table can deduce after each round (who is still standing, independent paths, dead clues); review sub-agents; blind solver agents per round; a simulated table, then one human blind reader.
6. **A visual design board** (one offline HTML page) and public character cards each friend can veto.

## Use it

Install as a Claude Code plugin from this repo, or copy `skills/crimi-at-home/` into your skills folder. Then ask Claude for a murder mystery about your friends. The workflow lives in [`skills/crimi-at-home/SKILL.md`](skills/crimi-at-home/SKILL.md).

```bash
python3 skills/crimi-at-home/scripts/check_game.py skills/crimi-at-home/assets/example_game.json
swipl skills/crimi-at-home/scripts/logic.pl
uv run --with pytest pytest tests
```

`check_game.py` is plain Python (no dependencies); `logic.pl` needs [SWI-Prolog](https://www.swi-prolog.org/) (`brew install swi-prolog`). Printing envelopes and public cards needs `markdown` and `weasyprint`: see `scripts/make_pdf.py`. Open `skills/crimi-at-home/assets/board_template.html` in a browser to see the board.

## Credits and license

MIT. Started as a fork of [juanje/mystery-agents](https://github.com/juanje/mystery-agents) by Juanje Ojeda; see LICENSE and NOTICE.md.
