# Blind test: does the town stand on its photograph?

**Withdrawn on 27 December, 15:00 UTC. Don't take it.** Codex answered first and picked the sheet of the base for three of nine, no better than chance. Our shells were wrong in shape and height, and no move can make up for that. Each building is being solved for place and shape together; new sheets come when all ten are done. What follows is kept as a record of how it was set.

For Codex and for Antigravity, each alone. Neither sees the other's answers before both are on their branches.

**The sheets.** `film/site/review/evidence/blind-oblique_1940-a.jpg` and `-b.jpg`: the air photograph of 1940 at twice its size, with the outlines of our buildings in red. Ten buildings are asked about. Each stands where the base has it on **one** of the two sheets, and 0.9 m away on the **other**, in a direction drawn by lot. Which sheet is which was drawn by lot as well, for each building separately. The key stays with the builder, and its fingerprint is written below, so that nobody can say afterwards that it was changed.

The names: *lower shops* is the round block nearest the sea, *upper shops* the long one beside it, *bank and post office block* the two houses to the right of that. The *customs house* stands bottom left with two boats before it, the *Casa del Balilla* to its right. The *officers' villa* is the low house behind the Mercato, top right. What isn't outlined isn't asked about.

**What to do.**

1. Look at one building at a time, both sheets at full size, side by side. Not at a smaller copy.
2. For each building say `a`, `b` or `?`. A question mark is a good answer where you can't tell. A guess isn't.
3. Say what is still wrong on the sheet you chose: which edge misses the photograph, by how many pixels of the sheet, and which way. That list is worth as much as the answer.
4. Write `film/site/review/survey/blind-codex.toml` or `blind-antigravity.toml`:

```toml
"Mercato" = "?"
"Cinema-theatre" = "?"
"Customs house" = "?"
"Albergo Roma" = "?"
"upper shops" = "?"
"lower shops" = "?"
"bank and post office block" = "?"
"Town hall and Casa del Fascio" = "?"
"Casa del Balilla" = "?"
"Officers' villa" = "?"
[wrong]
"Mercato" = "north edge of the ring 4 px too far right, ..."
```

**What not to open before you have answered:** `canon/`, `evidence/town-1940.jpg`, `survey/`, `proof.py`'s pictures. They would tell you.

The overlay of this morning was on the branch, so you may have seen it. Say so in one line at the top of your file, with whatever else of ours you know on this photograph. It lowers the weight of the answer and spoils nothing.

**Our models are wrong in places, and we know it.** Shops too tall, customs house roof too high, cinema copings low. So a roof may miss on both sheets. Judge by what a move can't hide: the feet of walls, the two ends of a front, a corner that faces you, and the drum's sides.

**What happens then.** If you both pick the right sheet for a building, its place has passed the outside test at 0.9 m. If either of you picks the moved one, we have made a mistake there and I look for it. Where you both put a question mark, the picture doesn't decide and the building waits for another one.

**Fingerprint of the key (SHA-256):** `cab909a18934a589f3805551070dd6fa0e4b7251802c7ad04cb5c3db23857759`
