#!/usr/bin/env python3
"""Crash-safe OS flock GPU mutual-exclusion queue and resumable render-shard planner.

Replaces the ad-hoc `walk/BUSY` lockfile protocol in pipeline/vision/SECOND_MACHINE.md
with kernel-enforced `fcntl.flock` mutual exclusion so Blender (farm.py) and Unreal
(PortolagoUE) on the Mac M5 can never collide mid-render and never leave 30-minute
orphan lockfiles if a process crashes or is killed.

Also provides a deterministic render-shard planner (`plan_shards`) for optional future
multi-GPU or cloud burst rendering of farm.py walks/films (subject to owner approval
under AGENTS.md #8).

CLI:
    python3 pipeline/engine/gpu_queue.py run --owner blender --job "farm test" -- <command...>
    python3 pipeline/engine/gpu_queue.py status [--lock PATH]
    python3 pipeline/engine/gpu_queue.py shard --shots shot1 shot2 shot3 shot4 --workers 2
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def default_lock(root: Path) -> Path:
    """One lock for one machine. A lock inside a clone would stop nobody in the clone beside it, so on the render Mac,
    where the clones lie beside the Unreal project, it stands in the folder above them. Codex's rule, from that machine."""
    if (root.parent / "PortolagoUE/PortolagoUE.uproject").is_file():
        return root.parent / "work/gpu.lock"
    return root / "work/gpu.lock"


def shared_lock() -> Path:
    """The lock that everybody here takes. PORTOLAGO_GPU_LOCK overrides it."""
    given = os.environ.get("PORTOLAGO_GPU_LOCK")
    return Path(given) if given else default_lock(ROOT)


DEFAULT_LOCK = shared_lock()


class GpuLock:
    """Kernel-managed mutual-exclusion lock for single-GPU hosts (macOS M5 / Linux).

    The kernel lets go of it when the last process that holds it is gone. A command started by `run` holds it too,
    so killing the wrapper does not free the chip while the drawing goes on.
    """

    def __init__(
        self,
        lock_path: str | Path = DEFAULT_LOCK,
        owner: str = "worker",
        job: str = "",
        timeout_s: float | None = None,
        poll_s: float = 0.2,
    ) -> None:
        self.lock_path = Path(lock_path)
        self.meta_path = self.lock_path.with_suffix(".json")
        self.owner = owner
        self.job = job
        self.timeout_s = timeout_s
        self.poll_s = poll_s
        self._fd: int | None = None

    def acquire(self) -> float:
        """Acquire exclusive GPU lock; returns wait time in seconds."""
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._fd = os.open(str(self.lock_path), os.O_CREAT | os.O_RDWR, 0o644)
        t0 = time.monotonic()
        while True:
            try:
                fcntl.flock(self._fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if self.timeout_s is not None and (time.monotonic() - t0) >= self.timeout_s:
                    os.close(self._fd)
                    self._fd = None
                    raise TimeoutError(f"Timed out after {self.timeout_s:.1f}s waiting for GPU lock {self.lock_path}")
                time.sleep(self.poll_s)

        meta = {
            "owner": self.owner,
            "job": self.job,
            "pid": os.getpid(),
            "acquired_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self.meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        return round(time.monotonic() - t0, 3)

    def fileno(self) -> int:
        assert self._fd is not None
        return self._fd

    def release(self) -> None:
        if self._fd is not None:
            try:
                if self.meta_path.exists():
                    self.meta_path.unlink()
            except OSError:
                pass
            try:
                fcntl.flock(self._fd, fcntl.LOCK_UN)
            finally:
                os.close(self._fd)
                self._fd = None

    def __enter__(self) -> GpuLock:
        self.acquire()
        return self

    def __exit__(self, *_exc: Any) -> None:
        self.release()


@contextmanager
def turn(owner: str, job: str = "") -> Iterator[None]:
    """The chip for one picture, for a program that draws many: others get their turn between two pictures.
    Does nothing under `run`, which holds the lock already, or on a machine where nobody shares a chip."""
    if os.environ.get("PORTOLAGO_GPU_HELD") or shared_lock() == ROOT / "work/gpu.lock":
        yield
        return
    with GpuLock(shared_lock(), owner=owner, job=job):
        yield


def lock_status(lock_path: str | Path = DEFAULT_LOCK) -> dict[str, Any]:
    """Non-blocking probe to test whether another live process holds the GPU lock."""
    lp = Path(lock_path)
    mp = lp.with_suffix(".json")
    if not lp.exists():
        return {"locked": False, "lock_path": str(lp), "holder": None}
    fd = os.open(str(lp), os.O_RDWR)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
            return {"locked": False, "lock_path": str(lp), "holder": None}
        except BlockingIOError:
            holder = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
            return {"locked": True, "lock_path": str(lp), "holder": holder}
    finally:
        os.close(fd)


def plan_shards(
    items: list[dict[str, Any]],
    workers: int,
    completed: set[str] | None = None,
) -> dict[str, Any]:
    """Longest-Processing-Time (LPT) balanced shard planner for resumable multi-GPU rendering.

    Each item is {"name": str, "weight": float} (e.g. estimated frames or seconds).
    Skips any item already in `completed` so interrupted runs resume cleanly.
    """
    if workers < 1:
        raise ValueError("workers must be >= 1")
    done = completed or set()
    pending = [it for it in items if it["name"] not in done]
    pending.sort(key=lambda x: (-float(x.get("weight", 1.0)), x["name"]))

    buckets: list[list[str]] = [[] for _ in range(workers)]
    loads = [0.0 for _ in range(workers)]
    for it in pending:
        idx = min(range(workers), key=lambda i: loads[i])
        buckets[idx].append(it["name"])
        loads[idx] += float(it.get("weight", 1.0))

    return {
        "workers": workers,
        "skipped_completed": len(items) - len(pending),
        "pending_count": len(pending),
        "makespan_weight": round(max(loads) if loads else 0.0, 2),
        "shards": [
            {"worker": i, "weight": round(loads[i], 2), "items": buckets[i]}
            for i in range(workers)
        ],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_r = sub.add_parser("run", help="Run a command exclusively under the OS flock GPU lock")
    p_r.add_argument("--lock", default=str(DEFAULT_LOCK))
    p_r.add_argument("--owner", default="blender")
    p_r.add_argument("--job", default="")
    p_r.add_argument("--timeout", type=float, default=None)
    p_r.add_argument("command", nargs=argparse.REMAINDER)

    p_s = sub.add_parser("status", help="Check whether the GPU lock is currently held")
    p_s.add_argument("--lock", default=str(DEFAULT_LOCK))

    p_sh = sub.add_parser("shard", help="Plan balanced render shards across N workers")
    p_sh.add_argument("--shots", nargs="+", required=True)
    p_sh.add_argument("--workers", type=int, default=4)

    args = ap.parse_args(argv)
    if args.cmd == "status":
        print(json.dumps(lock_status(args.lock), indent=2))
        return 0
    if args.cmd == "shard":
        items = [{"name": s, "weight": 1.0} for s in args.shots]
        print(json.dumps(plan_shards(items, args.workers), indent=2))
        return 0
    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        ap.error("Provide a command after --")
    with GpuLock(args.lock, owner=args.owner, job=args.job, timeout_s=args.timeout) as held:
        return subprocess.call(cmd, pass_fds=(held.fileno(),), env={**os.environ, "PORTOLAGO_GPU_HELD": "1"})


if __name__ == "__main__":
    raise SystemExit(main())
