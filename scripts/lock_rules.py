#!/usr/bin/env python3
"""Lock a rules file by recording its SHA-256 and the time, and check it later.

    python scripts/lock_rules.py lock   rules.md
    python scripts/lock_rules.py verify rules.md

"lock" writes <rules file>.lock.json next to the file. It refuses to overwrite an
existing lock unless you pass --relock, and a relock keeps the earlier record in
the file's history list, so a change after locking stays visible.

"verify" exits with 0 if the file still matches its lock, 1 if it changed, and
2 if there is no lock file.

SHA-256 is a standard hash (NIST FIPS 180-4). Any change to the file, even one
character, changes the hash. The lock only shows THAT a file changed; keep the
lock file somewhere you cannot quietly edit (for example, a git commit) if you
want it to be evidence.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def lock_path_for(path: Path) -> Path:
    return path.with_name(path.name + ".lock.json")


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def lock(path: Path, relock: bool = False, note: str = "") -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    lp = lock_path_for(path)
    history = []
    if lp.exists():
        if not relock:
            raise FileExistsError(
                f"{lp.name} already exists. Use --relock only if the change is a new, "
                "logged trial.")
        old = json.loads(lp.read_text())
        history = old.get("history", []) + [
            {k: old[k] for k in ("sha256", "locked_at", "note") if k in old}]
    record = {
        "file": path.name,
        "sha256": sha256_of(path),
        "locked_at": now_iso(),
        "algorithm": "SHA-256",
        "note": note,
        "history": history,
    }
    lp.write_text(json.dumps(record, indent=2) + "\n")
    return record


def verify(path: Path) -> tuple[bool, str]:
    lp = lock_path_for(path)
    if not lp.exists():
        return False, f"NO LOCK: {lp.name} not found"
    record = json.loads(lp.read_text())
    if not path.is_file():
        return False, f"MISSING: {path.name} not found"
    current = sha256_of(path)
    if current == record["sha256"]:
        extra = f" (relocked {len(record.get('history', []))} time(s))" if record.get("history") else ""
        return True, f"UNCHANGED: {path.name} matches the lock from {record['locked_at']}{extra}"
    return False, (f"CHANGED: {path.name} no longer matches the lock from {record['locked_at']}\n"
                   f"  locked:  {record['sha256']}\n  current: {current}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("lock", help="record the file's SHA-256 and the time")
    a.add_argument("file", type=Path)
    a.add_argument("--relock", action="store_true", help="replace an existing lock, keeping the old record")
    a.add_argument("--note", default="", help="optional note, e.g. why it was relocked")
    b = sub.add_parser("verify", help="check the file against its lock")
    b.add_argument("file", type=Path)
    args = p.parse_args(argv)

    if args.cmd == "lock":
        try:
            rec = lock(args.file, relock=args.relock, note=args.note)
        except (FileExistsError, FileNotFoundError) as e:
            print(f"ERROR: {e}")
            return 2
        print(f"LOCKED: {rec['file']} sha256={rec['sha256']} at {rec['locked_at']}")
        return 0
    ok, msg = verify(args.file)
    print(msg)
    if msg.startswith("NO LOCK") or msg.startswith("MISSING"):
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
