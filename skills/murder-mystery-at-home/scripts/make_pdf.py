"""Markdown to print-ready PDF: A4 pages (envelopes, host card) or A6 cards (public clues).

Usage: uv run --with markdown --with weasyprint python make_pdf.py in.md out.pdf [--a6] [--rtl] [--checkboxes]
--checkboxes turns Markdown task items ("- [ ] ...") into empty boxes to tick on paper (host card).
macOS: brew install pango, then prefix DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib

Styling adapted from mystery-agents (MIT).
"""

import re
import sys
from pathlib import Path

CSS = """
@page { size: %(size)s; margin: %(margin)s; }
body { font-family: "DejaVu Sans", Arial, sans-serif; font-size: %(font)s; line-height: 1.55; color: #222; }
h1 { font-size: 1.8em; text-align: center; color: #2c3e50; border-bottom: 2px solid #8e2a22; padding-bottom: .3em; }
h2 { font-size: 1.35em; color: #34495e; margin-top: 1em; }
h3 { font-size: 1.1em; color: #34495e; }
blockquote { border-left: 4px solid #8e2a22; padding-left: 1em; margin-left: 0; font-style: italic; color: #555; }
table { border-collapse: collapse; width: 100%%; }
th, td { border: 1px solid #ccc; padding: 4px 6px; text-align: left; }
img { display: block; margin: 1em auto; max-width: 70%%; }
hr { border: none; border-top: 1px solid #bbb; margin: 1em 0; }
h1, h2, h3 { break-after: avoid; }
li, blockquote, img, table { break-inside: avoid; }
p, li { orphans: 3; widows: 3; }
"""
RTL = "body, h1, h2, h3 { direction: rtl; text-align: right; }"


def render(md: str, out: str, base: str = ".", a6: bool = False, rtl: bool = False) -> None:
    """Write Markdown text to a PDF; `base` is where relative image paths resolve."""
    import markdown
    from weasyprint import HTML

    size = {"size": "A6", "margin": "1cm", "font": "9pt"} if a6 else {"size": "A4", "margin": "2cm", "font": "11pt"}
    css = CSS % size + (RTL if rtl else "")
    body = markdown.markdown(md, extensions=["extra", "nl2br", "attr_list"])
    HTML(string=f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>", base_url=base).write_pdf(out)
    print("wrote", out)


def checkboxes(md: str) -> str:
    """'- [ ] item' -> '☐ item' as its own paragraph, so the printed card has boxes to tick."""
    return re.sub(r"^- \[ \] (.*)$", r"☐ \1\n", md, flags=re.M)


def main(src: str, out: str, a6: bool = False, rtl: bool = False, boxes: bool = False) -> None:
    md = Path(src).read_text(encoding="utf-8")
    render(checkboxes(md) if boxes else md, out, str(Path(src).resolve().parent), a6, rtl)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    main(*args, a6="--a6" in sys.argv, rtl="--rtl" in sys.argv, boxes="--checkboxes" in sys.argv)
