# agent-ops-kit

**Your agent doesn't fail loudly. It fails politely** — a report
quietly compressed in relay, a notification sent twice, a dead end
retried next week as if it were new, a shiny tool adopted on vibes.
None of these throw an exception. All of them cost you trust in the
system you left running unattended.

`agent-ops-kit` is the layer that catches those failures: small,
deterministic, dependency-free scripts and playbooks that sit
*outside* the model and check what it produces. **No LLM API calls
inside any tool.** If it can't be decided by a script, the kit says
so and hands the decision to a human — it never guesses on your
behalf.

Most agent tooling helps agents do more. This kit does the opposite
job: keeping an agent from running away, degrading through relay,
or bloating its own context. It was not designed on a whiteboard;
every part exists because the failure it prevents actually happened
in daily unattended operation, and each part is still in use there.

## The four failure modes it covers

| Part | The failure it prevents |
|---|---|
| `report_gate/` | **Silent compression.** A worker writes a detailed report; a relaying agent forwards a one-line summary; you decide on the summary. The gate enforces a 3-line head (summary / decision needed / recommendation) plus six detail slots, and a **retention check** (forwarded ÷ source ≥ 1.0) so detail cannot be dropped in transit. Folded (`<details>`) presentation keeps the chat readable — display folds, content doesn't. |
| `ledger/` | **Double notification.** Two monitors see the same event; you get pinged twice — or worse, a "smart" dedupe swallows a genuinely new event. The ledger (`claim -> done`, flock) auto-skips **exact key matches only**; semantic duplicates are flagged for a human, never swallowed. Guard scripts decide; an agent wakes only when a condition is met, so quiet weeks cost zero tokens. |
| `task_notes/` | **Repeated dead ends.** An agent hits a wall, the session ends, next week's agent hits the same wall. Notes record routes tried and dead ends with a cause class (permanent / transient / environment) — so a temporary rate limit is never mistaken for a permanent "impossible". Capped at 3 notes / ~300 tokens per bundle, and **never auto-promoted into standing rules**: observations stay observations until a human promotes them. |
| `docs/adoption-vetting.md` | **Adoption by enthusiasm.** Every week brings a new tool, skill, or MCP server. The playbook — primary sources, relay & storage check, version pinning, clean-room comparison, staged limited trials — ends in one of three honest outcomes: adopt in stages, absorb only the *pattern* ("type absorption") and skip the dependency, or walk away. A skip is a successful outcome, not a failed adoption. |

## Try it in one minute

```bash
python3 tests/test_all.py
python3 report_gate/report_gate.py examples/report-ok.md
python3 report_gate/report_gate.py --source worker-report.md forwarded-report.md
python3 ledger/ledger.py claim ledger.jsonl "job:item:2026-01-01:notify"
python3 task_notes/guard.py notes.jsonl --state state.json  # exit 0 = new dead ends since last run
```

Python 3.9+, standard library only. Nothing to install, no API keys,
no accounts. Unix-like systems only (`fcntl`); Windows is not
supported. Start with the report gate alone if that's your pain —
each part works independently, and adopting one piece at a time is
exactly how the kit itself recommends adopting things.

## Why not just use existing tools?

Honestly: for single parts, mature tools exist — structured-output
validators, agent-memory stores, idempotency keys, MCP security
scanners — and if you need exactly one part, use the mature
single-purpose tool. This kit does not replace them.

The difference is the bundle and the boundaries: retention-checked
relay (not just format validation), exact-match-only dedupe with
semantic duplicates left to humans (not similarity-based swallowing),
dead-end notes that refuse to become rules automatically (not
ever-growing memory), and vetting that ends in a staged trial or a
type-only absorption instead of an install. These boundaries are
the product. They encode one operating philosophy — *scripts decide
what scripts can decide; humans decide the rest; the model never
silently edits the record* — across the whole unattended loop.

## Living kit, weekly cadence

This is not a snapshot of a finished system; it's a working kit
that tracks a live operation. Updates are pushed on a weekly
cadence, following changes in the operation it was extracted from:
when a rule, gate, or playbook improves there, the improvement —
abstracted, with private details replaced by synthetic examples —
lands here. Weeks with no meaningful change produce no commit.
What you see in the history is what actually changed in practice,
including the corrections.

## Scope & support

These are harness parts, not a framework and not a security product.
The vetting playbook is a human decision process; it does not certify
that a tool is safe. Issues about the scripts' behavior are welcome;
requests to call specific LLM providers are out of scope by design —
the moment a checker needs a model, it stops being a checker.

## License

MIT (see `LICENSE`). Take the parts, take the patterns, make them
yours.

## Known limitations

- Retention is a character-count ratio, not semantic equivalence;
  padding can pass it. It catches silent compression, not rewriting.
- The ledger's semantic-duplicate flag is a record-only state
  (`flag` command); detecting semantic duplicates is left to humans
  or models, and flagged items are never auto-skipped.
- Claims do not expire. If a worker dies after `claim`, that key
  stays claimed until an operator edits the ledger.
- The ~300-token bundle cap is approximated as 1200 characters in
  `task_notes/bundle_check.py`; tokenizers differ.
- "No normative rules in task notes" is an operating convention,
  not mechanically enforced.
