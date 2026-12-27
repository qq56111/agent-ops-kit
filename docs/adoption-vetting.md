# Adoption vetting & type absorption (playbook)

Every week, something new wants into your agent's standing
configuration: a tool, a skill, an MCP server, a method from a
viral post. Each one arrives with a demo and a promise. Almost none
arrive with an answer to the only questions that matter: *where does
my data go, what breaks when this changes, and how do I get out?*

This playbook is how those candidates get evaluated before they
touch anything standing. It is a decision process, not an automatic
security verdict — and its most important feature is that **"no" is
a first-class outcome**. In practice, most candidates end as a skip
or a type-only absorption, and the operation gets better anyway,
because the pattern was the valuable part all along.

The payoff compounds: every vetting leaves a record, every trial
leaves a judgement date, and nothing accumulates silently. Your
configuration stays small enough to understand — which is the whole
point of having an agent you can leave unattended.

## Vetting checklist
1. **Primary sources first.** Read the official repo/docs, not summaries.
2. **Relay & storage.** Who operates any relay server, and where does
   data pass through or rest? If unknown, say unknown.
3. **Pin versions.** No floating "latest". New features default OFF.
4. **Static scan, human verdict.** Run a scanner if available, but
   never decide by score alone.
5. **Clean-room comparison.** When a verdict would change operations,
   have a second model/agent judge from primary sources only, without
   your accumulated notes, and compare conclusions.
6. **Limited trial.** Smallest scope, read-only first, explicit stop
   conditions, a judgement date. Writes need per-item approval.
7. **Further-use obligation.** When a trial ends -- success, failure,
   or inconclusive -- always propose the next use: widen, transfer,
   combine, or state why there is none. A good trial widens in stages;
   it never auto-continues or silently expands.
8. **Sensitive data boundary.** Secrets, unpublished drafts, and
   private material never go to free tiers or third-party relays.

## Type absorption
Often the right answer is not installing the thing. Extract the
*pattern* (the "type"): the decision rule, the checklist, the failure
mode it prevents. Absorb that into your own playbook, default OFF,
locally triggered, and skip the dependency. A skip or a type-only
absorption is a successful outcome, not a failed adoption.

Before absorbing a pattern that touches standing rules, run a
contradiction check against those rules (another model is fine;
give it the pattern abstractly, not your private configuration).

## What a good verdict looks like
Every vetting ends with a written verdict a stranger could audit:
what was checked, what the merits and demerits are, what would have
to change to revisit it, and — if adopted — the trial scope, stop
conditions, and judgement date. If a trial performs well, widen it
in stages; the first trial is never the end of the story, and its
report always proposes the next use. That discipline is what turns
a pile of adopted tools into an operation that stays coherent.
