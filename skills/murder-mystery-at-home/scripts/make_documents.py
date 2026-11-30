"""The three printed documents of a party, in one visual identity (navy, oxblood, gold, serif).

Usage (from the skill's scripts/ folder):
  uv run --with markdown --with weasyprint python make_documents.py profiles profiles.md out_dir/ [--photos DIR] [--title T]
  uv run --with markdown --with weasyprint python make_documents.py rules rules.md rules.pdf [--header IMG] [--title T] [--name N]
  uv run --with markdown --with weasyprint python make_documents.py cards cards.md cards.pdf [--photos DIR] [--title T] [--header IMG] [--screen]
  uv run --with markdown --with weasyprint python make_documents.py tags cards.md tags.pdf [--photos DIR]
  uv run --with markdown --with weasyprint --with segno python make_documents.py envelopes envelopes.md out_dir/ [--title T]
macOS: brew install pango, then prefix DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib

profiles: one dossier PDF per player, named for_<player>.pdf, so each friend gets only their own.
  profiles.md needs a "## Shared part ..." section (its first two blockquote paragraphs become the opening
  lines of every dossier; the rest is ignored) and one "## <Character> (played by <Player>)" section per
  character. Anything after the player, such as ": THE KILLER", is dropped. "(played by ...)" is never printed.
  Inside a section, the paragraph starting **What you tell the others** and the paragraph starting
  **Your secret goal:** (or **Your secret goals:**) are lifted into boxed panels at the end. A paragraph
  that is only bold text becomes a small heading. Other headings (for example the shared one) are ignored.
rules: one A4 page. Everything from the first "## " heading on is printed; the title line and any
  "Spoiler-free" note before it are dropped. The font shrinks until it fits one page.
  --header IMG goes in the top band (cropped to fill); without it the band is a plain navy strip.
cards: one PDF of A6 cards, four per A4 sheet (cut along the dotted lines). The "## The setting ..." section
  is the first card, then one card per "## <Character>" section. Sections whose heading starts with "Notes"
  or contains "don't send" are dropped. The card's first paragraph is shown as the lead line.
  --header IMG goes on top of the setting card. --screen makes one card per A6 page with no cut lines,
  for sending to a group chat instead of printing.
photos: --photos DIR (default: assets/photos next to the folder holding the Markdown file, as in production/). The file for a character is the
  lowercased name with non-letters turned into "_", plus .jpg .jpeg .png or .webp: "Sam Lee" -> sam_lee.jpg.
  A missing photo becomes a box with the character's initials.
envelopes: one PDF per player, for_<player>_envelopes.pdf, one page per "### Envelope N" inside each
  "## <Character> (played by <Player>)" section. Write [QR: label](url) anywhere in an envelope: it is cut from
  the text and drawn as a QR code with its label under the text; a url that isn't http (e.g. TODO) gives a dashed
  "QR to come" box. Needs segno (add --with segno).
tags: one PDF of name tags, 90 x 55 mm landscape (clip-on or lanyard sleeve), ten per A4 sheet with cut lines:
  usage `... make_documents.py tags cards.md tags.pdf [--photos DIR]`. The cards file is read as for `cards`, so
  the tags always match the cards. A tag has the character's name and photo only.
"""

import argparse
import html
import re
import sys
from pathlib import Path

MARK = r"\*\*What you tell the others\*\*"
GOAL = r"\*\*Your secret goals?:?\*\*:?"
PLAYED = re.compile(r"^(.+?)\s*\(played by (.+?)\)")

CSS = """
:root { --ink:#1f2a37; --red:#8e2a22; --gold:#b08d57; --paper:#faf7f0; --mute:#5b6470; }
body { font-family: Georgia, "Iowan Old Style", Palatino, "DejaVu Serif", serif; color: var(--ink); line-height: 1.5; }
.sans, .kicker, h3 { font-family: "Avenir Next", "Helvetica Neue", Arial, "DejaVu Sans", sans-serif; }
.kicker { font-size: 7.5pt; letter-spacing: .22em; text-transform: uppercase; color: var(--gold); }
h1 { font-weight: normal; margin: 0; line-height: 1.05; }
h3 { font-size: 8pt; letter-spacing: .18em; text-transform: uppercase; color: var(--red); margin: 1.1em 0 .3em; break-after: avoid; }
p { margin: 0 0 .65em; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 .65em; padding-left: 1.2em; } li { margin-bottom: .25em; }
.band { background: var(--ink); border-bottom: 1.5mm solid var(--gold); }
.ph { background: #e9e3d6; color: var(--gold); border: .4mm solid var(--gold); display: flex; align-items: center; justify-content: center; font-size: 30pt; }
.photo { border: .4mm solid var(--gold); padding: 1mm; background: white; }
"""

PROFILE_CSS = """
@page { size: A4; margin: 16mm 0 18mm 0; background: var(--paper);
  @bottom-center { content: "%(title)s  ·  confidential  ·  page " counter(page) " of " counter(pages);
    font: 7pt "Avenir Next", "Helvetica Neue", Arial, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: #8a8f98; } }
@page :first { margin-top: 0; }
body { font-size: 10.5pt; }
.band { height: 11mm; padding: 4mm 15mm 0; box-sizing: border-box; display: flex; justify-content: space-between; }
.band .kicker { color: #d9c49a; }
.head { margin: 10mm 15mm 0; display: flex; gap: 8mm; align-items: flex-end; border-bottom: .4mm solid var(--gold); padding-bottom: 6mm; }
.head .photo, .head .ph { width: 38mm; height: 48mm; flex: none; box-sizing: border-box; }
.head img { width: 100%%; height: 100%%; object-fit: cover; display: block; }
.head h1 { font-size: 38pt; margin-top: 2mm; }
.stamp { display: inline-block; margin-top: 5mm; border: .5mm solid var(--red); color: var(--red); padding: 1mm 3mm;
  font: 7.5pt "Avenir Next", "Helvetica Neue", Arial, sans-serif; letter-spacing: .2em; text-transform: uppercase; transform: rotate(-3deg); }
.intro { margin: 7mm 18mm 0; font-style: italic; color: var(--mute); }
.intro p { margin-bottom: .4em; }
.main { margin: 6mm 18mm 0; }
.main p:first-child::first-letter { font-size: 2.1em; color: var(--red); }
.panels { margin: 4mm 18mm 0; }
.panel { break-inside: avoid; padding: 4mm 5mm 1.5mm; margin-bottom: 4mm; }
.panel h3 { margin-top: 0; }
.tell { background: white; border: .3mm solid var(--gold); border-left: 1.6mm solid var(--gold); }
.goal { background: #f3e4e1; border: .3mm solid var(--red); border-left: 1.6mm solid var(--red); }
"""

RULES_CSS = """
@page { size: A4; margin: 0 0 14mm 0; background: var(--paper); }
body { font-size: %(font)spt; }
.band { height: 48mm; position: relative; overflow: hidden; }
.band img { width: 100%%; height: 100%%; object-fit: cover; display: block; }
.band .kicker { position: absolute; left: 20mm; bottom: 6mm; color: #d9c49a; }
.title { margin: 9mm 20mm 0; text-align: center; border-bottom: .4mm solid var(--gold); padding-bottom: 4mm; }
.title h1 { font-size: 30pt; }
.rules { margin: 4mm 20mm 0; }
.rules h2 { font: 9pt "Avenir Next", "Helvetica Neue", Arial, sans-serif; letter-spacing: .18em; text-transform: uppercase;
  color: var(--red); margin: 1.1em 0 .35em; break-after: avoid; }
.rules h2::after { content: ""; display: block; width: 12mm; border-top: .5mm solid var(--gold); margin-top: 1.5mm; }
"""

CARD_CSS = """
@page { size: A4; margin: 0; }
body { font-size: 10pt; line-height: 1.4; }
table { width: 210mm; height: 294mm; border-collapse: collapse; table-layout: fixed; break-after: page; }
table:last-child { break-after: auto; }
td { width: 105mm; height: 147mm; padding: 0; border: .25mm dashed #b9b4a8; vertical-align: top; }
.card { height: 147mm; box-sizing: border-box; padding: 9mm 9mm 0; overflow: hidden; background: var(--paper); }
.card .kicker { font-size: 6pt; }
.who { display: flex; gap: 4mm; align-items: center; margin: 3mm 0 3.5mm; padding-bottom: 3.5mm; border-bottom: .3mm solid var(--gold); }
.who .photo, .who .ph { width: 25mm; height: 32mm; flex: none; box-sizing: border-box; }
.who .ph { font-size: 22pt; }
.who img { width: 100%; height: 100%; object-fit: cover; display: block; }
.who h1 { font-size: 28pt; }
.lead { font-style: italic; font-size: 10.8pt; color: var(--red); margin: 0 0 .8em; }
.lead p { margin: 0; }
.card em { color: var(--mute); }
.card ul { padding-left: 1.1em; }
.setting { background: var(--ink); color: #f1ead9; border-bottom: 1.5mm solid var(--gold); }
.setting h1 { font-size: 30pt; margin: 4mm 0 5mm; color: white; }
.setting .kicker { color: #d9c49a; }
.setting p { font-size: 12pt; line-height: 1.55; }
.hero { margin: -9mm -9mm 5mm; height: 42mm; overflow: hidden; border-bottom: 1mm solid var(--gold); }
.hero img { width: 100%; height: 100%; object-fit: cover; display: block; }
"""

SCREEN_CSS = "@page { size: 105mm 147mm; margin: 0; } .card { break-after: page; } .card:last-child { break-after: auto; }"


ENV_CSS = """
@page { size: A4; margin: 0 0 16mm 0; background: var(--paper);
  @bottom-center { content: "%(title)s  ·  open only when the host says so"; font: 7pt "Avenir Next", Arial, sans-serif;
    letter-spacing: .12em; text-transform: uppercase; color: #8a8f98; } }
body { font-size: 17pt; line-height: 1.45; }
.env { break-after: page; } .env:last-child { break-after: auto; }
.band { height: 11mm; padding: 4mm 15mm 0; box-sizing: border-box; display: flex; justify-content: space-between; }
.band .kicker { color: #d9c49a; }
.head { margin: 10mm 15mm 0; border-bottom: .4mm solid var(--gold); padding-bottom: 5mm; display: flex; align-items: flex-end; justify-content: space-between; }
.head h1 { font-size: 40pt; } .head .round { font: 12pt "Avenir Next", Arial, sans-serif; letter-spacing: .2em; text-transform: uppercase; color: var(--red); }
.body { margin: 7mm 15mm 0; }
.body p > strong:first-child { color: var(--red); }
.body ul { background: white; border: .3mm solid var(--gold); border-left: 1.6mm solid var(--red); padding: 3mm 5mm 2mm 9mm; margin: 2mm 0 5mm; }
.qrs { margin: 6mm 15mm 0; display: flex; flex-wrap: wrap; gap: 6mm; }
.qr { width: 52mm; text-align: center; font: 10pt "Avenir Next", Arial, sans-serif; color: var(--mute); }
.qr svg, .qr .todo { width: 52mm; height: 52mm; display: block; background: white; border: .3mm solid var(--gold); box-sizing: border-box; }
.qr .todo { display: flex; align-items: center; justify-content: center; color: var(--red); font-size: 8pt; border-style: dashed; }
@page back { margin: 0; @bottom-center { content: none; } }
.back { page: back; break-after: page; } .back:last-child { break-after: auto; }
.face { height: 148.5mm; box-sizing: border-box; padding: 12mm; text-align: center; display: flex; flex-direction: column; justify-content: center; }
.face.flip { transform: rotate(180deg); border-top: .3mm dashed #c9c2b2; }
.face .frame { border: .4mm solid var(--gold); padding: 14mm 10mm; }
.face h1 { font-size: 44pt; margin: 4mm 0; } .face .who { font-size: 20pt; color: var(--red); }
.face .note { font: 8pt "Avenir Next", Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #8a8f98; margin-top: 6mm; }
"""

TAG_CSS = """
@page { size: A4; margin: 8mm 15mm; }
table { width: 180mm; border-collapse: collapse; table-layout: fixed; break-after: page; }
table:last-child { break-after: auto; }
td { width: 90mm; height: 55mm; padding: 0; vertical-align: top; }
td:not(:empty) { border: .25mm dashed #b9b4a8; }
.tag { height: 55mm; box-sizing: border-box; display: flex; align-items: center; gap: 4mm; padding: 0 5mm; background: var(--paper);
  border-bottom: 2mm solid var(--ink); position: relative; }
.tag .photo, .tag .ph { width: 26mm; height: 34mm; flex: none; box-sizing: border-box; }
.tag .ph { font-size: 22pt; }
.tag img { width: 100%; height: 100%; object-fit: cover; display: block; }
.tag h1 { flex: 1; text-align: center; overflow-wrap: anywhere; }
"""


def slug(name: str) -> str:
    return re.sub(r"\W+", "_", name.lower()).strip("_")


def sections(text: str) -> list[tuple[str, str]]:
    """(heading, body) for each '## ' section; text before the first one is dropped."""
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.M)
    return [(h, re.sub(r"\n-{3,}\s*$", "", b.strip())) for h, b in zip(parts[1::2], parts[2::2])]


def md(text: str, heads: bool = True) -> str:
    import markdown

    out = markdown.markdown(text, extensions=["extra", "nl2br"])
    return not heads and out or re.sub(r"<p><strong>([^<]+)</strong></p>", r"<h3>\1</h3>", out)  # lone bold line = small heading


def photo(name: str, photos: Path) -> str:
    """<img> in a frame when photos/<slug>.jpg|jpeg|png|webp exists, else a box with initials."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        f = photos / f"{slug(name)}.{ext}"
        if f.exists():
            return f'<div class="photo"><img src="{f.resolve().as_uri()}"></div>'
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    return f'<div class="ph">{html.escape(initials)}</div>'


# Print versions: the cream fills the whole sheet, but text, bands and photos sit 6-8 mm inside the edge, which office
# printers can't reach, so a print at 100% cuts nothing (only a thin white rim, unless printed on cream paper).
# Screen versions (--screen) put everything edge to edge.
PRINT = {
    "profiles": "@page { margin: 8mm 8mm 18mm 8mm; } @page :first { margin-top: 8mm; } .band { padding: 4mm 7mm 0; }"
                " .head { margin: 10mm 7mm 0; } .intro, .main, .panels { margin-left: 10mm; margin-right: 10mm; }",
    "rules": "@page { margin: 8mm 8mm 14mm 8mm; } .band .kicker { left: 12mm; } .title, .rules { margin-left: 12mm; margin-right: 12mm; }",
    "cards": "@page { margin: 6mm; } table { width: 198mm; height: 283mm; } td { width: 99mm; height: 141mm; }"
             " .card { height: 141mm; } body { font-size: 9.2pt; margin: 0; } .lead { font-size: 10pt; }",
    "envelopes": "@page { margin: 8mm 8mm 16mm 8mm; } .band { padding: 4mm 7mm 0; } .head, .body, .qrs { margin-left: 7mm; margin-right: 7mm; }",
    "tags": "",
}


def paper(kind: str, screen: bool) -> str:
    return "" if screen else "@page { background: var(--paper); } " + PRINT[kind]


def write(body: str, css: str, out: Path, base: str = ".") -> int:
    from weasyprint import HTML

    doc = HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}{css}</style></head><body>{body}</body></html>", base_url=base).render()
    doc.write_pdf(str(out))
    print("wrote", out)
    return len(doc.pages)


# --- profiles -------------------------------------------------------------------------------

def parse_profiles(text: str) -> tuple[str, list[tuple[str, str, str]]]:
    """(opening lines as Markdown, [(character, player, body)])."""
    intro, people = "", []
    for head, body in sections(text):
        if head.lower().startswith("shared part"):
            quote = "\n".join(line[1:].strip() for line in body.splitlines() if line.startswith(">"))
            intro = "\n\n".join(re.split(r"\n\s*\n", quote.strip())[:2])
        elif m := PLAYED.match(head):
            people.append((m.group(1).strip(), m.group(2).strip(), body))
    return intro, people


def profile_html(name: str, intro: str, body: str, photos: Path, title: str) -> str:
    main, tell, goal = body, "", ""
    if m := re.search(GOAL, main):
        main, goal = main[: m.start()], main[m.end():]
        goal_title = "Your secret goals" if m.group(0).startswith("**Your secret goals") else "Your secret goal"
    if m := re.search(MARK, main):
        main, tell = main[: m.start()], main[m.end():]
    panels = ""
    if tell.strip():
        panels += f'<div class="panel tell"><h3>What you tell the others</h3>{md(tell.strip())}</div>'
    if goal.strip():
        panels += f'<div class="panel goal"><h3>{goal_title}</h3>{md(goal.strip()[0].upper() + goal.strip()[1:])}</div>'
    return f"""<div class="band"><span class="kicker">{html.escape(title)}</span><span class="kicker">Personal file</span></div>
<div class="head">{photo(name, photos)}<div><div class="kicker">Character dossier</div><h1>{html.escape(name)}</h1>
<div class="stamp">For your eyes only</div></div></div>
<div class="intro">{md(intro)}</div><div class="main">{md(main.strip())}</div><div class="panels">{panels}</div>"""


def make_profiles(src: Path, out_dir: Path, photos: Path, title: str, screen: bool = False) -> None:
    intro, people = parse_profiles(src.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, player, body in people:
        write(profile_html(name, intro, body, photos, title), PROFILE_CSS % {"title": title} + paper("profiles", screen), out_dir / f"for_{slug(player)}.pdf", str(src.parent))


# --- rules ----------------------------------------------------------------------------------

def make_rules(src: Path, out: Path, header: Path | None, title: str, kicker: str = "A murder mystery dinner",
               screen: bool = False) -> None:
    text = src.read_text(encoding="utf-8")
    text = text[re.search(r"^## ", text, re.M).start():]
    img = f'<img src="{header.resolve().as_uri()}">' if header and header.exists() else ""
    if header and not header.exists():
        print(f"header image {header} not found, using the plain band", file=sys.stderr)
    body = f'<div class="band">{img}<span class="kicker">{html.escape(kicker)}</span></div><div class="title"><h1>{html.escape(title)}</h1></div><div class="rules">{md(text)}</div>'
    for font in (13, 12.5, 12, 11.5, 11, 10.5, 10, 9.5, 9, 8.5):  # the largest size that fits one page
        if write(body, RULES_CSS % {"font": font} + paper("rules", screen), out, str(src.parent)) == 1:
            return
    sys.exit("rules do not fit one page even at 8.5pt: shorten the text")


# --- cards ----------------------------------------------------------------------------------

def read_cards(src: Path) -> tuple[str, list[tuple[str, str]]]:
    """(setting, [(character, card)]) from the cards file; notes sections are dropped."""
    return split_cards(src.read_text(encoding="utf-8"))


def split_cards(text: str) -> tuple[str, list[tuple[str, str]]]:
    setting, cards = "", []
    for head, body in sections(text):
        if re.match(r"notes?\b", head, re.I) or "don't send" in head.lower() or "don’t send" in head.lower():
            continue
        if head.lower().startswith("the setting"):
            setting = body
        else:
            cards.append((head, body))
    return setting, cards


def make_cards(src: Path, out: Path, photos: Path, title: str, header: Path | None = None, screen: bool = False) -> None:
    setting, cards = read_cards(src)
    cells = []
    if setting:
        hero = f'<div class="hero"><img src="{header.resolve().as_uri()}"></div>' if header and header.exists() else ""
        cells.append(f'<div class="card setting">{hero}<div class="kicker">{html.escape(title)}</div><h1>The setting</h1>{md(setting)}</div>')
    for name, body in cards:
        lead, _, rest = body.partition("\n\n")
        cells.append(f'<div class="card"><div class="kicker">{html.escape(title)}</div><div class="who">{photo(name, photos)}<h1>{html.escape(name)}</h1></div>'
                     f'<div class="lead">{md(lead, False)}</div>{md(rest)}</div>')
    if screen:  # one card per A6 page, no cut lines: for sending to a group chat
        write("".join(cells), CARD_CSS + SCREEN_CSS, out, str(src.parent))
        return
    cells += [""] * (-len(cells) % 4)
    write(grid(cells, 4, 2), CARD_CSS + paper("cards", False), out, str(src.parent))


def grid(cells: list[str], per_sheet: int, cols: int) -> str:
    """HTML tables, one per sheet, filling `cols` columns row by row."""
    return "".join("<table>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cells[i + r:i + r + cols]) + "</tr>" for r in range(0, per_sheet, cols)) + "</table>"
                   for i in range(0, len(cells), per_sheet))


def make_tags(src: Path, out: Path, photos: Path) -> None:
    cells = []
    for name, _ in read_cards(src)[1]:
        size = 38 if len(name) <= 5 else 32 if len(name) <= 7 else 25 if len(name) <= 10 else 18
        cells.append(f'<div class="tag">{photo(name, photos)}<h1 style="font-size:{size}pt">{html.escape(name)}</h1></div>')
    cells += [""] * (-len(cells) % 10)
    write(grid(cells, 10, 2), TAG_CSS + paper("tags", False), out, str(src.parent))


# --- envelopes ------------------------------------------------------------------------------

QR = re.compile(r"\s*\[QR: ([^\]]+)\]\(([^)]+)\)")


def qr_svg(url: str) -> str:
    import io
    import segno

    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="svg", border=2, scale=4, omitsize=True)
    return buf.getvalue().decode()


def envelope_html(name: str, number: str, label: str, body: str, title: str) -> str:
    """One envelope page; every [QR: label](url) is cut from the text and drawn as a code below it."""
    codes = QR.findall(body)
    text = QR.sub("", body).strip() or "Nothing to say on cue this round."
    todo = '<div class="todo">QR to come</div>'
    qrs = "".join(f'<div class="qr">{qr_svg(u) if u.startswith("http") else todo}{html.escape(l)}</div>' for l, u in codes)
    return (f'<div class="env"><div class="band"><span class="kicker">{html.escape(title)}</span><span class="kicker">Envelope {number}</span></div>'
            f'<div class="head"><h1>{html.escape(name)}</h1><span class="round">Envelope {number}{" · " + html.escape(label) if label else ""}</span></div>'
            f'<div class="body">{md(text, False)}</div>' + (f'<div class="qrs">{qrs}</div>' if qrs else "") + "</div>")


def envelope_back(name: str, number: str, title: str) -> str:
    """Outside of a fold-in-half envelope, printed on the back of its content page. The face is drawn on both
    halves, one turned 180 degrees, so it lands upright whichever edge the printer flips on."""
    face = (f'<div class="frame"><div class="kicker">{html.escape(title)}</div><h1>Envelope {number}</h1>'
            f'<div class="who">{html.escape(name)}</div><div class="note">Open only when the host says so</div></div>')
    return f'<div class="back"><div class="face flip">{face}</div><div class="face">{face}</div></div>'


def make_envelopes(src: Path, out_dir: Path, title: str) -> None:
    """One PDF per player (for_<player>_envelopes.pdf). Print double-sided: each envelope's text is the front of a
    sheet, its outside face the back. Fold the sheet in half across, text inwards."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for head, body in sections(src.read_text(encoding="utf-8")):
        if not (m := PLAYED.match(head)):
            continue
        name, player = m.group(1).strip(), m.group(2).strip()
        envs = re.split(r"^### +Envelope +(\d+)[ \t]*(.*)$", body, flags=re.M)
        pages = [envelope_html(name, n, lab.strip(" ·()"), b.strip().rstrip("-").strip(), title) + envelope_back(name, n, title)
                 for n, lab, b in zip(envs[1::3], envs[2::3], envs[3::3])]
        if pages:
            write("".join(pages), ENV_CSS % {"title": title} + paper("envelopes", False), out_dir / f"for_{slug(player)}_envelopes.pdf", str(src.parent))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Print the party documents.", usage=__doc__)
    ap.add_argument("kind", choices=["profiles", "rules", "cards", "tags", "envelopes"])
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--photos", type=Path)
    ap.add_argument("--header", type=Path)
    ap.add_argument("--title", default=None)
    ap.add_argument("--name", help="rules: the mystery's name, shown on the header band")
    ap.add_argument("--screen", action="store_true", help="screen version (cream, edge to edge); cards: also one card per page, for phones")
    a = ap.parse_args()
    photos = a.photos or a.src.resolve().parent.parent / "assets" / "photos"
    if a.kind == "profiles":
        make_profiles(a.src, a.out, photos, a.title or "Murder mystery dinner", a.screen)
    elif a.kind == "rules":
        make_rules(a.src, a.out, a.header, a.title or "Party rules", a.name or "A murder mystery dinner", a.screen)
    elif a.kind == "envelopes":
        make_envelopes(a.src, a.out, a.title or "Murder mystery dinner")
    elif a.kind == "tags":
        make_tags(a.src, a.out, photos)
    else:
        make_cards(a.src, a.out, photos, a.title or "Murder mystery dinner", a.header, a.screen)
