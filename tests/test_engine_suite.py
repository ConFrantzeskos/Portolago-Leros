"""Comprehensive pytest suite (with planted-fault mutation tests) for all 8 Portolago engine gaps."""
from __future__ import annotations

import json
import os
import signal
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest
import trimesh
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pipeline/vision"))
sys.path.insert(0, str(ROOT / "pipeline/atlas"))

from pipeline.engine import coordination, gis, gpu_queue, mesh_audit, photogrammetry, scene_graph  # noqa: E402
from research import index as research_index  # noqa: E402
from scripts import check_repo  # noqa: E402


# ---------------------------------------------------------------------------
# Gap 1: Photogrammetry (distortion, RANSAC, covariance, leverage, triangulation)
# ---------------------------------------------------------------------------

def test_gap1_projection_matches_bench_exactly():
    import bench

    cams = bench.cameras()
    cam = next(iter(cams.values()))
    pts = np.array([[2550.0, -3950.0, 5.0], [2600.0, -3900.0, 12.0], [2500.0, -4000.0, 2.0]])
    a = bench.seen(cam, pts)
    b = photogrammetry.project_points(cam, pts)
    assert np.allclose(a, b, atol=1e-9)


def test_radial_inverse_on_far_corner_and_stretched_print():
    # O0693, school-30 lens trial. The old iteration misses x by 119 px at (9, 1482).
    cam = dict(east=2947.30475, north=-4021.62023, height=27.96565, azimuth=329.79707,
               down=19.98392, roll=-0.81366, focal=1152.98365, centre=[999.5, 749.0],
               k1=-0.25075, k2=0.54031)
    for stretch in (1.0, 0.86):
        cam["stretch"] = stretch
        for pixel in ((9, 1482), (41, 1448), (1999, 1498), (999.5, 749)):
            hit = photogrammetry.ray_to_z(cam, *pixel, 0.8)
            back = photogrammetry.project_points(cam, [[hit["east"], hit["north"], 0.8]])[0]
            np.testing.assert_allclose(back, pixel, atol=1e-7, rtol=0)


def test_radial_inverse_stays_on_the_central_branch():
    # r(1-r²) reaches its first maximum below 0.39. A second root also gives 0.192.
    cam = dict(focal=1000.0, centre=[0, 0], k1=-1.0)
    assert photogrammetry.undistort_pixel(cam, 192, 0) == pytest.approx((0.2, 0.0))
    with pytest.raises(ValueError, match="radial"):
        photogrammetry.undistort_pixel(cam, 400, 0)
    # With a positive fourth order term a second rising branch must also be excluded.
    with pytest.raises(ValueError, match="radial"):
        photogrammetry.undistort_pixel(dict(cam, k2=0.1), 500, 0)


def test_gap1_planted_radial_distortion_recovery_and_leverage():
    true_cam = {
        "east": 2500.0,
        "north": -4050.0,
        "height": 18.0,
        "azimuth": 15.0,
        "down": 10.0,
        "roll": 0.5,
        "focal": 1400.0,
        "centre": [960.0, 540.0],
        "k1": -0.18,
        "k2": 0.04,
        "size": [1920, 1080],
    }
    rng = np.random.default_rng(42)
    world = np.column_stack([
        rng.uniform(2460.0, 2590.0, 16),
        rng.uniform(-3980.0, -3880.0, 16),
        rng.uniform(0.5, 16.0, 16),
    ])
    pixels = photogrammetry.project_points(true_cam, world)

    spec = {
        "picture": [1920, 1080],
        "start": {
            "east": 2504.0,
            "north": -4054.0,
            "height": 19.0,
            "azimuth": 13.0,
            "down": 11.0,
            "roll": 0.0,
            "focal": 1350.0,
        },
        "ties": [
            {"at": [float(p[0]), float(p[1])], "is": [float(w[0]), float(w[1]), float(w[2])], "what": f"p{i}", "held": i >= 12}
            for i, (w, p) in enumerate(zip(world, pixels))
        ],
    }

    pinhole = photogrammetry.fit_camera(spec, distortion=False, compute_leverage=False)
    distorted = photogrammetry.fit_camera(spec, distortion=True, compute_leverage=True)

    assert pinhole["fit_rms_px"] > 1.5
    assert distorted["fit_rms_px"] < 0.05
    assert distorted["held_rms_px"] is not None and distorted["held_rms_px"] < 0.05
    assert abs(distorted["camera"]["k1"] - (-0.18)) < 0.01
    assert abs(distorted["camera"]["east"] - 2500.0) < 0.1
    assert "east" in distorted["sigma"] and distorted["sigma"]["east"] is not None


def test_gap1_ransac_blunder_and_triangulation_and_sim3():
    cam1 = {
        "east": 2500.0, "north": -4050.0, "height": 15.0,
        "azimuth": 20.0, "down": 8.0, "roll": 0.0,
        "focal": 1800.0, "centre": [800.0, 600.0], "k1": -0.05, "k2": 0.0,
    }
    cam2 = {
        "east": 2620.0, "north": -4020.0, "height": 16.0,
        "azimuth": -35.0, "down": 9.0, "roll": 0.0,
        "focal": 1800.0, "centre": [800.0, 600.0], "k1": 0.0, "k2": 0.0,
    }
    pt_true = np.array([2540.0, -3940.0, 4.5])
    uv1 = photogrammetry.project_points(cam1, pt_true)[0]
    uv2 = photogrammetry.project_points(cam2, pt_true)[0]

    hit = photogrammetry.ray_to_z(cam1, float(uv1[0]), float(uv1[1]), 4.5)
    assert np.hypot(hit["east"] - pt_true[0], hit["north"] - pt_true[1]) < 1e-3

    tri = photogrammetry.triangulate_point([(cam1, float(uv1[0]), float(uv1[1])), (cam2, float(uv2[0]), float(uv2[1]))])
    assert np.linalg.norm([tri["east"] - pt_true[0], tri["north"] - pt_true[1], tri["height"] - pt_true[2]]) < 1e-3
    assert tri["max_ray_angle_deg"] > 20.0

    # Planted RANSAC blunder
    rng = np.random.default_rng(7)
    wpts = np.column_stack([rng.uniform(2510, 2590, 12), rng.uniform(-3980, -3900, 12), rng.uniform(1, 14, 12)])
    cam_pin = {**cam1, "k1": 0.0}
    ipts = photogrammetry.project_points(cam_pin, wpts)
    ipts[0] += np.array([65.0, -50.0])  # gross blunder
    scr = photogrammetry.ransac_screen(wpts, ipts, 1800.0, (800.0, 600.0), reproj_threshold=5.0)
    assert 0 in scr["outliers"]

    # Umeyama Sim(3) recovery
    theta = np.radians(27.0)
    R_true = np.array([[np.cos(theta), -np.sin(theta), 0], [np.sin(theta), np.cos(theta), 0], [0, 0, 1]])
    dst = 2.5 * (wpts @ R_true.T) + np.array([10.0, -20.0, 5.0])
    al = photogrammetry.align_sim3(wpts, dst)
    assert abs(al["scale"] - 2.5) < 1e-6
    assert al["rms_m"] < 1e-6


# ---------------------------------------------------------------------------
# Gap 2: Deterministic 3D Mesh, Ground-Contact & Thin-Wall Linter
# ---------------------------------------------------------------------------

def test_gap2_mesh_audit_catches_floating_and_thin_sheet():
    flat_ground = lambda e, n: np.full_like(np.asarray(e, dtype=float), 1.0)

    seated = trimesh.creation.box(extents=[4.0, 4.0, 3.0])
    seated.apply_translation([2550.0, -3950.0, 2.5])  # bottom Z = 1.00 m
    r_ok = mesh_audit.audit_trimesh(seated, ground_fn=flat_ground)
    assert r_ok["ground_contact"]["floating"] is False
    assert r_ok["faults"] == []

    floating = trimesh.creation.box(extents=[4.0, 4.0, 3.0])
    floating.apply_translation([2550.0, -3950.0, 2.65])  # bottom Z = 1.15 m (+0.15 m gap)
    r_bad = mesh_audit.audit_trimesh(floating, ground_fn=flat_ground)
    assert r_bad["ground_contact"]["floating"] is True
    assert abs(r_bad["ground_contact"]["max_gap_m"] - 0.15) < 1e-4

    # Paper-thin one-sided wall sheet (UE 5.8+ ray leak risk)
    thin = trimesh.Trimesh(
        vertices=[[0, 0, 0], [5, 0, 0], [5, 0, 3], [0, 0, 3]],
        faces=[[0, 1, 2], [0, 2, 3]],
    )
    r_thin = mesh_audit.audit_trimesh(thin)
    assert r_thin["thin_sheet"] is True
    assert any("one-sided" in f for f in r_thin["faults"])

    # Ground is known by its whole name, never by a word in it
    for name in ("Town ground", "Street • carriageway", "Pavement", "Terrain display 3", "Street • footpath.001"):
        assert mesh_audit.GROUND_RE.match(name), name
    for name in ("3 • South • street  /  shaft core.001", "villa-01 • garden wall", "Street lamp", "Balcony, broad", "Naval quay • wall"):
        assert not mesh_audit.GROUND_RE.match(name), name

    strays = mesh_audit.stray_report()
    assert strays["total_strays"] >= 0 and isinstance(strays["by_file"], dict)


# ---------------------------------------------------------------------------
# Gap 3: Modular Scene Graph & OpenUSD Stage
# ---------------------------------------------------------------------------

def test_gap3_scene_graph_resolution_and_usda(tmp_path: Path):
    assert scene_graph.resolve_module_name("customs") == "customs"
    assert scene_graph.resolve_module_name("villa-03") == "villas"
    assert scene_graph.resolve_module_name("palazzina-05") == "palazzine"

    # What a building imports further down counts too
    names = {p.name for p in scene_graph.sources("regina")}
    assert {"regina.py", "hospital.py", "customs.py", "kit.py", "arredi.py"} <= names

    fp1 = scene_graph.asset_fingerprint("customs")
    fp2 = scene_graph.asset_fingerprint("customs")
    assert fp1["hash"] == fp2["hash"] and len(fp1["hash"]) == 16

    manifest = {
        "canon_version": fp1["canon_version"],
        "assets": {"customs": {**fp1, "usd_rel": "assets/customs.usd"}},
    }
    stage = scene_graph.write_usd_root_stage(tmp_path, manifest)
    text = stage.read_text(encoding="utf-8")
    assert text.startswith("#usda 1.0")
    assert 'upAxis = "Z"' in text
    assert "@./assets/customs.usd@" in text


# ---------------------------------------------------------------------------
# Gap 4: CI / Repo Integrity, Privacy & Media Guard
# ---------------------------------------------------------------------------

def test_gap4_repo_integrity_and_privacy_guards(tmp_path: Path, monkeypatch):
    assert check_repo.check_csvs() == []
    assert check_repo.check_structured_configs() == []
    assert check_repo.check_privacy_and_paths() == []
    assert check_repo.check_media() == []
    # Whole words only: an invented name that also hides inside an Italian word. The real list is never in this repository.
    words = tmp_path / "words.txt"
    words.write_text("# invented\nLusiva\n", encoding="utf-8")
    pattern = check_repo.private_words_re(words)
    assert pattern.search("esclusivamente") is None and pattern.search("Signora LUSIVA") is not None
    assert check_repo.private_words_re(tmp_path / "absent.txt") is None
    leak = tmp_path / "leak.md"
    leak.write_text("one\ntwo Lusiva\n", encoding="utf-8")
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    monkeypatch.setattr(check_repo, "tracked_files", lambda: [leak])
    monkeypatch.setattr(check_repo, "private_words_re", lambda: pattern)
    assert check_repo.check_privacy_and_paths() == ["PRIVATE WORD in leak.md, line 2"]  # where, and never what
    assert check_repo.FORBIDDEN_IMAGE_NAME_RE.search("film/site/IMG_4021.jpg") is not None


@pytest.fixture
def isolated_git(tmp_path: Path, monkeypatch):
    for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)


def test_private_index_entries_stop_before_content_checks(tmp_path: Path, isolated_git, monkeypatch, capsys):
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    (tmp_path / ".gitignore").write_text("work/\nprivate/\n")
    paths = ["work/local-probe.bin", "nested/private/hidden.txt", "elsewhere/PRIVATE-WORDS.TXT"]
    for rel in paths:
        path = tmp_path / rel
        path.parent.mkdir(parents=True)
        path.write_text("test marker")
    assert check_repo.check_private_index() == 0
    subprocess.run(["git", "add", "-f", "--", *paths], cwd=tmp_path, check=True)
    # A deleted working copy may still be staged for publication.
    (tmp_path / paths[0]).unlink()
    assert check_repo.check_private_index() == 3
    monkeypatch.setattr(check_repo, "check_csvs", lambda: pytest.fail("read before privacy check"))
    assert check_repo.main(["--strict-media"]) == 1
    messages = capsys.readouterr()
    assert "3 private" in messages.err
    assert all(rel not in messages.err + messages.out for rel in [*paths, "test marker"])


def test_make_hook_preserves_a_custom_guard(tmp_path: Path, isolated_git):
    cmd = ["make", "-f", str(ROOT / "Makefile"), "hook"]
    subprocess.run(cmd, cwd=tmp_path, check=True)
    hook = tmp_path / ".git/hooks/pre-push"
    assert hook.stat().st_mode & 0o111
    subprocess.run(cmd, cwd=tmp_path, check=True)
    custom = hook.read_text() + "echo extra-check\n"
    hook.write_text(custom)
    assert subprocess.run(cmd, cwd=tmp_path, check=False).returncode != 0
    assert hook.read_text() == custom


# ---------------------------------------------------------------------------
# Gap 5: Coordination Board & Lossless Log Rotation Planner
# ---------------------------------------------------------------------------

def test_gap5_coordination_board_and_rotation_plan(tmp_path: Path):
    board = coordination.build_board()
    assert "remotes" in board and "shells" in board and "logs" in board
    assert "cinema" in board["shells"]

    log, old = tmp_path / "log.md", tmp_path / "log-1.md"
    text = "# Log\n\nWhat it is.\n\n" + "".join(f"## Entry {n}\n\nWords {n}, è ή.\n\n" for n in range(40, 0, -1))
    log.write_text(text, encoding="utf-8")
    plan = coordination.plan_log_rotation(log, keep_last=20)
    assert plan["needs_rotation"] is True and plan["hot_after_kb"] < plan["current_kb"]
    assert log.read_text(encoding="utf-8") == text  # a plan changes nothing
    assert coordination.rotate_log(log, old, keep_last=20)["moved"] == 20
    head = log.read_text(encoding="utf-8").split("\n\n---\n")[0]
    tail = old.read_text(encoding="utf-8").split("](log.md).\n\n", 1)[1]
    assert head + "\n\n" + tail == text
    with pytest.raises(FileExistsError):
        coordination.rotate_log(log, old, keep_last=5)

    # A name that is nowhere is not proof of anything.
    assert coordination.verify_blind_order("README.md", "no/such/verdict.md")["mine_first"] is None


# ---------------------------------------------------------------------------
# Gap 6: Compiled SQLite + FTS5 Research Engine & Perceptual dHash
# ---------------------------------------------------------------------------

def test_gap6_research_fts5_and_dhash_duplicates(tmp_path: Path):
    db = tmp_path / "research.db"
    stats = research_index.build_index(db)
    assert stats["catalogue_rows"] >= 1700
    assert stats["build_seconds"] < 5.0

    res = research_index.query_index("town hall", db_path=db, kind="photograph", limit=10)
    assert res["elapsed_ms"] < 200.0
    assert len(res["catalogue_hits"]) >= 1

    # An apostrophe, a slash and a hyphen are part of our words
    for q in ("dell'albergo", "O0616/X0016", "sea-wall", "town OR hall", "alberg*"):
        research_index.query_index(q, db_path=db)
    # An index older than its sources is built again before it answers
    assert not research_index.stale(db)
    os.utime(db, (1, 1))
    assert research_index.stale(db)

    # Perceptual duplicate test: original vs resized/re-saved JPEG vs completely different image
    img_dir = tmp_path / "prints"
    img_dir.mkdir()
    base = Image.new("RGB", (256, 256), (30, 40, 50))
    draw = ImageDraw.Draw(base)
    draw.rectangle([20, 40, 220, 120], fill=(230, 220, 200))
    draw.polygon([(128, 130), (240, 240), (16, 240)], fill=(120, 180, 90))
    base.save(img_dir / "orig.png")
    base.resize((128, 128)).save(img_dir / "copy_small.jpg", quality=75)

    other = Image.new("RGB", (256, 256), (240, 240, 240))
    od = ImageDraw.Draw(other)
    for x in range(0, 256, 32):
        od.line([(x, 0), (255 - x, 255)], fill=(10, 10, 10), width=6)
    other.save(img_dir / "different.png")

    dups = research_index.find_near_duplicates(img_dir, max_dist=6)
    found = {(p["a"], p["b"]) for p in dups["pairs"]}
    assert ("copy_small.jpg", "orig.png") in found
    assert all("different.png" not in pair for pair in found)


# ---------------------------------------------------------------------------
# Gap 7: pyproj Geodetic Spine & OGC GeoPackage Export
# ---------------------------------------------------------------------------

def test_gap7_gis_accuracy_and_geopackage(tmp_path: Path):
    import grid as atlas_grid

    # Verify < 1 mm agreement with pipeline/atlas/grid.py Transverse Mercator
    lon_t, lat_t = 26.8515, 37.1318
    e_old, n_old = atlas_grid.utm(lon_t, lat_t)
    e_new, n_new = gis.wgs84_to_local(lon_t, lat_t)
    assert np.hypot(e_old - e_new, n_old - n_new) < 0.001

    # Exact round-trip local -> WGS84 -> local (< 1 micron)
    lon2, lat2 = gis.local_to_wgs84(2550.0, -3950.0)
    ew, nw = gis.wgs84_to_local(lon2, lat2)
    assert np.hypot(ew - 2550.0, nw - (-3950.0)) < 1e-6

    # Helmert 3-param datum round-trip local -> GGRS87 (EPSG:2100) -> local (< 5 mm)
    gx, gy = gis.local_to_ggrs87(2550.0, -3950.0)
    e2, n2 = gis.ggrs87_to_local(gx, gy)
    assert np.hypot(e2 - 2550.0, n2 - (-3950.0)) < 0.005

    # Export OGC GeoPackage + GeoJSON and inspect tables
    gpkg = tmp_path / "canon.gpkg"
    gj = tmp_path / "canon.geojson"
    res = gis.export_canon_gis(gpkg, gj)
    assert res["counts"]["layer4_places"] >= 35
    assert res["counts"]["cameras"] >= 20

    con = sqlite3.connect(str(gpkg))
    tables = {r[0] for r in con.execute("SELECT table_name FROM gpkg_contents").fetchall()}
    con.close()
    assert {"layer1_levels", "layer2_edge", "layer3_streets", "layer4_places", "cameras"}.issubset(tables)
    gj_data = json.loads(gj.read_text(encoding="utf-8"))
    assert gj_data["type"] == "FeatureCollection" and len(gj_data["features"]) > 150


# ---------------------------------------------------------------------------
# Gap 8: OS flock GPU Mutual-Exclusion Queue & LPT Shard Planner
# ---------------------------------------------------------------------------

def test_gap8_flock_gpu_exclusion_and_sharding(tmp_path: Path, monkeypatch):
    lock_file = tmp_path / "gpu.lock"
    assert gpu_queue.lock_status(lock_file)["locked"] is False

    # Spawn child process that holds flock for 0.6s, verify contention + auto-release
    holder_code = (
        "import sys, time; sys.path.insert(0, %r); "
        "from pipeline.engine.gpu_queue import GpuLock\n"
        "with GpuLock(%r, owner='blender', job='test'):\n"
        "    print('LOCKED', flush=True)\n"
        "    time.sleep(0.6)\n"
    ) % (str(ROOT), str(lock_file))
    proc = subprocess.Popen([sys.executable, "-c", holder_code], stdout=subprocess.PIPE, text=True)
    try:
        assert proc.stdout is not None and proc.stdout.readline().strip() == "LOCKED"
        st = gpu_queue.lock_status(lock_file)
        assert st["locked"] is True and st["holder"]["owner"] == "blender"
        with pytest.raises(TimeoutError):
            with gpu_queue.GpuLock(lock_file, owner="unreal", timeout_s=0.15, poll_s=0.03):
                pass
    finally:
        proc.wait(timeout=5)

    # After child exits, OS kernel releases lock immediately
    assert gpu_queue.lock_status(lock_file)["locked"] is False

    # The wrapper is killed and the drawing goes on: the chip is still taken
    wrap = subprocess.Popen([sys.executable, str(ROOT / "pipeline/engine/gpu_queue.py"), "run", "--lock", str(lock_file), "--", sys.executable, "-c", "print('ON', flush=True); import time; time.sleep(1.5)"], stdout=subprocess.PIPE, text=True)
    assert wrap.stdout is not None and wrap.stdout.readline().strip() == "ON"
    wrap.send_signal(signal.SIGKILL)
    wrap.wait(timeout=5)
    assert gpu_queue.lock_status(lock_file)["locked"] is True
    time.sleep(2.0)
    assert gpu_queue.lock_status(lock_file)["locked"] is False

    # Two clones beside the Unreal project share one lock; under `run` a picture doesn't wait for itself
    monkeypatch.delenv("PORTOLAGO_GPU_LOCK", raising=False)
    assert gpu_queue.default_lock(tmp_path / "codex") == tmp_path / "codex/work/gpu.lock"
    (tmp_path / "PortolagoUE").mkdir()
    (tmp_path / "PortolagoUE/PortolagoUE.uproject").write_text("{}", encoding="utf-8")
    for clone in ("repo", "codex"):
        monkeypatch.setattr(gpu_queue, "ROOT", tmp_path / clone)
        assert gpu_queue.shared_lock() == tmp_path / "work/gpu.lock"
    with gpu_queue.turn("blender"):
        assert gpu_queue.lock_status(tmp_path / "work/gpu.lock")["locked"] is True
        monkeypatch.setenv("PORTOLAGO_GPU_HELD", "1")
        with gpu_queue.turn("blender"):
            pass

    # LPT shard balance & resume-skip
    items = [
        {"name": "walk-long", "weight": 100},
        {"name": "walk-med-a", "weight": 60},
        {"name": "walk-med-b", "weight": 50},
        {"name": "walk-short", "weight": 40},
        {"name": "already-done", "weight": 90},
    ]
    plan = gpu_queue.plan_shards(items, workers=2, completed={"already-done"})
    assert plan["skipped_completed"] == 1
    assert plan["pending_count"] == 4
    assert plan["makespan_weight"] == 140.0
