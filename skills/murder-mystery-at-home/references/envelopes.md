# Envelopes, host card, solution

## Private envelopes (one per player per round)

Same four parts for everyone, including the killer, so no envelope looks different:

1. **What you know now.** Memories, what you saw or heard, in the player's own voice. Round 1 holds their pre-party story (only their own movements).
2. **What you must say or show this round.** One to three facts, as bullet points the player says in their own words, or things they show. **Everything the solution needs goes here**, never "if pushed": a player is never asked to choose silence where silence could break the game.
3. **Your goals.** What you try to achieve or protect ("keep the debt hidden", "make the table suspect S4"). Players may lie about anything that is not in part 2. The killer's goals steer the table: each round tells them what threat is coming, and may give them a true counter-argument ("S2 was the one in the bedroom"), but never a scripted lie.
4. **Questions to ask (optional).** One or two prompts aimed at named players about their own story, so everyone keeps talking; never a question that points at a clue or, in an innocent's envelope, at the killer. Add acting cues ("scoff when S4 says what you know is false").

### Rules

- **People never say times; evidence does.** Real guests place things by landmarks: "after V went to the study", "while S7 was in the bathroom", "before the toast". Exact minutes live only on records: logs, photo timestamps, call logs, a smartwatch. The minute timeline is the author's map and is never printed.
- **At most ~3 clues per player per round.** Published games give each player 1-3 items per round. A player holding eight facts forgets half of them.
- **Forced or optional, explicitly.** Forced = "you must say / show this now". Optional = lies, goals, questions, how they play it. Public cards need nobody.
- **A clue nobody is forced to bring might never come out.** With no game master, a key fact can't rely on someone remembering a nickname: give them the screenshot.

### Writing the text (learned from a host's review)

The forced box is the only script. Everything around it gives the player a situation and leaves the words to them.

- **Don't repeat the cover story as an order.** "When the host goes round the table, tell them you were in the hallway" turns a choice into a script. If each player gets a private character profile before the party, the profile already says what they tell the others, so Envelope 1 holds only the round's forced items and cues.
- **Don't script lies.** Give the killer the threat that is coming ("this round, S3's chat will show nobody was in the hallway"), not the answer to it; they invent their own deflection. Same for innocents: "you don't have to say why you were in the bedroom yet" instead of a ready-made excuse.
- **A forced line never depends on an optional one.** If round 3 says "I wasn't getting my coat", the player must have said "my coat" in round 2, and nothing forces that. Write forced lines that stand on their own.
- **No framing that hints at what the reader doesn't know.** "Then, because you believe it: S6 was by the shoe rack" tells an innocent player there is something to doubt about S6. "Watch S6's face" or a question aimed at S6 in an innocent's envelope does the same. A true line can still leak the plot through how it is introduced.
- **Don't make innocents the detectives of a specific clue.** "Take the log apart line by line" or "ask S4 what they make of the smell" steers the table toward the solution. Pointing at evidence is the host hint's job.
- **Forced items are facts, not speeches.** Write the box as bullet points of what must come out ("you weren't in the hallway: you were in the bathroom, on the phone"), and let the player say it their way. A recited paragraph sounds forced at the table and takes the fun away.
- **Don't repeat the profile.** A goal or trait the profile already gives doesn't come back in an envelope, unless the envelope adds a trigger the profile can't ("it's the main course, so it's time for your argument").
- **Don't presume how the table reacts.** "You've told the truth, so you're free to hunt" assumes the others believe her. Say what the character does, not what the table concludes.
- **Don't do the reasoning for the player.** Envelopes are opened before the round's public card, so never read the card back to them ("the log says the balcony door was open") or draw its conclusion ("so he must have drunk it just before"). At most, warn what's coming ("this round, the sensors will show the balcony door open; that was you").
- **Every cue needs a reason the character has.** "Keep your eyes off S6" only works with its why ("he might have seen you at the drawer"). If you can't give the reason without leaking, drop the cue. Cut inner-monologue cues ("wonder which of them was the bidder"): they give the player nothing to do.
- **Don't restate the game rules.** "You don't have to say whose face it was yet" repeats what the rules page already says about everything outside the box, and reads as a hint that it matters. Same for tone instructions on a forced fact ("you don't accuse him, you only say what you remember"): the player decides how to say it.
- **Nobody is ever "out of it".** Players are people, not a logic table: a character the evidence clears may still be suspected, so no envelope tells anyone they are cleared or safe.
- **Forced facts carry the concrete detail.** "The smell reminds you of poison" gives the table nothing to work with; "a faint bitter smell, like almonds" does. Give the sensory or physical detail and let the table make the link.
- **Questions are optional.** Mark them as such ("if the table goes quiet, you could ask S3 who paid him"); a question written as an order reads as forced.
- **Acting cues that land are physical and tied to the character's own secret:** keep turning your phone face down; look at your partner before you say the word "Hamburg". They give the player something to do without telling them what to conclude.

### Physical goals (real-world anchors)

Give some players a task in the real home that can happen any time during the round: take back your item from the bedroom drawer unseen, get rid of the letter in the kitchen, put a bottle back. Achieved goals score alongside naming the killer. Rules: **a physical goal never hides or destroys a clue the solution needs** (a planted false trail is fine), and **the killer gets no physical goal**: if anyone sees them plant something, the game is over.

Physical evidence that sits in the home from the start (a folder, a bin) can be found early by a searching player. Either accept it or keep the real item hidden until its round.

### Photo and file evidence

Photos the host takes in the real rooms, screenshots from real gadgets (smartwatch, home automation, phone chats). Put them behind a QR code printed in the envelope, a different link per player and round, so nobody can open them early or open someone else's.

## Public cards

Evidence laid on the table for everyone at the start of a round: the death and time of death (round 1), a log or record (round 2 or 3), the victim's coded note (round 3).

## Public character cards (before the party)

Each friend sees the public description of the character based on them and can veto it: who they are, a habit to exaggerate, their line for tonight. Never the secret, never the plot. `scripts/make_public_cards.py cards.md out/` makes one PDF per friend (the shared setting plus their card); rerun after every veto.

## Host card (spoiler-free)

For the person keeping time (the host, or the guest of honour if the host plays): when to open each envelope, when courses come, how to call the accusation, when to open the sealed solution. Add an **evidence count per round** ("round 3: one public card, four things players must say or show; if fewer came out, ask"), so a missed clue gets caught without anyone knowing the plot. `logic.pl` prints the counts. Nothing about the plot.

## Running a round

Who opens it, a fixed reveal order (public card first, then forced items player by player), a short recap, and a "this is all the evidence for this round" line.

## Sealed solution

Read aloud at the end: who, how, when, why, where the weapon or poison came from (one line), and each clue path in two or three sentences. Then personal goals are checked.

## Printing

`scripts/make_pdf.py` turns Markdown into A4 pages (envelopes, host card) or A6 cards (public clues).

For the styled documents use `scripts/make_documents.py`: `profiles` writes one dossier per player (`for_<player>.pdf`, never two profiles in one file), `rules` makes the one-page rules with a header image (`--header`), `cards` makes the public cards four to an A4 sheet. Put friends' photos in `photos/<character>.jpg` (lowercase name, spaces as `_`; a missing photo becomes an initials box).
