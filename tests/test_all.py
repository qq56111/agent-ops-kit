#!/usr/bin/env python3
"""Run: python3 tests/test_all.py  (stdlib only)

Named checks, including edge cases. Each check prints PASS/FAIL;
the process exits 1 if any check fails.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "report_gate"))
from report_gate import check  # noqa: E402

RESULTS = []


def expect(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'} {name}" + (f" -- {detail}" if detail and not cond else ""))


ok = (ROOT / "examples/report-ok.md").read_text(encoding="utf-8")

# --- report_gate: happy paths ---
expect("example report passes", check(ok) == [], str(check(ok)))
expect("retention 1.0 passes", check(ok, source=ok) == [])
folded = ok.replace("【Subject", "<details><summary>Details</summary>【Subject") + "</details>"
expect("folded <details> presentation passes", check(folded) == [], str(check(folded)))
jp = ("[USER_REPORT]\n【要するに】合成例です。\n【判断が必要なこと】ありません。\n"
      "【推奨案】ありません（完了報告のため）。\n【件名｜状態】合成｜完了\n"
      "【中身・現物】合成データ3件を確認。\n【メリデメ・注意点】利点は決定論的検査。\n"
      "【添付・確認先】添付はありません。\n【決めること】判断不要です。\n"
      "【次の一手】次回実行を待つ。\n[/USER_REPORT]\n")
expect("japanese labels pass", check(jp) == [], str(check(jp)))
html_ok = ok.replace("Checked 3 synthetic targets; all snapshots present.",
                     "Checked 3 synthetic targets;<br>all snapshots &amp; copies present.")
expect("html <br>/entities normalized", check(html_ok) == [], str(check(html_ok)))

# --- report_gate: failures it must catch ---
expect("retention below 1.0 fails",
       any("retention" in r for r in check(ok, source=ok.replace("[/USER_REPORT]", "x" * 500 + "\n[/USER_REPORT]"))))
expect("missing slots fail",
       any("missing" in r for r in check("[USER_REPORT]\n【Summary】x\n[/USER_REPORT]")))
expect("empty input fails", check("") != [])
expect("plain prose without labels fails", check("All done, nothing to decide.") != [])
swapped = ok.replace("【Contents】", "【TMP】").replace("【Pros and cons】", "【Contents】").replace("【TMP】", "【Pros and cons】")
expect("out-of-order slots fail", any("order" in r for r in check(swapped)), str(check(swapped)))
emptied = ok.replace("Checked 3 synthetic targets; all snapshots present.", "")
expect("empty slot body fails", any("empty" in r for r in check(emptied)), str(check(emptied)))
no_head = ok.replace("【Recommendation】None (completion report).\n", "")
expect("missing head line fails", any("recommendation" in r for r in check(no_head)), str(check(no_head)))
# Known limitation, asserted so it stays explicit: padding passes retention.
padded = ok.replace("[/USER_REPORT]", "padding " * 200 + "\n[/USER_REPORT]")
expect("known limitation: padding passes retention (char ratio, not semantics)",
       check(padded, source=ok) == [])

# --- ledger + task_notes guard/bundle ---
with tempfile.TemporaryDirectory() as d:
    led = str(Path(d) / "ledger.jsonl")

    def run(*a):
        return subprocess.run([sys.executable, str(ROOT / "ledger/ledger.py"), *a],
                              capture_output=True, text=True)

    expect("ledger check absent", run("check", led, "job:item:2026-01-01:notify").stdout.strip() == "absent")
    expect("ledger done without claim refused", run("done", led, "job:item:2026-01-01:notify").returncode == 2)
    expect("ledger claim succeeds", run("claim", led, "job:item:2026-01-01:notify").returncode == 0)
    expect("ledger second claim skipped", run("claim", led, "job:item:2026-01-01:notify").returncode == 2)
    expect("ledger distinct key claimable", run("claim", led, "job:item:2026-01-02:notify").returncode == 0)
    expect("ledger done succeeds", run("done", led, "job:item:2026-01-01:notify").returncode == 0)
    expect("ledger check done", run("check", led, "job:item:2026-01-01:notify").stdout.strip() == "done")
    expect("ledger claim after done skipped", run("claim", led, "job:item:2026-01-01:notify").returncode == 2)
    expect("ledger flag records only", run("flag", led, "job:other:2026-01-01:notify").returncode == 0)
    expect("flagged key is not auto-skipped (semantic dupes stay human)",
           run("claim", led, "job:other:2026-01-01:notify").returncode == 0)
    expect("ledger unknown command rejected", run("bogus", led, "k").returncode == 64)

    # Concurrent claims on one key: exactly one winner.
    race_led = str(Path(d) / "race.jsonl")
    procs = [subprocess.Popen([sys.executable, str(ROOT / "ledger/ledger.py"),
                               "claim", race_led, "job:race:2026-01-01:notify"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
             for _ in range(10)]
    codes = [p.wait() for p in procs]
    expect("concurrent claims: exactly one winner", codes.count(0) == 1 and codes.count(2) == 9, str(codes))

    notes = Path(d) / "notes.jsonl"
    notes.write_text('{"kind":"task","dead_ends":[{"what":"synthetic API 503","cause":"transient"}]}\n')
    guard = lambda *a: subprocess.run([sys.executable, str(ROOT / "task_notes/guard.py"), *a],
                                      capture_output=True, text=True)
    g = guard(str(notes))
    expect("guard reports dead ends", g.returncode == 0 and '"dead_ends": 1' in g.stdout, g.stdout)
    expect("guard missing file is silent", guard(str(Path(d) / "absent.jsonl")).returncode == 1)
    state = str(Path(d) / "state.json")
    expect("guard with state: first run wakes", guard(str(notes), "--state", state).returncode == 0)
    expect("guard with state: no new dead ends stays silent", guard(str(notes), "--state", state).returncode == 1)
    bad = Path(d) / "bad.jsonl"
    bad.write_text('{"kind":"task","dead_ends":[{"what":"x","cause":"unknown-cause"}]}\n'
                   '{"kind":"other","dead_ends":[{"what":"y","cause":"permanent"}]}\n')
    g2 = guard(str(bad))
    expect("guard counts bad cause, ignores non-task rows",
           '"dead_ends": 1' in g2.stdout and '"cause_missing": 1' in g2.stdout, g2.stdout)

    bundle = lambda obj: subprocess.run(
        [sys.executable, str(ROOT / "task_notes/bundle_check.py"),
         str(_write(Path(d) / "bundle.json", obj))], capture_output=True, text=True)

    def _write(p, obj):
        p.write_text(json.dumps(obj), encoding="utf-8")
        return p

    expect("bundle 3 notes ok", bundle([{"a": 1}] * 3).returncode == 0)
    expect("bundle 4 notes over cap", bundle([{"a": 1}] * 4).returncode == 1)
    expect("bundle oversized text over cap", bundle([{"a": "x" * 2000}]).returncode == 1)
    expect("bundle non-list rejected", bundle({"a": 1}).returncode == 1)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} checks passed")
raise SystemExit(0 if all(RESULTS) else 1)
