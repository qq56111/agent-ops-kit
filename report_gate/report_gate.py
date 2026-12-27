#!/usr/bin/env python3
"""Deterministic report gate for multi-agent handoffs. No LLM calls.

Checks a user-facing report for:
  1. A 3-line head: summary / decision needed / recommendation.
  2. Six detail slots (subject, contents, pros-cons, attachments,
     decision, next step) -- English or Japanese labels.
  3. Optional retention: forwarded length / source length >= 1.0,
     so a relaying agent cannot silently compress a worker report.
Folded presentation (HTML <details>) is normalized before checking;
folding is display-only and never excuses missing content.
Exit 0 = PASS, 1 = FAIL (reasons on stdout).
"""
import html, json, re, sys
from pathlib import Path

HEAD = [("summary", ("Summary", "要するに")),
        ("decision", ("Decision needed", "判断が必要なこと")),
        ("recommendation", ("Recommendation", "推奨案"))]
SLOTS = [("subject", ("Subject", "件名")),
         ("contents", ("Contents", "中身・現物")),
         ("pros_cons", ("Pros and cons", "メリデメ・注意点")),
         ("attachments", ("Attachments", "添付・確認先")),
         ("decision_slot", ("Decision", "決めること")),
         ("next_step", ("Next step", "次の一手"))]

def normalize(text):
    if "<" not in text:
        return text
    t = re.sub(r"(?is)<summary\b[^>]*>.*?</summary>", "\n", text)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</(?:p|div|details|li|tr|h[1-6])>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return "\n".join(l.rstrip() for l in html.unescape(t).splitlines() if l.strip())

def find_label(text, labels):
    for lab in labels:
        m = re.search(r"【" + re.escape(lab) + r"(?:｜[^】]*)?】", text)
        if m:
            return m
    return None

def check(text, source=None):
    reasons, body = [], normalize(text).strip()
    m = re.search(r"\[USER_REPORT\](.*?)\[/USER_REPORT\]", body, re.S)
    if m:
        body = m.group(1).strip()
    positions = []
    for key, labels in HEAD + SLOTS:
        mm = find_label(body, labels)
        if not mm:
            reasons.append(f"missing: {key} ({' / '.join(labels)})")
        else:
            positions.append((key, mm.start(), mm.end()))
    order = [k for k, _ in HEAD + SLOTS]
    found = [k for k, _, _ in sorted(positions, key=lambda x: x[1])]
    if found != [k for k in order if k in found]:
        reasons.append(f"order: expected {order}, got {found}")
    # each section must have non-empty body
    pos = sorted(positions, key=lambda x: x[1])
    for i, (key, _, end) in enumerate(pos):
        nxt = pos[i + 1][1] if i + 1 < len(pos) else len(body)
        if not body[end:nxt].strip(" \n\t:："):
            reasons.append(f"empty: {key}")
    if source is not None:
        src = normalize(source).strip()
        sm = re.search(r"\[USER_REPORT\](.*?)\[/USER_REPORT\]", src, re.S)
        if sm:
            src = sm.group(1).strip()
        if src and len(body) / len(src) < 1.0:
            reasons.append(f"retention {len(body)/len(src):.2f} < 1.00 "
                           f"({len(body)}/{len(src)} chars): relay compressed the report")
    return reasons

def main(argv):
    source, files = None, []
    i = 1
    while i < len(argv):
        if argv[i] == "--source" and i + 1 < len(argv):
            source = Path(argv[i + 1]).read_text(encoding="utf-8"); i += 2
        else:
            files.append(argv[i]); i += 1
    text = Path(files[0]).read_text(encoding="utf-8") if files and files[0] != "-" \
        else sys.stdin.read()
    reasons = check(text, source)
    if reasons:
        print("FAIL"); [print(" -", r) for r in reasons]; return 1
    print("PASS"); return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
