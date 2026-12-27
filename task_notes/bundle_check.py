#!/usr/bin/env python3
"""Check a handoff bundle: at most 3 task notes, ~300 tokens total
(approximated as 1200 characters; tokenizers differ). Exit 1 if over."""
import json, sys
from pathlib import Path
notes = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
size = len(json.dumps(notes, ensure_ascii=False))
ok = isinstance(notes, list) and len(notes) <= 3 and size <= 1200
print(f"notes={len(notes) if isinstance(notes, list) else '?'} chars={size} {'OK' if ok else 'OVER'}")
raise SystemExit(0 if ok else 1)
