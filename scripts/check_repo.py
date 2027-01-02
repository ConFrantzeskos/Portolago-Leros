#!/usr/bin/env python3
"""Deterministic repository integrity, privacy, schema, and canon gate.

Runs with pure Python 3.11+ standard library for core checks (CSV integrity,
TOML/JSON syntax, privacy guard, research catalogue & review tests) and
optionally invokes pipeline/vision/canon.py when --canon is passed.

Usage:
    python3 scripts/check_repo.py              # core checks (stdlib only, ~1 s)
    python3 scripts/check_repo.py --canon      # also run the planted-fault tests in canon.py
    python3 scripts/check_repo.py --strict-media  # also check git-tracked images
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Compatibility with an externally supplied filter only. Do not collect names for testing.
WORDS_FILE = Path(os.environ.get("PORTOLAGO_PRIVATE_WORDS") or ROOT / "work/private-words.txt")


def private_words_re(path: Path = WORDS_FILE) -> re.Pattern[str] | None:
    """The private words as one pattern, whole words only, or None where the list is not on this machine."""
    if not path.is_file():
        return None
    words = [w.strip() for w in path.read_text(encoding="utf-8").splitlines()]
    words = [re.escape(w) for w in words if w and not w.startswith("#")]
    return re.compile(rf"\b({'|'.join(words)})\b", re.IGNORECASE) if words else None


# Local workstation path leaks inside committed evidence/catalogue files.
LOCAL_PATH_RE = re.compile(r"(/Users/[A-Za-z0-9_.-]+|/home/antigravity/|file:///Users/)")

# Allowed prefixes for tracked raster/binary images (non-archive prints never enter Git).
ALLOWED_IMAGE_PREFIXES = (
    "film/site/",
    "docs/",
    "data/island/copernicus/",
    "pipeline/vision/carte/",
    "pipeline/vision/stone/",
    "blender/",
)
FORBIDDEN_IMAGE_NAME_RE = re.compile(
    r"(^|[/\\])(own[-_]|private[-_]|IMG_\d|DJI_\d|PXL_\d|DSC\d|WhatsApp|Screenshot)",
    re.IGNORECASE,
)
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".bmp", ".heic"}

# Files that have to spell out a path pattern. No file is excused from the private words.
PATH_ALLOWLIST = {"scripts/check_repo.py"}


def check_csvs() -> list[str]:
    """Validate RFC-4180 UTF-8 parsing and uniform column counts on all research & survey CSVs."""
    errors: list[str] = []
    roots = [ROOT / "research", ROOT / "film/site/review/survey"]
    count = 0
    for base in roots:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.csv")):
            count += 1
            rel = path.relative_to(ROOT)
            try:
                with path.open("r", encoding="utf-8", newline="") as f:
                    rows = list(csv.reader(f))
            except Exception as exc:
                errors.append(f"CSV unreadable: {rel}: {exc}")
                continue
            if not rows:
                errors.append(f"CSV empty: {rel}")
                continue
            expected = len(rows[0])
            bad_rows = [i + 1 for i, r in enumerate(rows[1:], start=1) if r and len(r) != expected]
            if bad_rows:
                sample = ", ".join(map(str, bad_rows[:10]))
                errors.append(
                    f"CSV column mismatch in {rel}: header has {expected} cols; mismatched lines: {sample}"
                )
    print(f"[check_repo] CSV check: {count} files scanned, {len(errors)} error(s)")
    return errors


def check_structured_configs() -> list[str]:
    """Verify every TOML and JSON file under pipeline/vision/canon parses cleanly."""
    errors: list[str] = []
    canon_dir = ROOT / "pipeline/vision/canon"
    count = 0
    if canon_dir.exists():
        for path in sorted(canon_dir.iterdir()):
            rel = path.relative_to(ROOT)
            if path.suffix == ".toml":
                count += 1
                try:
                    tomllib.loads(path.read_text(encoding="utf-8"))
                except Exception as exc:
                    errors.append(f"Invalid TOML {rel}: {exc}")
            elif path.suffix == ".json":
                count += 1
                try:
                    json.loads(path.read_text(encoding="utf-8"))
                except Exception as exc:
                    errors.append(f"Invalid JSON {rel}: {exc}")
    print(f"[check_repo] Canon TOML/JSON check: {count} files parsed, {len(errors)} error(s)")
    return errors


def check_private_index() -> int:
    """Count private paths in the index, even if force-added or absent from disk. Never echo them."""
    proc = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True)
    if proc.returncode:
        if (ROOT / ".git").exists():
            raise RuntimeError("Could not verify the Git index for private files")
        return 0  # Extracted source archive with no index.
    blocked = 0
    for raw in proc.stdout.split(b"\x00"):
        parts = raw.lower().split(b"/")
        if b"private" in parts[:-1] or b"work" in parts[:-1] or parts[-1] == b"private-words.txt":
            blocked += 1
    return blocked


def tracked_files() -> list[Path]:
    """Return git-tracked files (falls back to workspace walk if .git absent)."""
    proc = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        capture_output=True,
    )
    if proc.returncode == 0:
        out = []
        for raw in proc.stdout.split(b"\x00"):
            if raw:
                p = ROOT / raw.decode("utf-8", errors="replace")
                if p.is_file():
                    out.append(p)
        return out
    return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and "work" not in p.parts]


def check_privacy_and_paths() -> list[str]:
    """Block private family names and workstation path leaks in tracked text files."""
    errors: list[str] = []
    private = private_words_re()
    if private is None:
        print("[check_repo] NOTE: the list of private words is not on this machine, so names were NOT checked")
    text_exts = {".md", ".csv", ".txt", ".json", ".toml", ".py", ".html", ".yml", ".yaml"}
    scanned = 0
    for path in tracked_files():
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() not in text_exts:
            continue
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # Say where, never what: this runs in a public log.
        m = private.search(text) if private else None
        if m:
            errors.append(f"PRIVATE WORD in {rel}, line {text.count(chr(10), 0, m.start()) + 1}")
        if rel not in PATH_ALLOWLIST and rel.startswith(("research/", "film/site/review/evidence/")):
            lm = LOCAL_PATH_RE.search(text)
            if lm:
                errors.append(f"LOCAL PATH in {rel}, line {text.count(chr(10), 0, lm.start()) + 1}")
    print(f"[check_repo] Privacy & path guard: {scanned} tracked text files scanned, {len(errors)} error(s)")
    return errors


def _non_archive_camera_basenames() -> set[str]:
    cam_path = ROOT / "pipeline/vision/canon/cameras.json"
    if not cam_path.exists():
        return set()
    try:
        cams = json.loads(cam_path.read_text(encoding="utf-8"))
    except Exception:
        return set()
    names: set[str] = set()
    for c in cams.values():
        if not c.get("print") and c.get("file"):
            names.add(Path(c["file"]).name.lower())
    return names


def check_media() -> list[str]:
    """Block private camera photos, non-archive workbench prints, and stray images outside allowed trees."""
    errors: list[str] = []
    non_archive = _non_archive_camera_basenames()
    for path in tracked_files():
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() in IMAGE_EXTS:
            if not rel.startswith(ALLOWED_IMAGE_PREFIXES):
                errors.append(f"UNALLOWED TRACKED IMAGE outside allowed trees: {rel}")
            if FORBIDDEN_IMAGE_NAME_RE.search(rel):
                errors.append(f"FORBIDDEN PRIVATE/RAW PHOTO FILENAME in Git: {rel}")
            if path.name.lower() in non_archive:
                errors.append(f"NON-ARCHIVE WORKBENCH PRINT COMMITTED: {rel}")
    print(f"[check_repo] Tracked media guard: {len(errors)} error(s)")
    return errors


def check_town_modules() -> list[str]:
    """Every part of the town has what town.py asks of it. A build of half an hour once stopped at a name that wasn't there."""
    import ast
    vision, errors = ROOT / "pipeline" / "vision", []
    town = ast.parse((vision / "town.py").read_text(encoding="utf-8"))
    parts = next(ast.literal_eval(n.value) for n in town.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ALL")
    for part in parts:
        names = set()
        for n in ast.parse((vision / f"{part}.py").read_text(encoding="utf-8")).body:
            names |= {n.name} if isinstance(n, ast.FunctionDef) else {getattr(t, "id", "") for t in n.targets} if isinstance(n, ast.Assign) else {a.asname or a.name for a in n.names} if isinstance(n, ast.ImportFrom) else set()
        errors += [f"pipeline/vision/{part}.py has no {want}, and town.py asks for it" for want in ("SITES", "VIEWS", "build") if want not in names]
    print(f"[check_repo] Town parts check: {len(parts)} modules, {len(errors)} error(s)")
    return errors


def run_script(cmd: list[str], label: str) -> list[str]:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stdout + "\n" + proc.stderr).strip()
        return [f"{label} FAILED (exit {proc.returncode}):\n{detail}"]
    first_line = (proc.stdout.strip().splitlines() or ["OK"])[-1]
    print(f"[check_repo] {label}: {first_line}")
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--canon", action="store_true", help="Also run pipeline/vision/canon.py self-tests")
    ap.add_argument("--strict-media", action="store_true", help="Check tracked image locations")
    ap.add_argument("--python", default=sys.executable, help="Python executable for sub-checks")
    args = ap.parse_args(argv)

    blocked = check_private_index()
    if blocked:
        print(f"[check_repo] STOP: {blocked} private file(s) in the Git index. Review locally.", file=sys.stderr)
        return 1

    errors: list[str] = []
    errors += check_csvs()
    errors += check_structured_configs()
    errors += check_town_modules()
    errors += check_privacy_and_paths()
    if args.strict_media:
        errors += check_media()
    errors += run_script([args.python, "research/catalogue.py"], "research/catalogue.py")
    errors += run_script([args.python, "research/library.py", "check"], "research/library.py check")
    errors += run_script([args.python, "research/test_library.py"], "research/test_library.py")
    errors += run_script([args.python, "research/test_review.py"], "research/test_review.py")
    errors += run_script([args.python, "research/test_record.py"], "research/test_record.py")
    errors += run_script([args.python, "research/test_record_review.py"], "research/test_record_review.py")
    errors += run_script([args.python, "film/site/review/ideas/check-canon-sources.py"], "check-canon-sources.py")
    if args.canon:
        errors += run_script([args.python, "pipeline/vision/canon.py"], "pipeline/vision/canon.py")
        errors += run_script([args.python, "pipeline/vision/adjust.py", "tests"], "pipeline/vision/adjust.py tests")
        errors += run_script([args.python, "pipeline/vision/accept.py"], "pipeline/vision/accept.py")

    if errors:
        print("\n=== REPO CHECK FAILED ===", file=sys.stderr)
        for err in errors:
            print(" -", err, file=sys.stderr)
        return 1
    print("[check_repo] ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
