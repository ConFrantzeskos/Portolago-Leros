"""Print a proposed diff, without writing files. Run at the project root.

python3 film/site/review/ideas/guide-31.py film    # rewritten film guide at 93497f1
python3 film/site/review/ideas/guide-31.py docs    # public guide corrected at e673a46

The input is the selected edition in the working directory. Check each change
before printing anything. Regenerate the town data after adopting new captions.
"""
import csv
import difflib
import io
import json
import re
import sys
from pathlib import Path


def checked(text, old, new, count=1):
    if text.count(old) != count:
        raise ValueError(f"Expected {count} occurrences of {old!r}, got {text.count(old)}")
    return text.replace(old, new)


# File keys refer to the three parallel copies in the film guide.
# Each number is an expected occurrence count, including alt text and enlarged views.
edits = [
    # F17, F30, F80, F120
    ("h", 1, "The services wanted houses spaced out among trees, harder for an airman to pick out from above.",
     "The military wanted small buildings far enough apart for trees to camouflage them."),
    ("h", 1, "Begin at the school. The five arches draw five bright shapes on the gallery floor in the morning.",
     "The Greek church of Panagia Limniotissa once stood here. In the morning sunlight falls through the five arches of the school courtyard onto the gallery floor."),
    ("h", 1, "A photograph taken on 4 November 1935</a>, look past the ranks of sailors on parade. Behind them the warehouse is still going up. The men standing at attention can date a row of walls more closely than a whole album of undated views.",
     "a photograph that AIAL dates to 4 November 1935</a>, sailors stand on parade in front of the warehouse. The walls reach the eaves. There is no roof yet. The Greek Ministry of Culture dates the building to 1939."),
    ("h", 1, "War reached Leros in 1940. The hills that hid ships from the open sea gave an approaching aircraft cover too. By the time it cleared the ridge there was very little warning for anyone on the quay.",
     "In October 1940 British aircraft bombed Portolago. Italian war bulletin no. 129 reported a hit on the Catholic church and gave the toll for the raid as 34 dead and 20 wounded."),
    # F45, San Giorgio and Lepida
    ("h", 1, "Across the bay and along the quay, the Greek state found new uses for the Italian military quarters. In 1949 the Royal Technical Schools took in boys displaced by the Greek Civil War. The workshops and dormitories occupied former barracks.",
     "In March 1949 the Royal Technical Schools opened in the former barracks at San Giorgio and Lepida. The pupils were aged 14 to 20. Many were young leftists or partisans captured during the Greek Civil War."),
    # The tower and the empty steps, church-1939. F28, F43, F104, F106
    ("h", 1, "In one drawing for San Francesco, the church might be a fortress. In another, the bells rise one above the other in a narrow tower. Walk up from the square and you can see which design the parish got.",
     "Bernabiti’s first design for San Francesco had two square towers. In the finished church one narrow tower rises directly above the door."),
    ("c", 1, "The church that went up on the hill has a different front.",
     "Two square towers flank the entrance."),
    ("h", 2, "The church that went up on the hill has a different front.",
     "Two square towers flank the entrance."),
    ("h", 2, "The church of San Francesco with three bells in its open tower and people standing along the platform",
     "Three bells hang in one tall opening above the door of San Francesco. People stand along the pavement on either side of the steps."),
    ("h", 2, "The congregation on the steps of San Francesco. The builders completed the church in May 1939.",
     "San Francesco. The steps are empty. A single figure stands in the road facing the church."),
    ("c", 1, "The congregation on the steps of San Francesco. The builders completed the church in May 1939.",
     "San Francesco. The steps are empty. A single figure stands in the road facing the church."),
    ("h", 1, "On the hill, San Francesco was still a building site that April. The builders finished in May 1939. Look at the people gathered on the white steps in the photograph. There are children at the front, all turned towards the camera.",
     "That April, San Francesco was still a building site. The church was finished in May 1939. In the photograph a child stands alone against the wall just left of the door."),
    ("h", 1, "The builders finish San Francesco in May. The church stands on the rise above the square.",
     "The builders finish San Francesco in May."),
    ("h", 1, "Repairs restore the roof of San Francesco. The church later serves the Orthodox parish of Agios Nikolaos.",
     "San Francesco is repaired after the wartime bombing."),
    ("hp", 1, "The church sits on the rise behind the square. Each of the three bells has an opening of its own, one above the next. From the street you can see sky right through the tower.",
     "From the street you can see sky between the three bells. They hang one above the other in a single tall opening."),
    ("hp", 1, "In one early proposal Bernabiti gave the church the walls of a fortress. The stone church that went up was still under construction on the day the hotel opened. The photograph of the congregation on the steps belongs to a later view of the town.",
     "Bernabiti’s drawing of 1930 gave the church the towers of a fortress. Work on the stone church began in 1937 and ended in May 1939."),
    ("hp", 1, "After repairs, San Francesco took its Greek name and became an Orthodox church.",
     "Repairs followed in 1951. Today this is the Orthodox church of Agios Nikolaos."),
    # Martinoli and Perotti pp. 232, 236–237 and 243. F15
    ("hp", 1, "Petracco and Bernabiti, by attribution",
     "Attributed to Armando Bernabiti by Martinoli and Perotti"),
    ("hp", 1, "The youth headquarters survived the war. It was demolished afterwards and a bank took its place. The nearby tobacco warehouse was hit during the fighting. They disappeared from the same street for different reasons.",
     "The youth headquarters survived the war. It was pulled down after 1947 and a bank took its place."),
    ("hc", 1, "An alternative design for the sailors’ quarters at Gonia.",
     "A design for general services and petty officers’ quarters at Gonia."),
    ("h", 1, "Perspective of a long plain two-storey barracks with a tall porch in the middle",
     "Perspective drawing of two long wings meeting at an entrance with three doors"),
    # The two schemes for Agia Marina, p. 255 and C0004, C0006
    ("h", 1, "The customs house at Agia Marina handled the traffic of the old port. Now look at the proposal for a larger building. The architect added a floor and drew a pergola along the quay. That part of the story ends on paper.",
     "At Agia Marina the customs house gained an upper floor and a pergola overlooking the quay. A larger scheme with new stores, offices and a terrace stayed on paper."),
    ("h", 3, "A proposal to enlarge the customs house at Agia Marina and shade the quay with a pergola.",
     "The unbuilt extension at Agia Marina. The plan puts a terrace above the new stores."),
    ("c", 1, "A proposal to enlarge the customs house at Agia Marina and shade the quay with a pergola.",
     "The unbuilt extension at Agia Marina. The plan puts a terrace above the new stores."),
    ("h", 1, "The seaplane station at Lepida began in 1923. Look for the small balcony over the door of the headquarters. It helps us tell the building in the photograph from another design for the same site.",
     "The seaplane station at Lepida dates from 1923. A small balcony over the door distinguishes the headquarters in the photograph from another proposal."),
    ("h", 1, "After the war two of the station’s hangars were dismantled and taken to Greece’s capital.",
     "After the war the Hellenic Air Force dismantled two hangars and reassembled one at Elefsina and the other at Dekelia."),
    ("h", 3, "The chapel seen from the central path. The open arch frames the altar.",
     "Two drawings of the cemetery chapel. The section shows the altar and the elevation shows the iron gates."),
    ("c", 1, "The chapel seen from the central path. The open arch frames the altar.",
     "Two drawings of the cemetery chapel. The section shows the altar and the elevation shows the iron gates."),
    ("h", 2, "The brick clock face looks towards the harbour.",
     "A balcony projects beside the clock on the brick tower."),
    ("c", 1, "The brick clock face looks towards the harbour.",
     "A balcony projects beside the clock on the brick tower."),
]


def changes(mode):
    if mode == "docs":
        f = "docs/battle-of-leros.html"
        before = Path(f).read_text(encoding="utf-8")
        return [(f, before, checked(before,
            "the navy had coastal guns above the bay, seaplanes at Lepida and a town for its personnel at Portolago, now Lakki.",
            "the navy had coastal guns above the bay and a town for its personnel at Portolago, now Lakki. Across the bay the Italian air force kept its seaplanes at Lepida."))]
    if mode != "film":
        raise SystemExit("Choose film or docs.")
    files = {"h": "film/site/index.html", "p": "film/site/places.json", "c": "film/site/archive/list.csv"}
    orig = {k: Path(f).read_text(encoding="utf-8") for k, f in files.items()}
    copy = orig.copy()
    for keys, count, old, new in edits:
        for key in keys:
            copy[key] = checked(copy[key], old, new, count)

    def data(name):
        match = re.search(fr'<script type="application/json" id="{name}">(.*?)</script>', copy["h"], re.S)
        return match.group(1).strip()

    if data("places") != copy["p"].strip():
        raise ValueError("Embedded places differ from places.json")
    json.loads(copy["p"])
    rows = list(csv.DictReader(io.StringIO(copy["c"])))
    if any(None in r or not r["link"] for r in rows):
        raise ValueError("Bad CSV field count or missing link")
    captions = {r["file"]: r["caption"] for r in rows}
    for group in json.loads(data("originals")).values():
        for figure in group:
            name = figure["file"] + ".jpg"
            if captions[name] != figure["caption"]:
                raise ValueError(f"Check caption for {name}")
    return [(f, orig[k], copy[k]) for k, f in files.items()]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass film or docs.")
    for name, old, new in changes(sys.argv[1]):
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                                   "a/" + name, "b/" + name, n=1))
