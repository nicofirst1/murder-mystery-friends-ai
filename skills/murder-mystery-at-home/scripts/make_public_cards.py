"""One PDF per friend: the shared setting plus the public card of the character based on them, sent for veto.

Usage: uv run --with markdown --with weasyprint python make_public_cards.py cards.md out_dir/
macOS: brew install pango, then prefix DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib

cards.md:
    ## The setting
    A few lines every friend sees: the occasion, the place, the victim, "tonight".

    ## Alex
    The public card of the character based on Alex: who they are, a habit to exaggerate,
    their line for tonight. Never their secret and never the plot.

    ## Sam
    ...

Rerun after every veto edit. Sections are split on "## " headings; text before the first one is ignored.
"""

import re
import sys
from pathlib import Path

from make_documents import split_cards
from make_pdf import render

INTRO = "This is the character based on you. Anything you'd rather not have in it? Tell the host before the party."


def main(src: str, out_dir: str) -> None:
    setting, cards = split_cards(Path(src).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    quoted = "\n".join("> " + line for line in setting.splitlines())
    for name, card in cards:
        md = f"# Murder mystery dinner\n\n*{INTRO}*\n\n{quoted}\n\n## {name}\n\n{card}\n"
        slug = re.sub(r"\W+", "_", name.lower())
        render(md, str(out / f"{slug}.pdf"), str(Path(src).resolve().parent))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
