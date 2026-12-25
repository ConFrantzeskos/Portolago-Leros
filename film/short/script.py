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

A love story, and the loved one is a town. It begins with a marsh and a bay like a lake. Italy arrives with aeroplanes, then with architects, and in six years builds a small town of curves and shade for its sailors and airmen. The film falls for it as anyone would, and says plainly who built it and why.

The first half is one spring day, 21 April 1938, when the Albergo Roma opened. The light is the light of that date. We follow a young woman in a pale dress through the arcades and along the sea wall, always a few steps behind, never near enough to know her. Most of those she passes wear uniform, as most people in the town did. The day ends with the evening walk by the water, filmed from the side like a procession.

Then the war. One picture in the market ring comes back five times from the same spot: sailors in 1938, the British beside the Italians, the Germans, and then two children running. Between them are small things that people remembered: a sprig of basil sent to a ship, a flag brought down before breakfast, a loaf. No fighting is shown, and nobody hurt.

The last part gives the town its other lives, and shows one building that was never made. It ends in the round court of the school, where children do learn Greek dances, with the ring opening out until the whole town and the bay are in the picture.

## The camera

* It moves toward and away from the light, at the height of a person or lower, wide and deep, and is already moving when the shot begins.
* It is still for the buildings that ask for it: verticals true, a long shadow across the ground, three to five seconds without a word.
* It goes close three times, to things on a wall by the sea: basil, bread, and nothing else.
* The evening walk is one long lateral move on a long lens. The dance is its answer.

## What is known and what is imagined

* The buildings follow the drawings, plans and photographs listed in the project's evidence notes. Each shows the original design, before war and alteration.
* The people are imagined. No photograph found shows a crowd in these streets. Their uniforms follow captioned photographs taken on Leros from 1940 to 1943 where there are any, and general dress of the time where there are not.
* Names and shop signs in the street are typical, not recorded, unless `facts.csv` gives a source.
* No emblem of the Nazi state is shown. The flag of the Kingdom of Italy appears once, coming down.
* Greek and Italian captions have not yet been read by a native speaker.
"""

SEEN = {
    "lago-01": "The bay before sunrise, from the sea wall in front of the school.",
    "lago-02": "Reeds in standing water, mist, the hills of the bay behind.",
    "lago-03": "Up through a young eucalyptus to the first sun in its leaves.",
    "lago-04": "The town from the water, one line of roofs under the hills. The title.",
    "lago-05": "Lepida. A flying boat comes low over the slip and banks away.",
    "lago-06": "One long rise from the surface of the bay, over the sea wall, to the roofs of the square.",
    "lago-07": "Straight down on the market. A file of sailors crosses with shadows longer than they are.",
    "lago-08": "The hotel's arcade. She walks ahead of us, into the light and out of it.",
    "lago-09": "The square, held still. Officers, sailors, a carabiniere, one car.",
    "lago-10": "Via Querini Stampalia, along the curved shop fronts, behind her.",
    "lago-11": "She stops at a curved window.",
    "lago-12": "The clock and water tower, from the ground.",
    "lago-13": "Round the ring of the market between the columns and the stalls.",
    "lago-14": "THE FIXED FRAME: the ring, the garden, the arch of light. 1938.",
    "lago-15": "The round court of the school, with children running, and up to the sky.",
    "lago-16": "The town hall and the Party's house. Two carabinieri.",
    "lago-17": "A villa on the officers' avenue. A mother and daughter come home.",
    "lago-18": "Above the villas, their gardens and the trees between them.",
    "lago-19": "A kitchen in the workers' houses in the afternoon.",
    "lago-20": "The infantry barracks. Sailors march out past the camera.",
    "lago-21": "A dormitory, beds made, morning.",
    "lago-22": "The evening walk. The camera goes along the promenade while the town goes by in front of the sea.",
    "lago-23": "She stands at the sea wall, looking out.",
    "lago-24": "The cinema with its lamps on, people going in.",
    "lago-25": "The market arches after dark. Two people leave together.",
    "lago-26": "The church, whole.",
    "lago-27": "The square at nightfall, empty.",
    "lago-28": "THE FIXED FRAME. British soldiers and Italian sailors.",
    "lago-29": "A sprig of basil tied with thread, on the sea wall. A destroyer's morning.",
    "lago-30": "The bay of the first shot, at noon, with nothing on it.",
    "lago-31": "A corridor in the naval hospital. A nurse walks away.",
    "lago-32": "From the tower: small pale specks coming down beyond the hill.",
    "lago-33": "The barracks roof at first light. A flag comes down.",
    "lago-34": "THE FIXED FRAME. German soldiers.",
    "lago-35": "A loaf in a cloth on a wall.",
    "lago-36": "The town hall with its seaward wing, and then without it.",
    "lago-37": "THE FIXED FRAME. Two children run through it.",
    "lago-38": "The long corridor of the barracks.",
    "lago-39": "An empty plot. The school that was never built stands up on it.",
    "lago-40": "The hotel and the cinema at dusk, lit.",
    "lago-41": "The round court of the school from above, a ring of dancers. The camera climbs until the bay is in the picture.",
    "lago-42": "The bay of the first shot at night.",
}


def clock(seconds):
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def main():
    facts = {r["id"] for r in csv.DictReader(open(HERE / "facts.csv", encoding="utf-8"))}
    now, body, shown = 0.0, [], [s for s in lago.FILM if not s.get("under")]
    for s in shown:
        join = s.get("join", 0)
        now -= 0 if join == "dip" else join
        hour = s["hour"]
        body.append(f"\n### {s['shot'][5:]} · {clock(now)} · {s['seconds']} s\n\n{SEEN[s['shot']]}  ")
        body.append(f"Hour: {int(hour)}:{round(hour % 1 * 60):02d}. Lens: {s['keys'][0][3]} mm." + (" Comes up from black." if join == "dip" else f" Dissolve, {join} s." if join else ""))
        for start, end, words, kind in s.get("text", []):
            if kind not in ("title", "date"):
                missing = [f for f in kind.split() if f[0] == "F" and f not in facts]
                assert not missing, missing
            body.append(f"  \nCaption, {clock(now + start)} to {clock(now + end)}: *{words}*" + ("" if kind in ("title", "date") else f"  \nFacts: {kind}"))
        now += s["seconds"]
    head = TREATMENT.format(long=clock(now + 10), shots=len(shown))
    end = f"\n### End · {clock(now)} · 10 s\n\nBlack.  \n*{lago.LAST_WORDS}*  \n" + "  \n".join(f"*{x}*" for x in lago.CREDITS) + "\n"
    (HERE / "script.md").write_text(head + "\n## Shots\n" + "\n".join(body) + "\n" + end, encoding="utf-8")
    print(clock(now + 10), len(shown))


if __name__ == "__main__":
    main()
