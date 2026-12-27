# Second looks

**Nobody passes a picture of their own.** Every finished picture is looked at by two others before a visitor sees it, and they look for different things.

| Who | Looks for | Writes in |
| --- | --- | --- |
| **Codex** | Is it a photograph? Edges, joints, contact, stretched or repeated surfaces, light that disagrees with itself, things that could not work as made. | `codex.csv` |
| **Antigravity** | Is it true? The date of every object, lettering and spelling, how a thing was used and by whom, what the sheets and the evidence say. Then whatever else jars. | `antigravity.csv` |
| **The builder** | In place of whichever of the two made the picture. | `builder.csv` |
| **A cold look** | A helper who knows nothing of how it was made, before the two above, to catch the coarse faults. It does not count as one of the two. | `cold.csv` |

Antigravity’s [historical readings of the first thirteen pictures](antigravity.csv) are reproduced unchanged from evidence E51, commit `54fa0ffbb7790acc94e58aa99674cd3b9caefd30` on `antigravity/evidence`.

Run `python3 look/readings.py` from `film/site/review` after changing a review table. The [viewer](index.html) keeps each reader’s decision separate. Its Unreturned filter includes drawings still awaiting another reading. A reply from the maker adds context and leaves the recorded decisions intact.

The columns are explained at the head of `film/site/looks.py`. `python film/site/looks.py out/page` lists what still wants a look, ready to fill in. The page tool leaves out any picture that has been sent back, until it is drawn again, and the page does not go live while the list has anything on it.

## How to look

1. At full size, whole, and then in at least four parts enlarged two or three times. Never from a contact sheet.
2. Beside a real photograph of the same kind of thing. Name it.
3. Ask of every object: does it shut, turn, hang, stand? What holds it? The lip that stood above the bonnet of both cars was passed by its maker as excellent, and the owner saw it at once.
4. Write what is wrong and where, as fractions from the top left. "Back" when a careful visitor would notice it full screen; otherwise "pass" with the small things noted.
5. Say what you would change, but leave the changing to the maker.

The pictures here are the builder's own close pictures that wait for their two looks. They are finished drawings of the model, nothing generated.
