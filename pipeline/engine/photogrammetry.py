#!/usr/bin/env python3
"""Library-backed photogrammetry, lens-distortion resection, covariance, and triangulation engine.

Drop-in companion to pipeline/vision/bench.py using the exact same camera dictionary
convention (east, north, height, azimuth, down, roll, focal, centre, stretch) plus
optional Brown-Conrady radial distortion (k1, k2) and full statistical diagnostics:

  - EXIF focal-length prior extraction (Pillow EXIF tags)
  - OpenCV solvePnPRansac blunder screening: it names suspects and drops none. A tie goes only when somebody has looked at the print again
  - Brown-Conrady radial lens distortion (k1, k2)
  - Jacobian parameter covariance (+/- 1 sigma pose & focal uncertainties)
  - Per-tie leave-one-out leverage diagnostics (flags single ties shifting camera > 1 m)
  - OpenCV cornerSubPix sub-pixel tie refinement on prints
  - Ray-to-Z intersection, with what an error in reading the pixel does on the ground (the camera's own error comes on top)
  - Multi-view 3D triangulation and Sim(3) Umeyama point-cloud alignment (for COLMAP)

CLI:
    python pipeline/engine/photogrammetry.py fit <ties.json> [--distortion] [--out cam.json]
    python pipeline/engine/photogrammetry.py exif <image>
    python pipeline/engine/photogrammetry.py ray <camera> <x> <y> <z>
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import ExifTags, Image
from scipy.optimize import brentq, least_squares

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

KEYS = ("east", "north", "height", "azimuth", "down", "roll", "focal")
ROOT = Path(__file__).resolve().parents[2]
CAMERAS_PATH = ROOT / "pipeline/vision/canon/cameras.json"


def camera_basis(cam: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return unit (right, up, forward) vectors in Portolago (E, N, Z) world coordinates."""
    a = np.radians(cam["azimuth"])
    d = np.radians(cam["down"])
    r = np.radians(cam["roll"])
    forward = np.array([np.sin(a) * np.cos(d), np.cos(a) * np.cos(d), -np.sin(d)], dtype=float)
    right = np.cross(forward, [0.0, 0.0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    right, up = right * np.cos(r) + up * np.sin(r), up * np.cos(r) - right * np.sin(r)
    return right, up, forward


def project_points(cam: dict[str, Any], points: np.ndarray) -> np.ndarray:
    """Project 3D Portolago (E, N, Z) points to pixel (x, y) with optional k1/k2 radial distortion.

    Reduces identically to pipeline/vision/bench.py:seen() when k1 == 0 and k2 == 0.
    """
    pts = np.atleast_2d(np.asarray(points, dtype=float))
    right, up, forward = camera_basis(cam)
    origin = np.array([cam["east"], cam["north"], cam["height"]], dtype=float)
    q = pts - origin
    z = q @ forward
    xn = (q @ right) / z
    yn = -(q @ up) / z  # image y points downward

    k1 = float(cam.get("k1", 0.0))
    k2 = float(cam.get("k2", 0.0))
    if k1 != 0.0 or k2 != 0.0:
        r2 = xn * xn + yn * yn
        radial = 1.0 + k1 * r2 + k2 * r2 * r2
        xn = xn * radial
        yn = yn * radial

    cx, cy = cam["centre"]
    f = float(cam["focal"])
    stretch = float(cam.get("stretch", 1.0))
    return np.column_stack([cx + f * xn, cy + stretch * f * yn])


def undistort_pixel(cam: dict[str, Any], x: float, y: float) -> tuple[float, float]:
    """Invert the radial map on the increasing branch connected to the optical centre."""
    cx, cy = cam["centre"]
    f = float(cam["focal"])
    stretch = float(cam.get("stretch", 1.0))
    xd = (x - cx) / f
    yd = (y - cy) / (stretch * f)
    k1 = float(cam.get("k1", 0.0))
    k2 = float(cam.get("k2", 0.0))
    if k1 == 0.0 and k2 == 0.0:
        return xd, yd
    rd = math.hypot(xd, yd)
    if rd == 0.0:
        return 0.0, 0.0
    if not all(map(math.isfinite, (rd, k1, k2))):
        raise ValueError("Non-finite radial lens data")

    def residual(r: float) -> float:
        r2 = r * r
        return r * (1.0 + r2 * (k1 + k2 * r2)) - rd

    # The old fixed-point iteration can oscillate at the corners even for a
    # monotone lens. Bracket the inverse, stopping at the first fold if any.
    # df/dr = 0 gives u² + 3 k1 u + 5 k2 = 0 for u = 1/r².
    b = 3.0 * k1
    disc = b * b - 20.0 * k2
    if disc > 0 and (b < 0 or k2 < 0):
        root = math.sqrt(disc)
        u = (root - b) / 2 if b < 0 else -10.0 * k2 / (root + b)
        upper = 1.0 / math.sqrt(u)
        if residual(upper) < 0:
            raise ValueError("Pixel outside the invertible radial lens range")
    else:
        upper = rd
        while residual(upper) < 0:
            upper *= 2
    scale = brentq(residual, 0.0, upper, xtol=1e-14) / rd
    return float(xd * scale), float(yd * scale)


def pixel_ray(cam: dict[str, Any], x: float, y: float) -> tuple[np.ndarray, np.ndarray]:
    """Return (origin, unit_direction) in Portolago (E, N, Z) coordinates for image pixel (x, y)."""
    right, up, forward = camera_basis(cam)
    xn, yn = undistort_pixel(cam, x, y)
    direction = forward + xn * right - yn * up
    direction /= np.linalg.norm(direction)
    origin = np.array([cam["east"], cam["north"], cam["height"]], dtype=float)
    return origin, direction


def ray_to_z(
    cam: dict[str, Any],
    x: float,
    y: float,
    target_z: float,
    pixel_sigma: float = 1.5,
) -> dict[str, Any]:
    """Intersect a camera pixel ray with horizontal elevation Z=target_z, and say how far a slip of pixel_sigma in the reading moves it.

    That is the reading alone. The camera's own uncertainty (`sigma` from fit_camera) is not in it."""
    origin, d = pixel_ray(cam, x, y)
    if abs(d[2]) < 1e-7:
        raise ValueError("Ray is parallel to the horizontal plane (d_z ~ 0)")
    t = (target_z - origin[2]) / d[2]
    if t <= 0:
        raise ValueError(f"Plane Z={target_z} lies behind camera (t={t:.2f})")
    hit = origin + t * d

    # Finite-difference propagation of +/- pixel_sigma picking error to ground (E, N).
    shifts = []
    for dx, dy in ((pixel_sigma, 0.0), (-pixel_sigma, 0.0), (0.0, pixel_sigma), (0.0, -pixel_sigma)):
        _, d2 = pixel_ray(cam, x + dx, y + dy)
        if abs(d2[2]) > 1e-7:
            t2 = (target_z - origin[2]) / d2[2]
            if t2 > 0:
                shifts.append((origin + t2 * d2)[:2] - hit[:2])
    max_err = float(max(np.linalg.norm(s) for s in shifts)) if shifts else float("nan")
    return {
        "east": float(hit[0]),
        "north": float(hit[1]),
        "height": float(target_z),
        "distance_m": float(t),
        "reading_error_m": round(max_err, 3),
    }


def triangulate_point(observations: list[tuple[dict[str, Any], float, float]]) -> dict[str, Any]:
    """Least-squares 3D triangulation of a point seen in 2+ solved cameras with reprojection & angle QA."""
    if len(observations) < 2:
        raise ValueError("Triangulation requires at least 2 camera observations")
    A = np.zeros((3, 3), dtype=float)
    b = np.zeros(3, dtype=float)
    dirs = []
    for cam, x, y in observations:
        o, d = pixel_ray(cam, x, y)
        dirs.append(d)
        P = np.eye(3) - np.outer(d, d)
        A += P
        b += P @ o
    pt = np.linalg.solve(A, b)
    reproj = []
    for cam, x, y in observations:
        pred = project_points(cam, pt)[0]
        reproj.append(float(np.hypot(pred[0] - x, pred[1] - y)))
    angles = []
    for i in range(len(dirs)):
        for j in range(i + 1, len(dirs)):
            cos_a = np.clip(float(np.dot(dirs[i], dirs[j])), -1.0, 1.0)
            angles.append(float(np.degrees(np.arccos(cos_a))))
    return {
        "east": float(pt[0]),
        "north": float(pt[1]),
        "height": float(pt[2]),
        "rms_px": float(np.sqrt(np.mean(np.square(reproj)))),
        "max_err_px": float(max(reproj)),
        "reproj_px": reproj,
        "max_ray_angle_deg": float(max(angles)) if angles else 0.0,
    }


def read_exif_focal(image_path: str | Path) -> dict[str, Any]:
    """Extract EXIF focal length and nominal pixel focal length from a photograph."""
    path = Path(image_path)
    with Image.open(path) as im:
        w, h = im.size
        exif_raw = im.getexif()
    tags = {ExifTags.TAGS.get(k, str(k)): v for k, v in exif_raw.items()}
    # Check EXIF IFD (tag 0x8769) where FocalLengthIn35mmFilm usually resides.
    if hasattr(exif_raw, "get_ifd"):
        try:
            sub = exif_raw.get_ifd(0x8769)
            for k, v in sub.items():
                tags[ExifTags.TAGS.get(k, str(k))] = v
        except Exception:
            pass
    f35 = tags.get("FocalLengthIn35mmFilm")
    fl = tags.get("FocalLength")
    f_px = (float(f35) / 36.0) * max(w, h) if f35 else None
    return {
        "file": path.name,
        "size": [w, h],
        "make": str(tags.get("Make", "")).strip(),
        "model": str(tags.get("Model", "")).strip(),
        "focal_mm": float(fl) if fl is not None else None,
        "focal_35mm": float(f35) if f35 is not None else None,
        "nominal_focal_px": round(f_px, 2) if f_px is not None else None,
    }


def refine_tie_pixel(
    image_path: str | Path,
    x: float,
    y: float,
    win: int = 7,
) -> tuple[float, float]:
    """Snap an LLM-nominated tie pixel to the nearest sub-pixel corner via OpenCV cornerSubPix."""
    if cv2 is None:
        raise RuntimeError("opencv-python-headless is required for sub-pixel refinement")
    gray = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")
    corners = np.array([[[float(x), float(y)]]], dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
    refined = cv2.cornerSubPix(gray, corners, (win, win), (-1, -1), criteria)
    return float(refined[0, 0, 0]), float(refined[0, 0, 1])


def ransac_screen(
    world_pts: np.ndarray,
    image_pts: np.ndarray,
    focal: float,
    centre: tuple[float, float],
    reproj_threshold: float = 8.0,
) -> dict[str, Any]:
    """Screen 2D-3D correspondences for gross blunders using OpenCV solvePnPRansac."""
    if cv2 is None:
        return {"available": False, "inliers": list(range(len(world_pts))), "outliers": []}
    valid = np.all(np.isfinite(image_pts), axis=1)
    idx_valid = np.flatnonzero(valid)
    if len(idx_valid) < 6:
        return {"available": True, "inliers": idx_valid.tolist(), "outliers": [], "note": "<6 full 2D ties"}

    # OpenCV camera frame expects right-handed world; Portolago (E, N, Z) is already right-handed.
    K = np.array([[focal, 0.0, centre[0]], [0.0, focal, centre[1]], [0.0, 0.0, 1.0]], dtype=np.float64)
    dist = np.zeros(4, dtype=np.float64)
    ok, _rvec, _tvec, inliers = cv2.solvePnPRansac(
        world_pts[idx_valid].astype(np.float64),
        image_pts[idx_valid].astype(np.float64),
        K,
        dist,
        iterationsCount=500,
        reprojectionError=reproj_threshold,
        confidence=0.995,
        flags=cv2.SOLVEPNP_EPNP,
    )
    if not ok or inliers is None:
        return {"available": True, "inliers": idx_valid.tolist(), "outliers": [], "note": "RANSAC unconverged"}
    inlier_set = {int(idx_valid[i]) for i in inliers.ravel()}
    outliers = [int(i) for i in idx_valid if int(i) not in inlier_set]
    return {"available": True, "inliers": sorted(inlier_set), "outliers": outliers}


def fit_camera(
    spec: dict[str, Any],
    distortion: bool = False,
    compute_leverage: bool = True,
    leverage_warn_m: float = 1.0,
) -> dict[str, Any]:
    """Fit a camera from a bench.py-compatible ties.json dict with covariance & leverage QA."""
    w, h = spec["picture"]
    ties = spec["ties"]
    P = np.array([t["is"] for t in ties], dtype=float)
    Q = np.array([[np.nan if v is None else float(v) for v in t["at"]] for t in ties], dtype=float)
    use = np.array([not t.get("held", False) for t in ties], dtype=bool)

    cropped = bool(spec.get("cropped", False))
    use_dist = bool(distortion or spec.get("distortion", False))
    cx0, cy0 = spec["start"].get("centre", [w / 2 - 0.5, h / 2 - 0.5])

    # Parameter vector layout: [7 pose/focal] + optional [cx, cy] + optional [k1, k2]
    names = list(KEYS)
    x0 = [float(spec["start"][k]) for k in KEYS]
    scales = [1.0, 1.0, 0.3, 2.0, 2.0, 1.0, max(50.0, x0[6] / 20.0)]
    if cropped:
        names += ["cx", "cy"]
        x0 += [float(cx0), float(cy0)]
        scales += [w / 20.0, w / 20.0]
    if use_dist:
        names += ["k1", "k2"]
        x0 += [float(spec["start"].get("k1", 0.0)), float(spec["start"].get("k2", 0.0))]
        scales += [0.05, 0.05]

    x0_arr = np.array(x0, dtype=float)
    unit = np.array(scales, dtype=float)

    def unpack(x: np.ndarray) -> dict[str, Any]:
        cam = {k: float(x[i]) for i, k in enumerate(KEYS)}
        idx = 7
        if cropped:
            cam["centre"] = [float(x[idx]), float(x[idx + 1])]
            idx += 2
        else:
            cam["centre"] = [float(cx0), float(cy0)]
        if use_dist:
            cam["k1"] = float(x[idx])
            cam["k2"] = float(x[idx + 1])
        else:
            cam["k1"] = 0.0
            cam["k2"] = 0.0
        if spec["start"].get("stretch"):
            cam["stretch"] = float(spec["start"]["stretch"])      # a print scanned out of proportion: known beforehand, not fitted
        cam["size"] = [w, h]
        return cam

    def residuals(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
        cam = unpack(x)
        diff = project_points(cam, P[mask]) - Q[mask]
        finite = np.isfinite(diff)
        e = diff[finite]
        # Pseudo-Huber robust loss (identical scale 1.5 px to bench.py)
        e = np.sign(e) * np.sqrt(2.0 * (np.sqrt(1.0 + (e / 1.5) ** 2) - 1.0))
        reg = []
        if spec.get("focal"):
            reg.append((x[6] - float(spec["focal"][0])) / float(spec["focal"][1]))
        if cropped:
            reg.extend([(x[7] - cx0) / (w / 6.0), (x[8] - cy0) / (w / 6.0)])
        if use_dist:
            i_k = 9 if cropped else 7
            reg.extend([x[i_k] / 0.5, x[i_k + 1] / 0.5])
        return np.concatenate([e, np.array(reg, dtype=float)]) if reg else e

    # Multi-start optimization (5 starts, mirroring bench.py)
    starts = [np.zeros_like(x0_arr)]
    for delta in ([6, 0, 0, 5], [-6, 0, 0, -5], [0, 6, 0, 0, 3], [0, -6, 0, 0, -3]):
        j = np.zeros_like(x0_arr)
        j[: len(delta)] = delta
        starts.append(j)

    tries = [least_squares(residuals, x0_arr + j, x_scale=unit, args=(use,)) for j in starts]
    best = min(tries, key=lambda r: r.cost)
    cam = unpack(best.x)

    # Blunder screen with the solved focal length and middle, so that a poor first guess accuses nobody.
    # The numbers are those of the whole list of ties.
    fitted = np.flatnonzero(use)
    straight = Q[use].copy()
    for i, (x, y) in enumerate(straight):
        if np.isfinite(x) and np.isfinite(y):
            xn, yn = undistort_pixel(cam, x, y)
            straight[i] = cam["centre"][0] + cam["focal"] * xn, cam["centre"][1] + cam["focal"] * yn
    ransac = ransac_screen(P[use], straight, cam["focal"], tuple(cam["centre"]))
    for side in ("inliers", "outliers"):
        ransac[side] = [int(fitted[i]) for i in ransac[side]]

    # Raw pixel residuals on all ties (fitted + held)
    raw_err = project_points(cam, P) - Q
    fit_vals = raw_err[use][np.isfinite(raw_err[use])]
    held_mask = ~use
    held_vals = raw_err[held_mask][np.isfinite(raw_err[held_mask])] if held_mask.any() else np.array([])
    fit_rms = float(np.sqrt(np.mean(fit_vals**2))) if len(fit_vals) else float("nan")
    held_rms = float(np.sqrt(np.mean(held_vals**2))) if len(held_vals) else None

    # Parameter +/- 1 sigma uncertainties from Jacobian covariance
    dof = max(1, len(best.fun) - len(best.x))
    s2 = float(np.sum(best.fun**2)) / dof
    jtj = best.jac.T @ best.jac
    try:
        cov = s2 * np.linalg.pinv(jtj)
        sigma = {name: round(float(np.sqrt(max(0.0, cov[i, i]))), 4) for i, name in enumerate(names)}
    except Exception:
        sigma = {name: None for name in names}

    # Leave-one-out leverage diagnostics on fitted ties
    tie_reports = []
    fit_indices = np.flatnonzero(use)
    for idx, (t, err) in enumerate(zip(ties, raw_err)):
        rec: dict[str, Any] = {
            "index": idx,
            "what": t.get("what", ""),
            "held": bool(t.get("held", False)),
            "dx_px": None if np.isnan(err[0]) else round(float(err[0]), 2),
            "dy_px": None if np.isnan(err[1]) else round(float(err[1]), 2),
        }
        if compute_leverage and not rec["held"] and len(fit_indices) > len(x0_arr) // 2 + 1:
            loo_mask = use.copy()
            loo_mask[idx] = False
            loo = least_squares(residuals, best.x, x_scale=unit, args=(loo_mask,))
            d_en = float(np.hypot(loo.x[0] - best.x[0], loo.x[1] - best.x[1]))
            rec["loo_cam_shift_m"] = round(d_en, 2)
            rec["high_leverage"] = d_en > leverage_warn_m
        tie_reports.append(rec)

    return {
        "camera": cam,
        "sigma": sigma,
        "costs": [round(float(r.cost), 2) for r in tries],
        "fit_rms_px": round(fit_rms, 3),
        "held_rms_px": round(held_rms, 3) if held_rms is not None else None,
        "ransac": ransac,
        "ties": tie_reports,
    }


def align_sim3(src_pts: np.ndarray, dst_pts: np.ndarray) -> dict[str, Any]:
    """Umeyama Sim(3) alignment (scale, rotation, translation) mapping COLMAP cloud -> Portolago grid."""
    src = np.asarray(src_pts, dtype=float)
    dst = np.asarray(dst_pts, dtype=float)
    if src.shape != dst.shape or src.shape[0] < 3 or src.shape[1] != 3:
        raise ValueError("Need matching (N>=3, 3) point arrays for Sim(3) alignment")
    mu_s, mu_d = src.mean(axis=0), dst.mean(axis=0)
    cs, cd = src - mu_s, dst - mu_d
    var_s = float(np.mean(np.sum(cs**2, axis=1)))
    cov = (cd.T @ cs) / len(src)
    U, D, Vt = np.linalg.svd(cov)
    S = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        S[2, 2] = -1.0
    R = U @ S @ Vt
    scale = float(np.trace(np.diag(D) @ S) / var_s)
    t = mu_d - scale * (R @ mu_s)
    mapped = scale * (src @ R.T) + t
    errs = np.linalg.norm(mapped - dst, axis=1)
    return {
        "scale": scale,
        "rotation": R.tolist(),
        "translation": t.tolist(),
        "rms_m": float(np.sqrt(np.mean(errs**2))),
        "max_err_m": float(np.max(errs)),
    }


def run_colmap_sfm(image_dir: str | Path, work_dir: str | Path) -> dict[str, Any]:
    """Run incremental Structure-from-Motion via pycolmap on a clean folder of surviving-facade photos."""
    try:
        import pycolmap
    except ImportError as exc:
        raise RuntimeError(
            "pycolmap is not installed. Install optional extra `uv pip install -e '.[sfm]'` to run SfM."
        ) from exc
    image_path = Path(image_dir)
    out_dir = Path(work_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = out_dir / "database.db"
    sfm_dir = out_dir / "sparse"
    sfm_dir.mkdir(exist_ok=True)

    pycolmap.extract_features(str(db_path), str(image_path))
    pycolmap.match_exhaustive(str(db_path))
    maps = pycolmap.incremental_mapping(str(db_path), str(image_path), str(sfm_dir))
    return {
        "reconstructions": len(maps),
        "models": [
            {"id": int(k), "num_images": len(m.images), "num_points3D": len(m.points3D)}
            for k, m in maps.items()
        ],
        "output_dir": str(sfm_dir),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_fit = sub.add_parser("fit", help="Fit camera from ties.json with covariance & leverage diagnostics")
    p_fit.add_argument("ties", help="Path to ties.json")
    p_fit.add_argument("--distortion", action="store_true", help="Fit Brown-Conrady k1, k2 distortion")
    p_fit.add_argument("--out", help="Write solved camera JSON")

    p_exif = sub.add_parser("exif", help="Read EXIF focal length prior from an image")
    p_exif.add_argument("image")

    p_ray = sub.add_parser("ray", help="Intersect a camera pixel ray with Z=target")
    p_ray.add_argument("camera", help="Camera name in canon/cameras.json or path.json")
    p_ray.add_argument("x", type=float)
    p_ray.add_argument("y", type=float)
    p_ray.add_argument("z", type=float)

    args = ap.parse_args(argv)
    if args.cmd == "fit":
        spec = json.loads(Path(args.ties).read_text(encoding="utf-8"))
        res = fit_camera(spec, distortion=args.distortion)
        print(json.dumps(res, indent=2))
        if args.out:
            stem = Path(args.ties).stem
            Path(args.out).write_text(json.dumps({stem: res["camera"]}, indent=2), encoding="utf-8")
    elif args.cmd == "exif":
        print(json.dumps(read_exif_focal(args.image), indent=2))
    elif args.cmd == "ray":
        if args.camera.endswith(".json"):
            data = json.loads(Path(args.camera).read_text(encoding="utf-8"))
            cam = data if "east" in data else next(iter(data.values()))
        else:
            cam = json.loads(CAMERAS_PATH.read_text(encoding="utf-8"))[args.camera]
        print(json.dumps(ray_to_z(cam, args.x, args.y, args.z), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
