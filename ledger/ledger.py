#!/usr/bin/env python3
"""Idempotent notification ledger + guard pattern. No LLM calls.

Rules:
  - Exact key match only auto-skips. Semantic duplicates are flagged
    for a human, never silently swallowed by a model.
  - claim -> done state machine with an flock, so two concurrent
    watchers cannot both send.
  - Guard scripts decide; an agent is woken only when the guard
    exits 0 (condition met). Silent otherwise.
Usage:
  ledger.py claim <ledger.jsonl> <key>   # exit 0 = claimed, 2 = already done/claimed
  ledger.py done  <ledger.jsonl> <key>
  ledger.py check <ledger.jsonl> <key>   # prints state
  ledger.py flag  <ledger.jsonl> <key>   # semantic-duplicate flag (record only)
"""
import json, sys
try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt
from pathlib import Path

def _load(p):
    rows = []
    if Path(p).exists():
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows

def _state(rows, key):
    state = None
    for r in rows:
        if r.get("key") == key:
            state = r.get("state")
    return state

def _lock(f):
    if fcntl is not None:
        fcntl.flock(f, fcntl.LOCK_EX)
    else:
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)

def _append(p, key, state):
    with open(p, "a", encoding="utf-8") as f:
        _lock(f)
        f.write(json.dumps({"key": key, "state": state}) + "\n")

def main(argv):
    if len(argv) != 4:
        print(__doc__); return 64
    cmd, path, key = argv[1], argv[2], argv[3]
    # Serialize claim check+append under one lock file.
    lock = open(path + ".lock", "a+")
    lock.seek(0, 2)
    if lock.tell() == 0:
        lock.write(" "); lock.flush()
    _lock(lock)
    state = _state(_load(path), key)
    if cmd == "check":
        print(state or "absent"); return 0
    if cmd == "claim":
        if state in ("claimed", "done"):
            print(f"skip: {key} already {state}"); return 2
        _append(path, key, "claimed"); print(f"claimed: {key}"); return 0
    if cmd == "done":
        if state != "claimed":
            print(f"refuse: {key} is {state or 'absent'}, not claimed"); return 2
        _append(path, key, "done"); print(f"done: {key}"); return 0
    if cmd == "flag":
        # Semantic duplicate suspected by a human/model: record only.
        _append(path, key, "flagged"); print(f"flagged: {key}"); return 0
    print(f"unknown command: {cmd}"); return 64

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
