#!/usr/bin/env python3
"""Run: python3 tests/test_all.py  (stdlib only)"""
import subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "report_gate"))
from report_gate import check  # noqa: E402

ok = (ROOT / "examples/report-ok.md").read_text(encoding="utf-8")
assert check(ok) == [], check(ok)
assert check(ok, source=ok) == []
assert any("retention" in r for r in check(ok, source=ok.replace("[/USER_REPORT]", "x" * 500 + "\n[/USER_REPORT]")))
assert any("missing" in r for r in check("[USER_REPORT]\n【Summary】x\n[/USER_REPORT]"))
folded = ok.replace("【Subject", "<details><summary>Details</summary>【Subject") + "</details>"
assert check(folded) == [], check(folded)

with tempfile.TemporaryDirectory() as d:
    led = str(Path(d) / "ledger.jsonl")
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / "ledger/ledger.py"), *a],
                                    capture_output=True, text=True)
    assert run("claim", led, "job:item:2026-01-01:notify").returncode == 0
    assert run("claim", led, "job:item:2026-01-01:notify").returncode == 2
    assert run("done", led, "job:item:2026-01-01:notify").returncode == 0
    assert run("check", led, "job:item:2026-01-01:notify").stdout.strip() == "done"
    notes = Path(d) / "notes.jsonl"
    notes.write_text('{"kind":"task","dead_ends":[{"what":"synthetic API 503","cause":"transient"}]}\n')
    g = subprocess.run([sys.executable, str(ROOT / "task_notes/guard.py"), str(notes)],
                       capture_output=True, text=True)
    assert g.returncode == 0 and '"dead_ends": 1' in g.stdout, g.stdout
print("all tests PASS")
