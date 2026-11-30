"""Checks for logic.pl, the board template and the public-card splitter.

Run: python3 tests/test_scripts.py   (or pytest). The logic.pl tests skip when swipl is not installed.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "murder-mystery-at-home"
sys.path.insert(0, str(SKILL / "scripts"))
from make_public_cards import split_cards  # noqa: E402
import make_documents as docs  # noqa: E402

EXAMPLE = SKILL / "assets" / "example_game.json"


def run_logic(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["swipl", str(SKILL / "scripts" / "logic.pl"), str(path)], capture_output=True, text=True)


def test_logic_pl_solves_the_example():
    if not shutil.which("swipl"):
        return print("skip: swipl not installed")
    out = run_logic(EXAMPLE)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "after round 2: 2 standing: S6, S7" in out.stdout
    assert "after round 3: 1 standing: S6" in out.stdout


def test_logic_pl_flags_an_optional_load_bearing_clue():
    if not shutil.which("swipl"):
        return print("skip: swipl not installed")
    game = json.loads(EXAMPLE.read_text())
    next(e for e in game["evidence"] if e["id"] == "sofa_photo")["forced"] = False
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "game.json"
        path.write_text(json.dumps(game))
        out = run_logic(path)
    assert out.returncode == 1
    assert "FAIL  sofa_photo" in out.stdout


def test_board_embeds_the_example_game():
    html = (SKILL / "assets" / "board_template.html").read_text()
    embedded = re.search(r'<script type="application/json" id="game">(.*?)</script>', html, re.S).group(1)
    assert json.loads(embedded) == json.loads(EXAMPLE.read_text())


def test_split_cards():
    setting, cards = split_cards("ignored\n## The setting\nA dinner.\n\n## Alex\nLoves maps.\n## Sam Lee\nLate.\n")
    assert setting == "A dinner."
    assert cards == [("Alex", "Loves maps."), ("Sam Lee", "Late.")]
    assert split_cards("## The setting (for all)\nA.\n## Notes (don't send)\nx\n")[0] == "A."


PROFILES = """# notes for the host

## Shared part (goes with every profile)

> Here is your character.
>
> Keep it secret.
>
> **The setting.** A flat in Rome.

---

## Ann Lee (played by Bo): THE KILLER

Story text.

**What you tell the others**

I was in the hall.

**Your secret goal:** win a bet.

---

## Cy (played by Di Fu)

Other story.

**Your secret goals:**
1. One
2. Two
"""


def tiny_png(path: Path) -> None:
    import struct
    import zlib

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))

    raw = b"\x00" + bytes([200, 100, 50]) * 4
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 1, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def count_pages():
    """Wrap docs.write so the last page count can be read back (the PDF itself is compressed)."""
    seen, orig = [], docs.write
    docs.write = lambda *a, **k: seen.append(orig(*a, **k)) or seen[-1]
    return seen


def test_parse_profiles():
    intro, people = docs.parse_profiles(PROFILES)
    assert intro == "Here is your character.\n\nKeep it secret."
    assert [(n, p) for n, p, _ in people] == [("Ann Lee", "Bo"), ("Cy", "Di Fu")]
    html = docs.profile_html("Ann Lee", intro, people[0][2], Path("."), "T")
    assert "killer" not in html.lower() and "played by" not in html and "Rome" not in html
    assert "What you tell the others" in html and "Win a bet." in html and ">AL<" in html  # initials placeholder


def test_documents_render():
    try:
        import markdown, weasyprint  # noqa: E401,F401
    except ImportError:
        return print("skip: markdown/weasyprint not installed")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        seen = count_pages()
        (d / "photos").mkdir()
        tiny_png(d / "photos" / "ann_lee.png")
        (d / "profiles.md").write_text(PROFILES)
        docs.make_profiles(d / "profiles.md", d / "out", d / "photos", "T")
        assert sorted(f.name for f in (d / "out").iterdir()) == ["for_bo.pdf", "for_di_fu.pdf"]
        assert b"killer" not in (d / "out" / "for_bo.pdf").read_bytes().lower()
        (d / "rules.md").write_text("# Rules\n\nSpoiler-free: x\n\n## The game\n\n" + "Line.\n\n- point\n\n" * 14)
        docs.make_rules(d / "rules.md", d / "rules.pdf", d / "missing.png", "Rules")
        assert seen[-1] == 1
        (d / "cards.md").write_text("## The setting (x)\nA dinner.\n\n---\n\n## Ann Lee\n**Lead.**\n\n- a\n\n## Cy\n**Lead.**\n\n## Notes for the host (don't send)\n- secret\n")
        docs.make_cards(d / "cards.md", d / "cards.pdf", d / "photos", "T")
        assert seen[-1] == 1  # setting + 2 cards on one sheet
        docs.make_tags(d / "cards.md", d / "tags.pdf", d / "photos")
        assert seen[-1] == 1  # 2 tags


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


def test_envelope_qr_markers():
    body = "- Show the log. [QR: The log](https://example.org/a) [QR: Later](TODO)\n\nAct calm."
    assert docs.QR.findall(body) == [("The log", "https://example.org/a"), ("Later", "TODO")]
    page = docs.envelope_html("Sam", "2", "", body, "T") if _has("segno") else ""
    if page:
        assert "QR to come" in page and "<svg" in page and "[QR" not in page
    assert docs.envelope_back("Sam", "2", "T").count("Envelope 2") == 2


def test_checkboxes():
    import make_pdf
    assert make_pdf.checkboxes("- [ ] a\ntext") == "☐ a\n\ntext"


def _has(mod: str) -> bool:
    import importlib.util
    return importlib.util.find_spec(mod) is not None
