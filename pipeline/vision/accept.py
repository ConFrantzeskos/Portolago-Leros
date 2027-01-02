"""The acceptance sheet: every single thing in layers 0 to 4, held against the four conditions of standards/layers.md.

    python accept.py                  count, layer by layer
    python accept.py write            the same, and every item into canon/acceptance.csv

A layer is accepted when every item in it meets all four. Nothing is averaged: one item that fails keeps its layer open.

  researched   two sources or more that don't share a root, both named
  agreed       a second reader who isn't its maker measured it from the source, and it is written down who and where (`read_by` and `read_at`, or the survey's own `by` and `read_at`)
               For an assumed datum, building position or site level, "search only" records a signed search. Nobody measured that value.
  exact        its margin at 19 chances in 20 lies inside the table of layers.md, and is never smaller than what the second reading bears out (`within`): for a building every corner of it, offset and turn and all, in one solution of every source. What no surviving source can place so well is locked at the margin reached, with the reason
               (`beyond`), a second reader (`beyond_read_by`) and signed metres (`beyond_to`). A building also needs signed degrees (`beyond_turn`). Count these apart,
               even where its margin lies inside the table. What one source alone ever showed stands as `single`, on the same terms, one grade lower
  clean        the machine finds nothing wrong with it, and no open job of canon/closing.md touches it (`job`)
"""
import csv
import sys
from math import ceil, hypot, isfinite
from pathlib import Path

import canon

MOST = dict(frame=0.5, land=2.0, edge=0.5, streets=0.5, places=0.5)    # the table of layers.md, in metres. Shore 2 m, heights in town apart
HEIGHT = dict(land=0.3, places=0.15)
OUT = Path(__file__).parent / "canon" / "acceptance.csv"
ROOT = Path(__file__).resolve().parents[2]
TURN = 0.5                                                             # degrees, each way, at 19 in 20
OTHERS = {"codex", "antigravity", "state surveyors"}                   # who counts as a second reader. Anybody new is written in here first
SEEN = ROOT / "film/site/review/survey/readings-03/comparison.csv"      # maker against second reader, mark by mark
ANOTHER = {"hotel boundary uncertain", "neighbouring stretch", "arcade apron"}         # the reader had another edge before him: no reading of this one
ASKS = ("researched", "agreed", "exact", "clean")


def clean(names):
    """Names as they count: a list of words. A bare word would be read letter by letter, and a blank, a stray space or another way of writing it is no second one."""
    return sorted({n.strip().lower() for n in names if isinstance(n, str) and n.strip()}) if isinstance(names, (list, tuple, set)) else []


def found(places, subject=None, *, house=None):
    """Require a data row on the job 7 sheets and check the subject when named. Other sources keep their original references."""
    good = []
    for p in places if isinstance(places, (list, tuple)) else []:
        path, _, row = p.partition("#") if isinstance(p, str) else ("", "", "")
        if ".." in Path(path).parts or Path(path).is_absolute():
            continue
        file = ROOT / path.strip()
        if path.strip() and file.is_file():
            lines = file.read_text("utf8", "replace").splitlines()
            if file.suffix == ".csv" and file.parent == SEEN.parent:
                # The return names the item in its first column. A heading or another item's row proves nothing.
                if not row.isdigit() or not 2 <= int(row) <= len(lines):
                    continue
                fields = next(csv.reader([lines[int(row) - 1]]))
                headings = next(csv.reader([lines[0]]))
                if not fields or len(fields) != len(headings):
                    continue
                if subject and "item" in headings and fields[headings.index("item")].split(".")[-1] != subject:
                    continue
                if subject and file.name == "wall-check.csv" and fields[0] != subject:
                    continue
                if file.name in ("places-pixels.csv", "places-review.csv"):
                    continue  # Original labels and search results cannot supply measured positions.
                if file.name == "places.csv":
                    mark = dict(zip(headings, fields))
                    if not house or mark.get("item") != house or mark.get("status") != "direct":
                        continue
                    try:
                        e, n, doubt = (float(mark[key]) for key in ("east", "north", "doubt"))
                    except (ValueError, KeyError):
                        continue
                    if not all(map(isfinite, (e, n, doubt))) or doubt <= 0:
                        continue
                good.append(p)
            elif not row or (1 <= int(row) <= len(lines) if row.isdigit() else row.replace("-", " ").lower() in " ".join(lines).lower()):
                good.append(p)
    return good


def magnitude(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x) and x >= 0


def covered(value, limit):
    return magnitude(value) and magnitude(limit) and value <= limit


SURVEY = SEEN.parent.parent.relative_to(ROOT).as_posix() + "/"
CURRENT = SURVEY + "readings-03/"
FLOOR = " · floor"
# The ten houses whose roof corners on the picture of 2021 were held against those of the other nine (readings-03/lean.md). Workers 14 and the hospital failed there.
ROOFED = {f"palazzina-{n:02d}" for n in range(5, 11)} | {"workers-11", "workers-12", "workers-13", "workers-15"}


def row_at(ref, sheet):
    """Read the cited physical line of one named return. A title, short record or continuation is no observation."""
    if not isinstance(ref, str):
        return {}
    path, _, line = ref.partition("#")
    if path != SURVEY + sheet or not line.isdecimal() or len(line) > 8 or not (ROOT / path).is_file():
        return {}
    with (ROOT / path).open(encoding="utf8", newline="") as stream:
        rows = csv.DictReader(stream)
        for row in rows:
            if rows.line_num == int(line) and None not in row and None not in row.values():
                return row
    return {}


def finite_fields(record, *fields):
    try:
        return all(isfinite(float(record[field])) for field in fields)
    except (KeyError, TypeError, ValueError):
        return False


def roof_witness(key, ref, record):
    """Require the corner actually used in the comparison, including all three original picks."""
    if key not in ROOFED or not finite_fields(record, "x1", "y1", "x2", "y2", "x3", "y3"):
        return False
    comparison = SEEN.with_name("lean.csv")
    if not comparison.is_file():
        return False
    with comparison.open(encoding="utf8", newline="") as stream:
        return any(r["used"] == "yes" and r["item"] == key and r["corner"] in ("NW", "NE", "SW", "SE")
                   and record.get("name") == key + " " + r["corner"]
                   and ref == SURVEY + "eaves21-codex.csv#" + r["eaves21_line"]
                   and finite_fields(r, "read_e", "read_n", "model_e", "model_n") for r in csv.DictReader(stream))


def house_witness(key, reader, ref):
    """The earlier surveys name several houses on a single sheet. Credit only the house and the reader behind the reference."""
    if not isinstance(ref, str) or not ref.startswith(SURVEY):
        return False
    relative = ref.removeprefix(SURVEY)
    if reader == "state surveyors" and key == "warehouse-25":
        mark = row_at(ref, "readings-03/warehouse-gnss.csv")
        return (mark.get("item") == key and mark.get("source") == "X0127" and mark.get("page") == "4648"
                and mark.get("corner") in ("1", "2", "3", "4") and finite_fields(mark, "gr_x", "gr_y", "local_e", "local_n"))
    if (key, relative) in (("townhall", "square.md"), ("school", "school-last-30.md")):
        return reader in ("codex", "antigravity") and bool(found([ref]))
    if reader != "codex":
        return False
    if relative in ("older-01.md", "older-01.md#49"):
        return key in ("regina-low", "regina-long") and bool(found([ref]))
    if record := row_at(ref, "mosaic-1943.csv"):
        return key == "club" and record.get("what") == "officers' club" and bool(record.get("codex"))
    if record := row_at(ref, "codex-methods/roofs21.csv"):
        labels = {"townhall": "hall round", "hotel": "hotel tower", "workers-12": "workers 12", "palazzina-09": "palazzina 09"}
        return key in labels and record.get("roof") == labels[key] and bool(record.get("aligned_E") and record.get("aligned_N"))
    if record := row_at(ref, "eaves21-codex.csv"):
        return roof_witness(key, ref, record)
    return ref.startswith(CURRENT + "places.csv#") and bool(found([ref], house=key))


def floor_witness(key, reader, ref, v):
    """Only the two legible finished-floor readings on sheet 28. Its drawing zero is 0.60 m lower."""
    if reader != "codex":
        return False
    mark = row_at(ref, "codex-methods/ink.csv")
    group = {"villa-01": "A1", "villa-02": "B"}.get(key)
    if not (group and mark.get("group") == group and mark.get("source") == "R51" and mark.get("state") == "found"
            and mark.get("kind") == "floor" and mark.get("legibility") == "clear"):
        return False
    try:
        height = float(mark["reading"])
    except (KeyError, ValueError):
        return False
    if not isfinite(height):
        return False
    if "level" not in v:
        return v.get("quantity", "finished floor") == "finished floor"
    rise = {"finished floor": 0.0, "drawing zero": 0.60}.get(v.get("quantity", "finished floor"))
    return rise is not None and magnitude(v["level"]) and abs(height - rise - v["level"]) < 1e-8


def signed_level(check, key, v, margin, bases):
    """The signature is for this quantity, centre, positive limit and decision together."""
    return (check.get("item") == key and check.get("site_basis") in bases and check.get("decision") in ("sign", "widen")
            and bool((check.get("reason") or "").strip()) and bool((check.get("quantity") or "").strip())
            and v.get("quantity") == check["quantity"]
            and finite_fields(check, "reference_m", "signed_m") and magnitude(v.get("level"))
            and v["level"] == float(check["reference_m"]) and magnitude(margin) and margin > 0
            and margin == v.get("beyond_to") == float(check["signed_m"]))


def searched(key, house, datum, v, margin, signed):
    """Bind a signed negative search to its actual subject. Only the Codex returns below are registered."""
    refs = v.get("search_at")
    if not (clean(v.get("search_by")) == ["codex"] and "codex" in signed
            and isinstance(refs, (list, tuple)) and refs and all(isinstance(ref, str) for ref in refs)):
        return False
    if datum:
        allowed = {CURRENT + "datum.md#3", SURVEY + "codex-methods/ink.md#3", SURVEY + "codex-methods/ink.md#28"}
        return (magnitude(v.get("above_mean_sea")) and v["above_mean_sea"] == 0
                and CURRENT + "datum.md#3" in refs and set(refs) <= allowed and found(refs, key) == list(refs))
    for ref in refs:
        if house:
            check = row_at(ref, "readings-03/places-review.csv")
            if not (check.get("item") == key and check.get("test") == "place" and check.get("result") == "gap"
                    and not check.get("direct") and check.get("note")):
                return False
        else:
            # The five workers' rises are written. Their site zeros remain assumptions.
            sheet = "commander-level.csv" if key == "comandante-16" else "floor-comparison-cloud.csv"
            check = row_at(ref, "readings-03/" + sheet)
            if len(refs) != 1 or not signed_level(check, key, v, margin, ("assumed",)):
                return False
    return True


def inferred(key, v, margin):
    """A level that Codex signed from a drawing or a photograph, without having read it at the spot himself: the cited comparison names the house, says that it isn't a mere
    assumption, and holds the very value and margin. It is no reading and never counts as one."""
    refs = v.get("inferred_at")
    if not (isinstance(refs, (list, tuple)) and len(refs) == 1 and "codex" in clean(v.get("beyond_read_by", []))):
        return False
    check = row_at(refs[0], "readings-03/floor-comparison-cloud.csv")
    return signed_level(check, key, v, margin, ("inferred", "site mark"))


def item(layer, name, roots, readers, margin, most, v, wrong, turn=0.0):
    """One row. `readers`: (name, where the reading is written) pairs. A margin that nobody has written down fails, and so does a concession without its reason and
    a second reader who has agreed to it (`beyond_read_by`)."""
    roots, beyond = clean(roots), v["beyond"].strip() if isinstance(v.get("beyond"), str) else ""
    subject = name.removeprefix("shore ") if layer in ("frame", "land", "edge", "streets") else None
    key = name.removesuffix(FLOOR)
    house = layer == "places" and key == name
    if layer == "places":
        evidence = [(n, ref) for n, at in readers if isinstance(at, (tuple, list)) for ref in at]
        if house:
            others = clean([n for n, ref in evidence if house_witness(key, n, ref)])
        else:
            others = clean([n for n, ref in evidence if floor_witness(key, n, ref, v)])
    else:
        others = clean([n for n, at in readers if found(at, subject)])
    fit = magnitude(margin) and magnitude(turn)
    limit = v.get("beyond_to")
    signed = set(clean(v.get("beyond_read_by", []))) & OTHERS
    ground = (layer, name) == ("land", "ground")
    datum = (layer, name) == ("land", "zero")
    angle_ok = covered(turn, v.get("beyond_turn")) if house else turn == 0 and "beyond_turn" not in v
    hill_ok = not ground or covered(v.get("may_be_out_west_hill"), v.get("beyond_to_west_hill"))
    granted = beyond and signed and fit and covered(margin, limit) and angle_ok and hill_ok
    alone = (len(roots) == 1 and isinstance(v.get("single"), str) and v["single"].strip()
             and set(clean(v.get("single_read_by", []))) & OTHERS and v.get("grade") in ("B", "C", "D", "E"))
    # Compare independently at full precision. A signed turn can be smaller than the general tolerance.
    exact = "no"
    if granted:
        exact = "conceded"
    elif (fit and turn <= TURN and margin <= most and not (alone or beyond or v.get("beyond_read_by")
          or limit is not None or "beyond_turn" in v or ground or datum)):
        exact = "yes"
    agreed = "yes" if set(others) & OTHERS else "no"
    researched = "yes" if len(roots) > 1 else "one source" if alone else "no"
    names = clean([n for n, _ in readers])
    if layer == "places":
        names = sorted(set(others) | ({"builder"} & set(names)))
        if not house and "inferred_at" in v:
            ok = (granted and inferred(key, v, margin) and not readers and roots
                  and (len(roots) > 1 or v.get("grade", "B") in ("B", "C", "D", "E"))
                  and not any(f in v for f in ("assumed", "search_at", "search_by", "single", "single_read_by", "read_by", "read_at")))
            agreed, exact, names = ("inferred", "conceded", []) if ok else ("no", "no", [])
            researched = "yes" if len(roots) > 1 else "one source" if ok and roots else "no"
            if ok:
                beyond = "Inferred site level. " + beyond
    if "inferred_at" in v and (layer != "places" or house):
        agreed, exact, names = "no", "no", []
    if datum or any(field in v for field in ("assumed", "search_at", "search_by")):
        # The maker's own surveys can underlie a guess. A second reading and a search are mutually exclusive.
        ok = ((datum or layer == "places") and "inferred_at" not in v and v.get("assumed") is True and granted and margin > 0
              and (not house or turn > 0) and not (v.get("single") or v.get("single_read_by") or v.get("read_at") or v.get("read_by"))
              and all(house and n == "builder" for n, _ in readers) and searched(key, house, datum, v, margin, signed))
        agreed, exact, names = ("search only", "assumed", []) if ok else ("no", "no", [])
        if len(roots) < 2:
            researched = agreed
        if ok:
            beyond = ("Assumed sea datum. " if datum else "Assumed position. " if house else "Assumed site level. ") + beyond
    return dict(layer=layer, item=name, researched=researched, agreed=agreed, exact=exact,
                clean="no" if wrong or v.get("job") else "yes", margin=f"{margin:.2f}" if fit else "", most=f"{most:.2f}",
                roots="; ".join(roots), readers="; ".join(names), why="; ".join([*wrong, *([v["job"]] if v.get("job") else []), *([beyond] if beyond else []), *([v["single"].strip()] if alone else [])]))


def within(misses):
    """How far off nineteen in twenty of the checks lie at most. Under twenty checks that's the worst of them. Nothing is taken off for the reader's own unsteadiness:
    nobody knows how it divides between the two, so this is how far a second pair of eyes confirms the thing, and no more."""
    m = sorted(abs(x) for x in misses)
    return m[ceil(0.95 * (len(m) - 1))] if m else None


def distance(row, field):
    value = float(row.get(field) or "nan")
    if not isfinite(value) or value < 0:
        raise ValueError(f"invalid {field} in {row}")
    return value


def at_street_level(rows, levels):
    """Match the 1940 readings before applying their signed cross-street distances.
    A different edge stays excluded, even if the new distance happens to be small."""
    expected = {(r["item"], r["line"], r["end"]): r["note"] for r in rows
                if r["file"] == "kerbs.csv" and r["source"].startswith("1940")}
    result = {}
    for r in levels:
        key = r["item"], r["kerbs_csv_line"], {"A": "1", "B": "2"}[r["point"]]
        if expected.pop(key, None) != r["note"] or not r["note"]:
            raise ValueError(f"unmatched street level reading {key}")
        distance(r, "street_level_m")
        if not all(isfinite(float(r[k] or "nan")) for k in ("across_at_1.20_m", "across_at_the_street_m")):
            raise ValueError(f"non-finite street comparison {key}")
        result[key] = abs(float(r["across_at_the_street_m"]))
    if expected:
        raise ValueError(f"missing street level readings: {list(expected)}")
    return result


def evidence(rows, ends, levels=None):
    """Use the historical checks except where the entire modern set is identified as the same exposed rock.
    A kerb mark beyond the end tests the direction across the street. Its full miss stays in the source table."""
    adjusted = at_street_level(rows, levels) if levels is not None else {}
    by, seen = {}, set()
    for q in rows:
        key = q["file"], q["line"], q["end"]
        if key in seen:
            raise ValueError(f"duplicate comparison {key}")
        seen.add(key)
        if q["note"] in ANOTHER:
            continue
        k = q["item"]
        modern = q["source"].startswith("2024")
        miss = distance(q, "offset_m")
        if q["file"] == "kerbs.csv" and (k, q["line"], q["end"]) in ends:
            end = ends[k, q["line"], q["end"]]
            full = distance(end, "offset_m")
            across, past = distance(end, "across_m"), distance(end, "past_end_m")
            # Millimetres in the decomposition, centimetres in the comparison.
            if abs(full - miss) > 0.0055 + 1e-9 or abs(hypot(across, past) - full) > 0.0013:
                raise ValueError(f"{k} row {q['line']}: stale or inconsistent end comparison")
            miss = across
        if q["file"] == "kerbs.csv" and q["source"].startswith("1940") and levels is not None:
            # Already transverse at the new height, including where the nearest end changed.
            miss = adjusted[k, q["line"], q["end"]]
        by.setdefault(k, {}).setdefault(modern, []).append((q, miss))

    result = {}
    for k, dates in by.items():
        today = dates.get(True, [])
        fixed = (len({(r["file"], r["line"]) for r, _ in today}) >= 3
                 and all(r["file"].startswith("coast-") and r["note"] == "same rock" for r, _ in today))
        chosen = today if fixed else dates.get(False) or today
        result[k] = within([miss for _, miss in chosen])
    return result


def paired(rows, readings):
    """Account for each end exactly once, including the ones expressly set aside."""
    expected = {}
    for file, items in readings.items():
        for line, r in enumerate(items, 2):
            for end in ("1", "2") if r["east2"] else ("1",):
                expected[file, str(line), end] = (r["item"].split(".")[-1], r["source"])
    for row in rows:
        key = row["file"], row["line"], row["end"]
        source = row["source"]
        if row["file"].startswith("coast-") and source.startswith("2024"):
            source = "Esri World Imagery 2024"
        if expected.pop(key, None) != (row["item"], source):
            raise ValueError(f"comparison does not match a distinct source reading: {key}")
    if expected:
        raise ValueError(f"missing comparisons: {list(expected)}")


def confirmed():
    ends = {}
    with open(SEEN.with_name("kerb-ends.csv"), encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["nearest"] in ("start", "finish"):
                key = r["item"], r["kerbs_csv_line"], {"A": "1", "B": "2"}[r["point"]]
                if key in ends:
                    raise ValueError(f"duplicate kerb end {key}")
                ends[key] = r
    readings = {}
    for file in ("kerbs.csv", "jetties.csv", "mole-east.csv", "shore.csv", "coast-west.csv", "coast-east.csv", "coast-south.csv"):
        with open(SEEN.with_name(file), encoding="utf8") as f:
            readings[file] = list(csv.DictReader(f))
    with open(SEEN, encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    paired(rows, readings)
    with open(SEEN.with_name("kerb-levels.csv"), encoding="utf8") as f:
        return evidence(rows, ends, csv.DictReader(f))


def widest(own, *checks):
    """Manual and measured limits both apply. An invalid margin must never be hidden by a valid one."""
    values = [own, *(v for v in checks if v is not None)]
    if not all(map(magnitude, values)):
        return None
    return max(values)


def readers(v, surveys=(), used=()):
    """Who measured it, and where that is written. Only what is written down counts: on the thing itself, or on the survey that read it."""
    return [(n, v.get("read_at", [])) for n in clean(v.get("read_by", []))] + [(n, surveys.get(s, {}).get("read_at", [])) for s in used for n in clean(surveys.get(s, {}).get("by", []))]


def place_bounds(v, region, turn):
    """Where there is no fit an assumption needs its own two estimates. A signature is never itself an estimate."""
    if v.get("assumed") is True:
        def larger(measured, field):
            estimate = v.get(field, measured)
            return widest(estimate, measured)
        region, turn = larger(region, "may_be_out"), larger(turn, "turn_may_be_out")
    return region, turn


def floor_item(key, record):
    """Keep the two sets of signatures and references on a building separate."""
    v = {field.removeprefix("level_"): value for field, value in record.items() if field.startswith("level_")}
    v["level"] = record.get("level")
    return item("places", key + FLOOR, v.get("roots", []), readers(v), v.get("may_be_out"), HEIGHT["places"], v, [])


def sheet():
    rows = []
    frame, land, edge, streets = (canon.layer(n) for n in ("frame", "land", "edge", "streets"))
    surveys = frame.get("surveys", {})
    faults = {n: canon.TESTS[n]() for n in MOST}
    eyes = confirmed()
    about = lambda layer, key: [f for f in faults[layer] if f.startswith(key + ":") or f.startswith(key + " ") or f" and {key} stand" in f]

    for k, v in frame.get("sources", {}).items():
        if v.get("layer", 0) != 0:    # a front that places windows and no ground waits for its own layer
            continue
        rows.append(item("frame", k, [k, *v.get("roots", [])], readers(v), widest(v.get("scatter"), v.get("confirmed_to")), v.get("allowed", MOST["frame"]), v, about("frame", k)))

    for k in ("zero", "ground", "quay"):
        v = land.get(k, {})
        rows.append(item("land", k, v.get("roots", [v["root"]] if "root" in v else []), readers(v), v.get("may_be_out"), HEIGHT["land"], v, about("land", k)))
    for k, v in land.get("shore", {}).items():
        rows.append(item("land", "shore " + k, [v[w] for w in ("taken_from", "checked_with") if v.get(w)], readers(v), widest(v.get("may_be_out"), eyes.get(k)), MOST["land"], v, about("land", k)))

    for layer, groups in (("edge", ("lines", "piers")), ("streets", ("lines",))):
        for g in groups:
            for k, v in canon.layer(layer).get(g, {}).items():
                if not canon.stands(v):    # a jetty that only the wartime pictures show is no part of the town of 1938
                    continue
                rows.append(item(layer, k, v.get("roots", []), readers(v), widest(v.get("may_be_out"), v.get("confirmed_to"), eyes.get(k)), MOST[layer], v, about(layer, k)))

    import adjust
    net = adjust.solve(adjust.table())
    ours, far = canon.outlines(), adjust.margins(net)
    for k in canon.layer("places"):
        v = canon.settled(k)
        if not canon.stands(v):
            continue
        region = far.get(k)    # every corner at 19 in 20, offset and turn included, inside the circle (agreed 2 January, before either had seen who passes)
        if region and v.get("not_known"):
            region = max(region, v["allowed"])
        also = canon.against(k, v, ours[k])[2] if k in ours else set()
        report = adjust.report(k, net) if k in far else None
        turn = abs(report[2]) + 1.96 * report[5] if report is not None else None
        region, turn = place_bounds(v, region, turn)
        rows.append(item("places", k, also, readers(v, surveys, v.get("measured", {})), region, MOST["places"], v,
                         about("places", k) + [f for f in faults["streets"] if f.startswith(k + " ")], turn))
        rows.append(floor_item(k, v))
    return rows


def prove():
    """One good item, and one fault planted in it at a time. Each must be caught by its own question and by no other. Most of these are Codex's of 2 January."""
    here = ["pipeline/vision/accept.py#1"]
    good = dict(roots=["a", "b"], readers=[("builder", here), ("codex", here)], margin=0.4, v={}, wrong=[])
    lost = dict(beyond="lost", beyond_to=2.0, beyond_read_by=["codex"])
    alone = dict(single="only the print of 1940", single_read_by=["codex"], grade="B")
    planted = [(None, {}), ("researched", dict(roots=["a", "a"])), ("researched", dict(roots=["a", " "])), ("researched", dict(roots=["a", "a "])),
               ("agreed", dict(readers=[("builder", here)])), ("agreed", dict(readers=[("Builder ", here)])), ("agreed", dict(readers=[("", here)])), ("agreed", dict(readers=[("codex", [])])),
               ("agreed", dict(readers=[("codex", ["no/such/file.csv#4"])])), ("exact", dict(margin=0.6)), ("exact", dict(margin=-0.1)), ("exact", dict(margin=float("nan"))),
               ("exact", dict(margin=None, v=lost)), ("exact", dict(margin=False)), ("exact", dict(turn=0.7)), ("researched", dict(roots="single-source")),
               ("agreed", dict(readers=[("not assigned", here)])), ("agreed", dict(readers=[(False, here)])), ("agreed", dict(readers=[("codex", ["pipeline/vision/accept.py#9999999"])])),
               ("agreed", dict(readers=readers(dict(read_by="codex", read_at=here)))), ("exact", dict(margin=0.7, v={**lost, "beyond_read_by": "codex"})), ("exact", dict(margin=2.0, v={**lost, "beyond": "  "})), ("exact", dict(margin=2.0, v=dict(beyond="lost", beyond_to=2.0))), ("exact", dict(margin=2.1, v=lost)), ("exact", dict(margin=2.0, v={**lost, "beyond_to": None})),
               ("researched", dict(roots=["a"], v={**alone, "single_read_by": ["builder"]})), ("researched", dict(roots=["a"], v={**alone, "single": " "})), ("researched", dict(roots=[], v=alone)),
               ("exact", dict(margin=2.0, v={**lost, "beyond_read_by": ["builder"]})), ("clean", dict(wrong=["out"])), ("clean", dict(v=dict(job="open")))]
    for asks, fault in planted:
        g = {**good, **fault}
        r = item("streets", "planted", g["roots"], g["readers"], g["margin"], 0.5, g["v"], g["wrong"], g.get("turn", 0.0))
        if [a for a in ASKS if r[a] == "no"] != ([asks] if asks else []):
            raise SystemExit(f"accept.py is broken: {fault} planted in '{asks}' came out as {r}")
    old = dict(file="shore.csv", item="test", line="2", end="1", source="O0633", offset_m="4", note="reading")
    rocks = [dict(old, file="coast-west.csv", line=str(i), source="2024", offset_m=str(i), note="same rock") for i in (2, 3, 7)]
    locator = dict(rocks[0], line="8", offset_m="90", note="neighbouring stretch")
    for rows, want in [([old, *rocks, locator], 7), ([old, *rocks[:2]], 4),
                       ([old, *rocks[:2], dict(rocks[2], note="reading")], 4), ([old, dict(rocks[0], note="reading")], 4)]:
        if evidence(rows, {}) != {"test": want}:
            raise SystemExit("accept.py is broken: the edge and date must decide which checks count")
    end = {("test", "2", "1"): dict(offset_m="4", across_m="0.8", past_end_m="3.919")}
    if evidence([dict(old, file="kerbs.csv")], end) != {"test": 0.8} or evidence([old], end) != {"test": 4.0}:
        raise SystemExit("accept.py is broken: only the named kerb takes the transverse component")
    mark = dict(old, file="kerbs.csv", source="1940 aerial.jpg")
    level = dict(item="test", kerbs_csv_line="2", point="A", street_level_m="1.7", note="reading",
                 **{"across_at_1.20_m": "0.80", "across_at_the_street_m": "-1.25"})
    if evidence([mark, old], end, [level]) != {"test": 4.0} or evidence([mark], end, [level]) != {"test": 1.25}:
        raise SystemExit("accept.py is broken: a local height belongs to one mark, even past an end")
    for bad in ([], [level, level], [dict(level, item="other")], [dict(level, note="hotel boundary uncertain")],
                [dict(level, street_level_m="-1")], [dict(level, across_at_the_street_m="nan")]):
        try:
            evidence([mark], end, bad)
        except ValueError:
            continue
        raise SystemExit(f"accept.py took an invalid street level: {bad}")
    if (within([0.1] * 19 + [-9.0]), within([0.1] * 20 + [-9.0]), within([0.2, -0.4]), within([])) != (9.0, 0.1, 0.4, None) or (widest(0.2, 0.9), widest(0.9, 0.2), widest(None, 0.2)) != (0.9, 0.9, None):
        raise SystemExit("accept.py is broken: a margin may not be smaller than what the second reading bears out")

    def check(m, record, roots=("a", "b"), turn=0):
        trial = item("streets", "planted", list(roots), [("codex", here)], m, 0.5, record, [], turn)
        return trial["researched"], trial["exact"]

    for m in (0.40, 0.43, 0.50, 2.0):
        signed = dict(lost, beyond_to=m)
        if (check(m, signed) != ("yes", "conceded") or check(m + 0.0001, signed)[1] != "no"
                or check(m, signed, turn=1.0)[1] != "no" or check(m, {})[1] != ("yes" if m <= 0.50 else "no")):
            raise SystemExit(f"accept.py ignored a signed limit at {m}")
        if check(m, dict(beyond_read_by=["codex"]))[1] != "no" or check(m, dict(beyond="shared picture"))[1] != "no":
            raise SystemExit(f"accept.py took a partial concession at {m}")
        for fault in (dict(beyond=" "), dict(beyond_read_by=["builder"]), dict(beyond_to=None), dict(beyond_to=True),
                      dict(beyond_to=float("inf")), dict(beyond_to=float("nan")), dict(beyond_to=-0.001)):
            if check(m, {**signed, **fault})[1] != "no":
                raise SystemExit(f"accept.py took a broken concession: {fault}")
    if (check(0, dict(lost, beyond_to=-0.001))[1] != "no" or check(0.4, alone, ("a",)) != ("one source", "no")
            or check(0.4, dict(lost, **alone), ("a", "A ")) != ("one source", "conceded")
            or any(check(0.4, {**lost, **alone, "grade": g}, ("a",))[0] != "no" for g in ("A", None, ""))):
        raise SystemExit("accept.py is broken: one source needs its own signed limit and a lower grade")

    def pose(turn, record, distance=0.75):
        return item("places", "example", ["a", "b"], [("codex", here)], distance, 0.5, record, [], turn)["exact"]

    for a in (0.35, TURN, 1.25):
        pair = dict(lost, beyond_to=0.75, beyond_turn=a)
        if (pose(a, pair) != "conceded" or pose(a + 0.0001, pair) != "no" or pose(a, pair, 0.7501) != "no"
                or pose(a, lost) != "no" or pose(0.1, dict(beyond_turn=a), 0.1) != "no"
                or pose(a, dict(pair, beyond_read_by=["builder"])) != "no"):
            raise SystemExit("accept.py must enforce both signed limits on a building")
    if pose(TURN, {}, 0.5) != "yes" or pose(TURN + 0.0001, {}, 0.5) != "no":
        raise SystemExit("accept.py lost the ordinary turn limit")
    hill = dict(lost, may_be_out_west_hill=3.0, beyond_to_west_hill=3.0)

    def terrain(record):
        return item("land", "ground", ["a", "b"], [("codex", here)], 0.79, 0.3, record, [])["exact"]

    if terrain(hill) != "conceded" or terrain(dict(hill, may_be_out_west_hill=3.001)) != "no" or terrain(lost) != "no":
        raise SystemExit("accept.py must check the west hill separately")
    for bad in (None, True, -0.01, "1.0", float("inf"), float("nan")):
        if (pose(0, dict(pair, beyond_turn=bad)) != "no" or pose(bad, pair) != "no"
                or terrain(dict(hill, may_be_out_west_hill=bad)) != "no" or terrain(dict(hill, beyond_to_west_hill=bad)) != "no"):
            raise SystemExit(f"accept.py accepted an invalid angle or west hill limit {bad}")

    zero = dict(lost, assumed=True, above_mean_sea=0.0, search_by=["codex"], search_at=[CURRENT + "datum.md#3"], beyond_to=0.4)

    def datum(record):
        return item("land", "zero", ["a", "b"], readers(record), 0.40, 0.30, record, [])

    z = datum(zero)
    if z["agreed"] != "search only" or z["readers"] or z["exact"] != "assumed":
        raise SystemExit("accept.py must distinguish a search from a measured datum")
    for fault in (dict(assumed=False), dict(above_mean_sea=0.1), dict(above_mean_sea=False), dict(search_by=["builder"]),
                  dict(search_at=[]), dict(search_at=[*here, "missing.csv#2"]), dict(read_by=["codex"], read_at=here),
                  dict(beyond=""), dict(beyond_to=0.39), dict(beyond_read_by=[])):
        if datum({**zero, **fault})["agreed"] != "no":
            raise SystemExit(f"accept.py gave credit for a missing datum: {fault}")

    # A traceable building reference must be a contact on this wall, never a locator or a floor.
    path = SEEN.with_name("places.csv").relative_to(ROOT)
    for k, row, credit in (("market", 5, "yes"), ("market", 3, "no"), ("church", 6, "no"),
                           ("querini", 14, "yes"), ("querini", 15, "yes"), ("barracks", 32, "yes"), ("balilla", 17, "yes"),
                           ("barracks", 5, "no"), ("market · floor", 5, "no"), ("regina", 45, "no"),
                           ("gonia-26", 35, "no"), ("iceworks-28", 39, "no"), ("hospital", 42, "no")):
        trial = item("places", k, ["a", "b"], [("codex", [f"{path}#{row}"])], 0.4, 0.5, {}, [])
        if trial["agreed"] != credit:
            raise SystemExit(f"accept.py gave the wrong credit on {k} at {path}#{row}")


    prove_places()


def prove_places():
    """Try wrong subjects, quantities, readers and result types on the actual returns."""
    ink = SURVEY + "codex-methods/ink.csv#"
    gaps = CURRENT + "places-review.csv#"
    floors = CURRENT + "floor-comparison-cloud.csv#"

    def credit(key, ref, who="codex", **v):
        return item("places", key, ["a", "b"], [(who, [ref])], 0.10, 0.15, v, [])["agreed"]

    for key, line, grade in (("villa-01", 2, "yes"), ("villa-02", 3, "yes"), ("villa-02", 2, "no"),
                             ("villa-02", 53, "no"), ("villa-02", 24, "no"), ("villa-04", 4, "no"),
                             ("villa-03", 5, "no"), ("palazzina-05", 63, "no")):
        if credit(key + FLOOR, ink + str(line)) != grade:
            raise SystemExit(f"wrong floor credit for {key} at ink.csv#{line}")
    if (credit("villa-01" + FLOOR, ink+"2", "antigravity") != "no"
            or credit("villa-02" + FLOOR, ink+"3", level=4.10) != "no"
            or credit("villa-02" + FLOOR, ink+"3", level=4.10, quantity="drawing zero") != "yes"
            or credit("villa-02" + FLOOR, ink+"3", level=4.11, quantity="drawing zero") != "no"
            or credit("comandante-16" + FLOOR, SURVEY+"readings-02/colour-reading.md") != "no"
            or credit("villa-01", ink+"2") != "no"
            or credit("market", CURRENT+"places.csv#5", "antigravity") != "no"
            or credit("market", CURRENT+"../readings-03/places.csv#3") != "no"
            or credit("hotel", SURVEY+"codex-methods/roofs21.csv#10") != "no"
            or credit("palazzina-09", SURVEY+"eaves21-codex.csv#16") != "no"):
        raise SystemExit("wrong reader, height, source or roof received credit")
    for ref in (CURRENT+"floors.csv#6", CURRENT+"floors.csv#44", CURRENT+"prior-cloud.csv#2", floors+"3",
                CURRENT+"floor-limits-cloud.csv#3", CURRENT+"places-pixels.csv#32", gaps+"17", gaps+"19"):
        if any(credit(k, ref) != "no" for k in ("barracks", "barracks"+FLOOR, "villa-02"+FLOOR)):
            raise SystemExit(f"summary or search credited as measurement at {ref}")

    base = dict(assumed=True, search_by=["codex"], beyond_read_by=["codex"], beyond="No visible tie")
    position = dict(base, search_at=[gaps+"26"], beyond_to=3.0, beyond_turn=2.0, may_be_out=3.0, turn_may_be_out=2.0)

    def trial(key="rifugio", fit=(None, None), by=(), **change):
        v = {**position, **change}
        region, turn = place_bounds(v, *fit)
        return item("places", key, [], by, region, 0.5, v, [], turn)

    def search(row):
        return (row["agreed"], row["exact"], row["readers"]) == ("search only", "assumed", "") and row["researched"] == "search only"

    if not search(trial()) or not search(trial(by=[("builder", [])])):
        raise SystemExit("no recorded search for a site concealed in all views")
    for fault in (dict(assumed=1), dict(assumed=False), dict(search_at=[]), dict(search_at=[gaps+"19"]),
                  dict(search_at=[gaps+"26", gaps+"19"]), dict(key="market", search_at=[gaps+"2"]),
                  dict(search_by="codex"), dict(search_by=["builder"]), dict(beyond_read_by=["antigravity"]),
                  dict(beyond=" "), dict(beyond_to=2.99), dict(beyond_turn=1.99), dict(turn_may_be_out=None),
                  dict(may_be_out=float("nan")), dict(turn_may_be_out=False), dict(fit=(3.001, 2)),
                  dict(fit=(1, 2.001)), dict(by=[("codex", [])]), dict(single="one"), dict(read_at=[gaps+"26"])):
        r = trial(**fault)
        if r["agreed"] != "no" or r["exact"] != "no":
            raise SystemExit(f"bad assumed position accepted: {fault}")

    def level(key="barracks", **change):
        v = dict(base, search_at=[floors+"3"], beyond_to=0.79, may_be_out=0.79, quantity="waterside yard")
        data = {"level_" + k: val for k, val in v.items()}
        return floor_item(key, {**data, "level": 1.10, **change})

    if not search(level()) or not search(level("workers-11", level=2.05, level_quantity="type zero",
                                              level_may_be_out=0.90, level_beyond_to=0.90, level_search_at=[floors+"31"])):
        raise SystemExit("search for an assumed site level lost in the floor fields")
    for fault in (dict(level_assumed=False), dict(level=1.11), dict(level_quantity="finished floor"),
                  dict(level_inferred_at=[floors+"2"]), dict(level_inferred_at=[]), dict(level_quantity=None),
                  dict(level_may_be_out=0.50), dict(level_may_be_out=0.80), dict(level_beyond_to=0.78),
                  dict(level_search_by=["antigravity"]), dict(level_search_at=[gaps+"17"]), dict(level_search_at=[floors+"7"]),
                  dict(level_read_by=["codex"], level_read_at=[ink+"3"]), dict(level_beyond_turn=1.0),
                  dict(key="market", level=1.93, level_search_at=[floors+"2"], level_quantity="floor",
                       level_may_be_out=0.30, level_beyond_to=0.30)):
        r = level(**fault)
        if r["agreed"] != "no" or r["exact"] != "no":
            raise SystemExit(f"bad assumed site level accepted: {fault}")

    def guess(key="market", **change):
        v = dict(level=1.93, level_roots=["a", "b"], level_inferred_at=[floors+"2"], level_quantity="floor", level_may_be_out=0.30,
                 level_beyond="signed", level_beyond_to=0.30, level_beyond_read_by=["codex"])
        return floor_item(key, {**v, **change})

    if (guess()["agreed"], guess()["exact"], guess()["readers"]) != ("inferred", "conceded", ""):
        raise SystemExit("an inferred level that Codex signed was lost")
    for fault in (dict(level=1.94), dict(level_roots=[]), dict(level_roots=["a"], level_grade="A"), dict(level_quantity=None),
                  dict(level_single_read_by=["codex"]), dict(level_may_be_out=0.29), dict(level_beyond_to=0.31), dict(level_beyond_read_by=["builder"]), dict(level_beyond=" "),
                  dict(level_inferred_at=[floors+"3"]), dict(level_inferred_at=[]), dict(level_inferred_at=[floors+"2", floors+"2"]), dict(level_quantity="pavement"),
                  dict(level_assumed=True), dict(level_read_by=["codex"], level_read_at=[ink+"2"]), dict(key="church"),
                  dict(key="barracks", level=1.10, level_inferred_at=[floors+"3"], level_may_be_out=0.79, level_beyond_to=0.79, level_quantity="waterside yard")):
        r = guess(**fault)
        if r["agreed"] != "no" or r["exact"] != "no":
            raise SystemExit(f"bad inferred site level accepted: {fault}")

    for k, line, expected in (("palazzina-05", 16, "yes"), ("palazzina-05", 17, "no"), ("palazzina-06", 16, "no"),
                              ("workers-11", 40, "yes"), ("workers-14", 54, "no"), ("hospital", 12, "no")):
        if credit(k, SURVEY + "eaves21-codex.csv#" + str(line)) != expected:
            raise SystemExit(f"wrong eave credit at {line}")
    ref = SURVEY + "eaves21-codex.csv#40"
    record = row_at(ref, "eaves21-codex.csv")
    for fault in (dict(name="workers-11 invalid"), dict(x1=""), dict(y2="nan"), dict(x3="inf"), dict(y1="can't tell")):
        if roof_witness("workers-11", ref, {**record, **fault}):
            raise SystemExit(f"invalid roof corner accepted: {fault}")
    gazette = CURRENT + "warehouse-gnss.csv#2"
    if (credit("warehouse-25", gazette, "state surveyors") != "yes" or credit("warehouse-25", gazette) != "no"
            or credit("barracks", gazette, "state surveyors") != "no"):
        raise SystemExit("wrong credit for a State survey")
    command = dict(level=7.10, level_quantity="trial terrace", level_search_at=[CURRENT+"commander-level.csv#2"],
                   level_may_be_out=2.65, level_beyond_to=2.65)
    if not search(level("comandante-16", **command)) or search(level("barracks", **command)):
        raise SystemExit("the terrace assumption is specific to the commander's house")
    record = row_at(floors+"3", "readings-03/floor-comparison-cloud.csv")
    test = dict(level=1.10, quantity="waterside yard", beyond_to=0.79)
    if not signed_level(record, "barracks", test, 0.79, ("assumed",)):
        raise SystemExit("valid signed level lost")
    for fault in (dict(decision="refuse"), dict(reason=" "), dict(signed_m="nan"), dict(reference_m=""), dict(quantity="")):
        if signed_level({**record, **fault}, "barracks", test, 0.79, ("assumed",)):
            raise SystemExit(f"invalid level signature accepted: {fault}")


def refused(layer):
    """What keeps this layer from its seal, item by item. canon.py asks."""
    prove()
    return [f"{r['item']}: not {', not '.join(a for a in ASKS if r[a] == 'no')}" for r in sheet() if r["layer"] == layer and any(r[a] == "no" for a in ASKS)]


def main(args):
    canon.prove()
    prove()
    rows = sheet()
    for layer in MOST:
        mine = [r for r in rows if r["layer"] == layer]
        yes = {a: sum(r[a] == "yes" for r in mine) for a in ASKS}
        done = sum(all(r[a] != "no" for a in ASKS) for r in mine)
        print(f"{layer:8s} {len(mine):3d} items   " + "   ".join(f"{a} {yes[a]}" for a in ASKS)
              + f"   one source {sum(r['researched'] == 'one source' for r in mine)}   search only {sum(r['agreed'] == 'search only' for r in mine)}"
              + f"   inferred {sum(r['agreed'] == 'inferred' for r in mine)}   conceded {sum(r['exact'] == 'conceded' for r in mine)}"
              + f"   assumed {sum(r['exact'] == 'assumed' for r in mine)}   ACCEPTED {done}")
    if "write" in args:
        with open(OUT, "w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
