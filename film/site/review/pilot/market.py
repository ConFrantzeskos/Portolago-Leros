"""Make and test the camera part of the Mercato pilot. No editor and no draw.
Use the reel interpreter for --write or --check. Use Blender Python for --blender.
"""

from pathlib import Path
import contextlib
import hashlib
import io
import json
import math
import os
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
VISION = ROOT / "pipeline/vision"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(VISION))
os.environ.setdefault("NUMBA_DISABLE_JIT", "1")
import canon  # noqa: E402
import moves  # noqa: E402
from walk import check  # noqa: E402

NAME = "market-3-ring"
FILE = HERE / "shot.json"
SIZE = (1920, 1080)
N = 240
FRAMES = (0, 119, 120, 239)
MODEL = np.array(moves.MARKET, float)
ORIGIN = MODEL[:3, 3].copy()
MIRROR = np.array([1.0, -1.0, 1.0])
# Centre lines from market-shell.py, town of 26 December, relative to ring.
# Place small isolated markers on these axes with geometry hidden.
WITNESSES = {
    "axis 04 high": (7.8648, 5.3936, 4.60),
    "axis 05 low": (9.3122, 1.9092, 0.30),
    "axis 06 high": (9.3556, -1.8714, 4.60),
    "axis 07 low": (7.9629, -5.2811, 0.30),
    "near test": (-5.0, 0.0, 2.60),
}


def source():
    with contextlib.redirect_stdout(io.StringIO()):
        s = moves.table({})[NAME]
    if s["seconds"] != 10 or not s["level"] or s.get("times") or len(s["keys"]) != 7:
        raise ValueError("Review the source move before preparing another camera")
    return s


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def metres(local):
    return MODEL[:3, :3] @ local + ORIGIN


def cm(world):
    return np.round((np.asarray(world) - ORIGIN) * MIRROR * 100, 2).tolist()


def pose(frame, c):
    # reel.camera supplies right, up, back, eye, lens/36 and shift.
    front = -c[6:9] * MIRROR
    assert abs(front[2]) < 1e-9
    a = math.atan2(front[1], front[0])
    return dict(
        picture=frame,
        place=cm(c[9:12]),
        pitch=0.0,
        yaw=round(math.degrees(a), 4),
        roll=0.0,
        turn=[0.0, 0.0, round(math.sin(a / 2), 7), round(math.cos(a / 2), 7)],
        lens_mm=round(36 * c[12], 3),
        picture_moved_up_mm=round(36 * c[13], 4),
    )


def time(f):
    return 10.0 * f / (N - 1)


def base():
    # The 17.1 degree shot sheet must follow the measured building.
    market = canon.settled("market")
    grid = [*market["grid"], market["level"]]
    frame = moves.frame(*grid, market["turn"])
    sheet = moves.frame(grid[0] - 0.0265, grid[1] + 0.0369, grid[2] - 0.3163, 17.1)
    if not (
        np.allclose(MODEL, frame, rtol=0, atol=1.0e-8)
        and np.allclose(source()["matrix"], sheet, rtol=0, atol=1.0e-8)
    ):
        raise ValueError("Review the market origin and camera sheet together")
    return dict(
        version=canon.version(),
        shell_passed=False,
        move_hash=digest(source()),
        model_matrix=MODEL.tolist(),
        camera_matrix=source()["matrix"],
        grid=grid,
        turn=market["turn"],
        geometry="Current market grid with column axes measured on 26 December. Camera test only.",
    )


def pixels(c, xyz):
    import reel

    uv = np.array([reel.pixel(c, *SIZE, *pt) for pt in xyz])
    assert np.min(uv[:, 2]) > 0
    return uv[:, :2] + 0.5


def data():
    import reel

    s = source()
    assert reel.FPS == 24
    rows = []
    checks = []
    xyz = np.array([metres(v) for v in WITNESSES.values()])
    for f in range(N):
        c = reel.camera(s, time(f))
        rows.append(pose(f, c))
        if f in FRAMES:
            for name, pt, uv in zip(WITNESSES, xyz, pixels(c, xyz), strict=True):
                checks.append(
                    dict(
                        picture=f,
                        what=name,
                        place=cm(pt),
                        falls_on_pixel=np.round(uv, 1).tolist(),
                    )
                )
    return dict(
        shot=NAME,
        pictures=N,
        pictures_a_second=24,
        size=list(SIZE),
        film_width_mm=36.0,
        axes="UE X east, Y south, Z up in cm from market centre at local ground zero. Quaternion xyzw.",
        origin_ENU_m=ORIGIN.tolist(),
        sampling="Frame f samples 10*f/239 seconds. Playback is 24 fps.",
        base=base(),
        focus="Depth of field disabled",
        marker_radius_cm=1.5,
        camera=rows,
        check_the_camera=checks,
    )


def project(j, cam, places):
    x, y, d = check.seen(j, cam, places)
    if np.min(d) <= 0:
        raise ValueError("A marker is behind the eye")
    return np.column_stack((x, y))


def worst(uv, ref):
    differences = np.linalg.norm(uv - ref, axis=1)
    if not np.isfinite(differences).all():
        raise ValueError("Invalid projection")
    return float(np.max(differences))


def validate(j):
    from unreal_camera import preflight

    preflight(j, canon.version())
    if j["base"] != base() or j["origin_ENU_m"] != ORIGIN.tolist():
        raise ValueError(
            "Base, move or origin changed. Prepare a matched camera before use."
        )
    assert (
        j["shot"],
        j["pictures"],
        j["pictures_a_second"],
        j["size"],
        j["film_width_mm"],
    ) == (NAME, N, 24, list(SIZE), 36)
    assert len(j["camera"]) == N
    assert [c["picture"] for c in j["camera"]] == list(range(N))
    assert [(w["picture"], w["what"]) for w in j["check_the_camera"]] == [
        (f, n) for f in FRAMES for n in WITNESSES
    ]
    for c in j["camera"]:
        if abs(np.linalg.norm(c["turn"]) - 1) > 1e-6 or c["lens_mm"] != 24:
            raise ValueError("Unexpected orientation or lens")
    for w in j["check_the_camera"]:
        assert w["place"] == cm(metres(WITNESSES[w["what"]]))
        q = project(j, j["camera"][w["picture"]], np.array([w["place"]]))
        assert worst(q, np.array([w["falls_on_pixel"]])) < 0.15


def replay(j):
    import reel

    validate(j)
    s = source()
    xyz = np.array([metres(p) for p in WITNESSES.values()])
    places = np.array([cm(p) for p in xyz])
    errors = []
    static = []
    sep = []
    for f, cam in enumerate(j["camera"]):
        c = reel.camera(s, time(f))
        q = project(j, cam, places)
        ref = pixels(c, xyz)
        errors.append(worst(q, ref))
        static.append(
            worst(
                project(
                    j,
                    dict(
                        cam, picture_moved_up_mm=j["camera"][0]["picture_moved_up_mm"]
                    ),
                    places,
                ),
                ref,
            )
        )
        assert (q > 25).all() and (q < np.array(SIZE) - 25).all()
        sep.extend(
            float(np.linalg.norm(q[b] - q[a])) for a in range(len(q)) for b in range(a)
        )
        if f in FRAMES:
            checks = [w for w in j["check_the_camera"] if w["picture"] == f]
            for row, pt in zip(checks, ref, strict=True):
                assert np.allclose(row["falls_on_pixel"], pt, atol=0.051, rtol=0)
            missing = worst(project(j, dict(cam, picture_moved_up_mm=0.0), places), ref)
            late = worst(pixels(reel.camera(s, f / 24.0), xyz), ref)
            mirror = worst(project(j, cam, places * MIRROR), ref)
            print(
                f,
                "max px, no shift, f/24, wrong Y",
                np.round([errors[-1], missing, late, mirror], 4),
            )
            assert missing > 8 and mirror > 100
            if f >= 120:
                assert late > 2
    assert max(errors) < 0.1 and min(sep) > 50
    print(
        "All 240 x 5 max px, static shift max px, nearest markers px",
        np.round([max(errors), max(static), min(sep)], 5),
    )
    # A changed frame, stale base and displaced reference mark must each fail.
    import copy

    for what in ("frame", "base", "witness", "nonfinite"):
        wrong = copy.deepcopy(j)
        if what == "frame":
            wrong["camera"][120]["place"][0] += 50
        elif what == "nonfinite":
            wrong["camera"][57]["place"][0] = float("nan")
        elif what == "base":
            wrong["base"]["version"] = "wrong"
        else:
            wrong["check_the_camera"][0]["falls_on_pixel"][1] += 4
        try:
            validate(wrong)
        except (ValueError, AssertionError):
            pass
        else:
            raise AssertionError("Missed planted " + what)
    print(
        "Rejected altered camera, invalid coordinate, stale base and 4 px witness slip"
    )
    print("Version", j["base"]["version"], "origin", j["origin_ENU_m"])


def serialize(j):
    # Leave each camera key on its own line for review.
    s = json.dumps(
        {k: v for k, v in j.items() if k not in ("camera", "check_the_camera")},
        indent=2,
    )[:-2]
    for k in ("camera", "check_the_camera"):
        s += (
            ',\n  "'
            + k
            + '": [\n    '
            + ",\n    ".join(json.dumps(row) for row in j[k])
            + "\n  ]"
        )
    return s + "\n}\n"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks need Python assertions enabled")
    if sys.argv[-1] == "--write":
        text = serialize(data())
        replay(json.loads(text))
        FILE.write_text(text)
    elif sys.argv[-1] == "--check":
        replay(json.loads(FILE.read_text()))
        assert FILE.read_text() == serialize(data())
    elif sys.argv[-1] == "--blender":
        from blender_check import verify

        j = json.loads(FILE.read_text())
        validate(j)
        verify(j, source(), WITNESSES, metres, project, worst)
    else:
        raise SystemExit("Choose --write, --check or --blender")
