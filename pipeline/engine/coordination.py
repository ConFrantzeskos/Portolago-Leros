#!/usr/bin/env python3
"""Structured multi-agent coordination board, blind-seal verifier, log rotator, and zero-token Git poller.

Eliminates redundant context parsing of 400 KB prose logs and manual "wait 7 minutes" polling:
  - board: emits a compact (<10 KB) machine-readable JSON snapshot of branch HEADs, canon layer
    status, shells.toml pass/hold matrix, open items, and log sizes.
  - verify-blind: which of two verdict files was committed first, on any branch. It can show that a judge
    was second. It cannot prove that the first one did not see the other's draft.
  - rotate-plan: what splitting a newest-first log would leave in it. It changes nothing.
  - rotate: does it. The older entries move, word for word, into a second file; the two together are checked against the old one first.
  - watch: zero-token git ls-remote poller that wakes up only when a watched branch HEAD changes.

CLI:
    python3 pipeline/engine/coordination.py board [--out work/board.json]
    python3 pipeline/engine/coordination.py verify-blind <my_file> <peer_file>
    python3 pipeline/engine/coordination.py rotate-plan <markdown_log> [--keep 25]
    python3 pipeline/engine/coordination.py rotate <markdown_log> <archive.md> [--keep 25]
    python3 pipeline/engine/coordination.py watch [--branches claude/eloquent-lamport-3ip2o5 codex/review] [--once]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CANON_DIR = ROOT / "pipeline/vision/canon"
DEFAULT_BRANCHES = ("claude/eloquent-lamport-3ip2o5", "codex/review", "antigravity/evidence")


def _git(*args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else ""


def build_board() -> dict[str, Any]:
    """Generate a compact machine-readable coordination snapshot for all agents."""
    branches = {}
    for br in DEFAULT_BRANCHES:
        ref = _git("rev-parse", "--short", f"origin/{br}")
        subj = _git("log", "-1", "--format=%cs | %s", f"origin/{br}") if ref else ""
        branches[br] = {"sha": ref or None, "latest": subj}

    shells_path = CANON_DIR / "shells.toml"
    shells_summary: dict[str, Any] = {}
    if shells_path.exists():
        shells = tomllib.loads(shells_path.read_text(encoding="utf-8"))
        for key, card in sorted(shells.items()):
            judged = card.get("judged", {})
            shells_summary[key] = {
                "judged": judged,
                "inferred_count": len(card.get("inferred", [])),
                "pictures_count": len(card.get("pictures", [])),
            }

    seals_path = CANON_DIR / "seals.toml"
    seals = tomllib.loads(seals_path.read_text(encoding="utf-8")) if seals_path.exists() else {}

    logs = {}
    for rel in (
        "film/site/review/evidence/messages.md",
        "film/site/review/answers.md",
        "pipeline/vision/rounds.md",
        "pipeline/vision/canon/open.md",
    ):
        p = ROOT / rel
        if p.exists():
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
            logs[rel] = {
                "kb": round(p.stat().st_size / 1024.0, 1),
                "lines": len(lines),
                "needs_rotation": p.stat().st_size > 100 * 1024,
            }

    return {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "local_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "local_sha": _git("rev-parse", "--short", "HEAD"),
        "remotes": branches,
        "sealed_layers": sorted(seals.keys()),
        "shells": shells_summary,
        "logs": logs,
    }


def verify_blind_order(my_file: str, peer_file: str) -> dict[str, Any]:
    """Which of two files was first committed, on any branch this clone knows. A file that is nowhere proves nothing."""
    def first_commit(path: str) -> dict[str, Any] | None:
        out = _git("log", "--all", "--diff-filter=A", "--format=%H|%ct|%cI|%s", "--", path)
        if not out:
            return None
        line = min(out.splitlines(), key=lambda s: int(s.split("|", 2)[1]))
        sha, ts, iso, subj = line.split("|", 3)
        return {"sha": sha[:10], "timestamp": int(ts), "iso": iso, "subject": subj}

    mine = first_commit(my_file)
    peer = first_commit(peer_file)
    if mine is None:
        status = "MINE_IS_NOT_COMMITTED"
        first = False
    elif peer is None:
        status = "PEER_FILE_NOT_FOUND_ON_ANY_BRANCH_FETCH_AND_CHECK_THE_NAME"
        first = None
    elif mine["timestamp"] < peer["timestamp"]:
        status = "MINE_WAS_COMMITTED_FIRST"
        first = True
    else:
        status = "THE_OTHER_WAS_ALREADY_THERE"
        first = False

    return {
        "my_file": my_file,
        "peer_file": peer_file,
        "my_first_commit": mine,
        "peer_first_commit": peer,
        "mine_first": first,
        "status": status,
    }


def plan_log_rotation(log_path: str | Path, keep_last: int = 25, heading_re: str = r"^## ") -> dict[str, Any]:
    """Compute a safe, lossless split plan for large append-only Markdown logs."""
    p = Path(log_path)
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    pat = re.compile(heading_re)
    starts = [i for i, ln in enumerate(lines) if pat.match(ln)]
    if len(starts) <= keep_last:
        return {
            "file": str(p),
            "sections_total": len(starts),
            "needs_rotation": False,
            "total_kb": round(len(text.encode("utf-8")) / 1024.0, 1),
        }

    # Both logs are kept newest first, so the head stays and the tail goes.
    split_idx = starts[keep_last]
    # Preserve preamble before first heading
    preamble = "".join(lines[: starts[0]])
    head_part = "".join(lines[starts[0] : split_idx])
    tail_part = "".join(lines[split_idx:])
    return {
        "file": str(p),
        "sections_total": len(starts),
        "keep_sections": keep_last,
        "archive_sections": len(starts) - keep_last,
        "needs_rotation": True,
        "current_kb": round(len(text.encode("utf-8")) / 1024.0, 1),
        "hot_after_kb": round(len((preamble + head_part).encode("utf-8")) / 1024.0, 1),
        "archive_kb": round(len(tail_part.encode("utf-8")) / 1024.0, 1),
        "first_heading": lines[starts[0]].strip(),
        "split_heading": lines[split_idx].strip(),
    }


def rotate_log(log_path: str | Path, archive_path: str | Path, keep_last: int = 25) -> dict[str, Any]:
    """Move all but the newest entries, word for word, into a new file, and leave a link to it."""
    p, a = Path(log_path), Path(archive_path)
    if a.exists():
        raise FileExistsError(f"{a} is there already: choose another name")
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    starts = [i for i, ln in enumerate(lines) if ln.startswith("## ")]
    if len(starts) <= keep_last:
        return {"rotated": False, "sections_total": len(starts)}
    if p.resolve().parent != a.resolve().parent:
        raise ValueError("Both files have to stand in one folder, or the links in the older entries break")
    cut = starts[keep_last]
    head, tail = "".join(lines[:cut]), "".join(lines[cut:])
    assert head + tail == text
    a.write_text(f"# Older entries of {p.name}\n\nMoved here word for word. The newest are in [{p.name}]({p.name}).\n\n{tail}", encoding="utf-8")
    p.write_text(f"{head.rstrip()}\n\n---\n\nOlder entries: [{a.name}]({a.name}).\n", encoding="utf-8")
    return {"rotated": True, "kept": keep_last, "moved": len(starts) - keep_last, "log_kb": round(p.stat().st_size / 1024, 1), "archive_kb": round(a.stat().st_size / 1024, 1)}


def ls_remote_heads(branches: tuple[str, ...] = DEFAULT_BRANCHES) -> dict[str, str]:
    """Lightweight git ls-remote snapshot (zero download, zero LLM tokens)."""
    out = _git("ls-remote", "--heads", "origin", *branches)
    heads: dict[str, str] = {}
    for ln in out.splitlines():
        parts = ln.split()
        if len(parts) == 2 and parts[1].startswith("refs/heads/"):
            heads[parts[1].removeprefix("refs/heads/")] = parts[0]
    return heads


def watch_remotes(
    branches: tuple[str, ...] = DEFAULT_BRANCHES,
    interval_s: int = 60,
    max_polls: int = 1,
) -> dict[str, Any]:
    """Poll origin branch heads with zero fetch overhead; return immediately when a HEAD moves."""
    baseline = ls_remote_heads(branches)
    if max_polls <= 1:
        return {"changed": {}, "heads": baseline}
    for poll in range(1, max_polls):
        time.sleep(interval_s)
        now = ls_remote_heads(branches)
        if not now:            # no network is not news
            continue
        baseline = baseline or now
        changed = {b: {"old": baseline.get(b), "new": now.get(b)} for b in branches if now.get(b) != baseline.get(b)}
        if changed:
            return {"changed": changed, "heads": now, "polls": poll}
    return {"changed": {}, "heads": baseline, "polls": max_polls}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("board", help="Build compact JSON coordination board")
    p_b.add_argument("--out", default=None)

    p_v = sub.add_parser("verify-blind", help="Audit Git commit order for blind-verdict independence")
    p_v.add_argument("my_file")
    p_v.add_argument("peer_file")

    p_r = sub.add_parser("rotate-plan", help="Compute lossless archive split plan for a markdown log")
    p_r.add_argument("log_path")
    p_r.add_argument("--keep", type=int, default=25)

    p_o = sub.add_parser("rotate", help="Move the older entries of a newest-first log into a second file")
    p_o.add_argument("log_path")
    p_o.add_argument("archive_path")
    p_o.add_argument("--keep", type=int, default=25)

    p_w = sub.add_parser("watch", help="Zero-token git ls-remote change detector")
    p_w.add_argument("--branches", nargs="+", default=list(DEFAULT_BRANCHES))
    p_w.add_argument("--interval", type=int, default=60)
    p_w.add_argument("--max-polls", type=int, default=1)

    args = ap.parse_args(argv)
    if args.cmd == "board":
        res = build_board()
        text = json.dumps(res, indent=2)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(text + "\n", encoding="utf-8")
            print(f"Wrote {args.out} ({len(text)} bytes)")
        else:
            print(text)
    elif args.cmd == "verify-blind":
        print(json.dumps(verify_blind_order(args.my_file, args.peer_file), indent=2))
    elif args.cmd == "rotate-plan":
        print(json.dumps(plan_log_rotation(args.log_path, keep_last=args.keep), indent=2))
    elif args.cmd == "rotate":
        print(json.dumps(rotate_log(args.log_path, args.archive_path, args.keep), indent=2))
    elif args.cmd == "watch":
        print(json.dumps(watch_remotes(tuple(args.branches), args.interval, args.max_polls), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
