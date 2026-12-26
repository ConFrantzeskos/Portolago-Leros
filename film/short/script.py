"""Writes script.md from the shot list in pipeline/vision/lago.py, so that the words, times and facts are kept in one place.

    python script.py
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "pipeline/vision"))

import lago  # noqa: E402

TREATMENT = """# Portolago

*A short film about Portolago, now Lakki, on Leros. {long}, {shots} shots, 24 fps, 1920 × 1080. Italian, Greek and English captions, no voice.*

## Treatment

It begins with a marsh and a bay like a lake. Italy arrives with aeroplanes, then with architects, and in six years builds a small town of curves and shade for its sailors and airmen. The film falls for it as anyone would, and says plainly who built it and why.

The order matters. Before the Italians there were reeds and standing water, and not one eucalyptus. They brought the tree in to drain the ground, and the first leaves in the film come after the marsh, with that said over them.

The first half is one spring day, 21 April 1938, when the Albergo Roma opened. The light is the light of that date, and a caption says that some of the buildings were still on paper. The camera walks through the arcades and along the sea wall at the height of a person, as if it lived there. Nobody is seen. The town is laid out, swept and ready, and the sounds of people come from round corners: a file of boots, cups, a saw, a wireless switched off. The day ends with the evening walk by the water, filmed from the side.

Then the war. One picture in the market ring comes back four times from the same spot, and only the things on the ground change: fruit in 1938, sandbags in September 1943, wire and dead leaves in November, oranges and a child's ball in 1948. Between them are small things that people remembered: a sprig of basil sent to a ship, a flag brought down before breakfast, a loaf. No fighting is shown, and nobody hurt.

The last part gives the town its other lives, and shows one building that was never made. We rise above the round court of the school, where children do learn Greek dances, until the whole town is in the picture, then return to the bay after dark without a word.

## The camera

* It moves towards and away from the light, at the height of a person or lower, wide and deep, and is already moving when the shot begins.
* It is still for the buildings that ask for it: verticals true, a long shadow across the ground, three to five seconds without a word.
* It goes close three times, to things on a wall by the sea: basil, bread, and nothing else.
* The evening walk is one long lateral move on a long lens. The climb out of the school court is its answer.

## What is known and what is imagined

* The buildings follow the drawings, plans and photographs listed in the project's evidence notes. Plans and photographs give us the fronts. We have had to imagine parts of the backs, rooms and lost wings.
* What stands in the streets is imagined: cars, bicycles, boats, crates and awnings follow photographs of the time, not a record of these streets. No people are shown.
* Names and shop signs in the street are typical, not recorded, unless `facts.csv` gives a source.
* No emblem of the Nazi state is shown. The flag of the Kingdom of Italy flies on public buildings on 21 April 1938, a public holiday, and comes down in November 1943. No party flag is shown.
* Greek and Italian captions have not yet been read by a native speaker.
"""

SEEN = {
    "lago-01": "The bay before sunrise, from the sea wall in front of the school.",
    "lago-02": "Reeds in standing water, mist, the hills of the bay behind.",
    "lago-03": "Up through a young eucalyptus to the first sun in its leaves.",
    "lago-04": "The town from the water, one line of roofs under the hills. The title.",
    "lago-05": "Lepida. A flying boat comes low over the slip and banks away.",
    "lago-06": "One long rise from the surface of the bay, over the sea wall, to the roofs of the square.",
    "lago-43": "The ground, at the height of a knee. A tongue of cement runs out over brown silt. Grass breaks through at the edge.",
    "lago-07": "Straight down on the market in the morning, the shadows longer than the walls are high.",
    "lago-08": "The hotel's arcade, walked through, into the light and out of it.",
    "lago-09": "The square, held still. One car.",
    "lago-10": "Via Querini Stampalia, along the curved shopfronts.",
    "lago-11": "A curved window, close.",
    "lago-12": "The clock and water tower, from the ground.",
    "lago-13": "Round the ring of the market between the columns and the stalls.",
    "lago-14": "THE FIXED FRAME: the ring, the garden, the arch of light, the morning's fruit. 1938.",
    "lago-15": "The round court of the school, and up to the sky.",
    "lago-16": "The town hall and the Party's house, under one roof.",
    "lago-17": "A villa on the officers' avenue.",
    "lago-18": "Above the villas, their gardens and the trees between them.",
    "lago-19": "A kitchen in the workers' houses in the afternoon.",
    "lago-20": "The sailors' barracks, seen from the quay.",
    "lago-21": "The sick bay of the sailors’ barracks, beds made, morning.",
    "lago-22": "The evening walk. The camera goes along the promenade, lamps and palms passing in front of the sea.",
    "lago-23": "The sea wall, looking out.",
    "lago-24": "The cinema with its lamps on.",
    "lago-25": "The market arches after dark.",
    "lago-26": "The church, whole.",
    "lago-27": "An officers' villa at night. The wireless is on, the coffee is untouched and a cigarette burns by itself.",
    "lago-28": "THE FIXED FRAME. Sandbags, ammunition boxes, a stretcher. September 1943.",
    "lago-29": "A sprig of basil tied with thread, on the sea wall. A destroyer's morning.",
    "lago-44": "The two destroyers at their buoys, from the town quay. Columns of water stand up round them, and the sound comes two seconds later.",
    "lago-45": "Her bow, upright in the water, and the water closing.",
    "lago-30": "The bay of the first shot, later that morning, with nothing on it.",
    "lago-31": "A corridor in the naval hospital.",
    "lago-32": "From the tower, the ridge beyond the town.",
    "lago-33": "The barracks as the sun clears the ridge. A flag comes down.",
    "lago-34": "THE FIXED FRAME. Wire across the gate, a broken crate, dead leaves. November 1943.",
    "lago-35": "A loaf in a cloth on a wall.",
    "lago-36": "The town hall with its seaward wing, and then without it.",
    "lago-37": "THE FIXED FRAME. Oranges, a lady's bicycle, a red ball. 1948.",
    "lago-38": "The tiled passage of the Caserma Regina, with the morning coming in through the open doors.",
    "lago-39": "An empty plot, then the school that was never built, standing on it.",
    "lago-40": "The hotel and the cinema at dusk, lit.",
    "lago-41": "The round court of the school from above, empty. The camera climbs until the town and the bay are in the picture.",
    "lago-42": "The bay of the first shot at night.",
}


def clock(seconds):
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def tally(rows, used):
    """Write into the table of facts which shots each one now serves. What it says of the page is left alone."""
    for r in rows:
        rest = [w.strip() for w in r["used_in"].split(";") if w.strip() and not w.strip().startswith(("shot ", "shots ", "not used"))]
        shots = sorted(used.get(r["id"], ()))
        film = [("shots " if len(shots) > 1 else "shot ") + ", ".join(shots)] if shots else []
        r["used_in"] = "; ".join(film + rest) or "not used"
    with open(HERE / "facts.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    rows, used = list(csv.DictReader(open(HERE / "facts.csv", encoding="utf-8"))), {}
    facts = {r["id"] for r in rows}
    now, body, shown = 0.0, [], [s for s in lago.FILM if not s.get("under")]
    for s in shown:
        join = s.get("join", 0)
        now -= 0 if join == "dip" else join
        hour = s["hour"]
        body.append(f"\n### {s['shot'][5:]} · {clock(now)} · {s['seconds']} s\n\n{SEEN[s['shot']]}  ")
        body.append(f"Hour: {int(hour)}:{round(hour % 1 * 60):02d}. Lens: {s['keys'][0][3]} mm." + (" Comes up from black." if join == "dip" else f" Dissolve, {join} s." if join else ""))
        for start, end, words, kind in s.get("text", []):
            if kind not in ("title", "date"):
                missing = [f for f in kind.split() if f not in facts]
                assert kind.split() and not missing, (s["shot"], missing or "no source given")
                for f in kind.split():
                    used.setdefault(f, set()).add(s["shot"][5:])
            body.append(f"  \nCaption, {clock(now + start)} to {clock(now + end)}: *{words}*" + ("" if kind in ("title", "date") else f"  \nFacts: {kind}"))
        now += s["seconds"]
    head = TREATMENT.format(long=clock(now + 10), shots=len(shown))
    end = f"\n### End · {clock(now)} · 10 s\n\nBlack.  \n*{lago.LAST_WORDS}*  \n" + "  \n".join(f"*{x}*" for x in lago.CREDITS) + "\n"
    (HERE / "script.md").write_text(head + "\n## Shots\n" + "\n".join(body) + "\n" + end, encoding="utf-8")
    tally(rows, used)
    print(clock(now + 10), len(shown))


if __name__ == "__main__":
    main()
