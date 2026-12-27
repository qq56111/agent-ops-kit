#!/usr/bin/env python3
"""Task-notes guard: dead-end handoff without context pollution.

A task note records only: when, route tried, dead ends with a cause
class (permanent = spec limit / transient = outage or rate limit /
environment), confidence, and open questions. No normative rules,
no case-specific purpose. Notes are never auto-promoted into rules;
a weekly guard only *proposes* candidates for human approval.
Bundles handed to the next worker carry at most 3 notes / ~300 tokens.
Exit 0 = new dead ends since last check (wake an agent to propose
candidates), 1 = silent.
Usage: guard.py <ledger.jsonl> [--state state.json]  # state makes exit 0 mean *new* dead ends
"""
import json, sys
from pathlib import Path

CAUSES = {"permanent", "transient", "environment"}

def main(argv):
    if len(argv) not in (2, 4):
        print(__doc__); return 64
    p = Path(argv[1])
    state_path = Path(argv[3]) if len(argv) == 4 and argv[2] == "--state" else None
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()
            if l.strip()] if p.exists() else []
    tasks = [r for r in rows if r.get("kind") == "task"]
    dead = [d for r in tasks for d in r.get("dead_ends", [])]
    bad = [d for d in dead if d.get("cause") not in CAUSES]
    seen = 0
    if state_path and state_path.exists():
        seen = json.loads(state_path.read_text(encoding="utf-8")).get("dead_ends", 0)
    new = max(0, len(dead) - seen)
    if state_path:
        state_path.write_text(json.dumps({"dead_ends": len(dead)}), encoding="utf-8")
    print(json.dumps({"tasks": len(tasks), "dead_ends": len(dead), "new": new,
                      "cause_missing": len(bad)}, ensure_ascii=False))
    return 0 if new else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
