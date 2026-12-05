# murder-mystery-at-home

A Claude skill for writing a murder mystery dinner about **your real friends, in your real home**, where each friend plays a fictional version of themselves (or of another friend) and the night of the party is the night of the murder.

You and Claude co-write it over a week or so:

1. **Consent interviews.** Every friend says what their character may hide (debt? a secret romance? the killer?) and what is off limits. Nothing goes in a character without it.
2. **A skeleton** of seven role slots (spouse, witness, insider, scapegoat, catalyst, killer, unwitting alibi), triangles of secrets and a small non-murder secret for every innocent.
3. **Your home as the crime scene.** A floor plan, who can see whom from where, and a minute-by-minute timeline around the murder.
4. **Three envelope rounds**, decided in a clue table. No detective, no game master: a sealed solution at the end. People speak in landmarks, only records carry times. Physical goals in the real flat ("take back your item from the bedroom drawer unseen").
5. **Layered quality checks:** a Python checker for doors, sight lines and opportunity; a Prolog check of what the table can deduce after each round (who is still standing, independent paths, dead clues); review sub-agents; blind solver agents per round; a simulated table, then one human blind reader.
6. **A visual design board** (one offline HTML page) and public character cards each friend can veto.
7. **A production kit:** one build command turns the markdown into a styled print set (character profiles, rules, name tags, double-sided envelopes, phone versions to send), evidence built in code so times and numbers come out exact, QR codes, and a free local voice line for the opening announcement.

It has been used for one real party so far (seven friends, November 2026), and the lessons from that night are folded in. The story of how it was built, and what the AI was and wasn't good for, is in the blog post [My friends murdered me for my wife's birthday](https://nicolobrandizzi.com/blog/murder-mystery/).

## Use it

In Claude Code:

```
/plugin marketplace add nicofirst1/murder-mystery-friends-ai
/plugin install murder-mystery-at-home@murder-mystery-friends-ai
```

Or copy `skills/murder-mystery-at-home/` into your skills folder. Then ask Claude for a murder mystery about your friends. The workflow lives in [`skills/murder-mystery-at-home/SKILL.md`](skills/murder-mystery-at-home/SKILL.md).

```bash
python3 skills/murder-mystery-at-home/scripts/check_game.py skills/murder-mystery-at-home/assets/example_game.json
swipl skills/murder-mystery-at-home/scripts/logic.pl
uv run --with pytest --with markdown pytest tests
```

`check_game.py` is plain Python (no dependencies); `logic.pl` needs [SWI-Prolog](https://www.swi-prolog.org/) (`brew install swi-prolog`). Printing envelopes and public cards needs `markdown` and `weasyprint`: see `scripts/make_pdf.py`. Open `skills/murder-mystery-at-home/assets/board_template.html` in a browser to see the board.

## Credits and license

MIT. Started as a fork of [juanje/mystery-agents](https://github.com/juanje/mystery-agents) by Juanje Ojeda; see LICENSE and NOTICE.md.
