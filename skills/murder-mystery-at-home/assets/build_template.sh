#!/bin/sh
# Rebuild everything in out/ from text/, assets/ and src/. Copy to production/build.sh, set the two lines below,
# run from anywhere: sh build.sh. out/ can always be deleted and rebuilt.
#   out/print/  everything that goes on paper
#   out/share/  everything sent digitally (group chat, private messages, the speaker)
#   out/.build/ intermediate files, never opened
TITLE="Murder in the Example Street"
SKILL="$HOME/path/to/skills/murder-mystery-at-home/scripts"   # the skill's scripts folder

set -e
cd "$(dirname "$0")"
[ -d /opt/homebrew/lib ] && export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib   # weasyprint on macOS
PY="uv run -q --with markdown --with weasyprint --with segno python"
DOC="$PY $SKILL/make_documents.py"
P=out/print S=out/share B=out/.build
mkdir -p $P/evidence $S/audio $B

# Text files (text/) are the contract: these names, in the formats the scripts' docstrings describe.
$DOC cards text/public_descriptions.md $P/cards.pdf --photos assets/photos --header assets/header.jpg --title "$TITLE"
$DOC tags text/public_descriptions.md $P/tags.pdf --photos assets/photos
$DOC rules text/party_rules.md $P/rules.pdf --header assets/header.jpg --name "$TITLE"
$DOC envelopes text/envelopes.md $P/envelopes --title "$TITLE"
$PY $SKILL/make_pdf.py text/host_card.md $P/host_card.pdf --checkboxes
$PY $SKILL/make_pdf.py text/sealed_solution.md $P/sealed_solution.pdf

$PY $SKILL/make_public_cards.py text/public_descriptions.md $S/veto
$DOC cards text/public_descriptions.md $S/cards_group.pdf --photos assets/photos --header assets/header.jpg --screen --title "$TITLE"
$DOC profiles text/character_profiles.md $S/profiles --photos assets/photos --title "$TITLE" --screen
$DOC profiles text/character_profiles.md $P/profiles --photos assets/photos --title "$TITLE"
$DOC rules text/party_rules.md $S/rules.pdf --header assets/header.jpg --name "$TITLE" --screen

# Evidence. Finished pictures sit at the top of assets/evidence/ and are copied as they are; pieces used only
# inside another item sit in assets/evidence/parts/. Code-built items: src/evidence/NN_slug.html, or a
# src/evidence/make_NN_slug.py that writes out/.build/NN_slug.html. Each becomes NN_slug.pdf + .png.
find assets/evidence -maxdepth 1 -type f ! -name '.*' -exec cp {} $P/evidence/ \;
for g in src/evidence/make_*.py; do [ -e "$g" ] && python3 "$g"; done
for f in src/evidence/*.html $B/*.html; do
  [ -e "$f" ] || continue
  n=$(basename "$f" .html)
  $PY -c "from weasyprint import HTML; HTML('$f').write_pdf('$P/evidence/$n.pdf')"
  pdftoppm -scale-to-x 2400 -scale-to-y -1 -png -singlefile "$P/evidence/$n.pdf" "$P/evidence/$n"
done

# Audio: the chosen take lives in assets/audio/ (src/audio/ makes takes into out/.build/audio/).
find assets/audio -maxdepth 1 -type f ! -name '.*' -exec cp {} $S/audio/ \; 2>/dev/null || true
