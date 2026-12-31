# agent-ops-kit

[![CI](https://github.com/qq56111/agent-ops-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/qq56111/agent-ops-kit/actions/workflows/ci.yml)

**English** | [日本語](#日本語) — English first, Japanese below. / 英語を先に、日本語を後に併記しています。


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

**▶ Try the interactive demo (3 minutes, no account):** https://qq56111.github.io/agent-ops-kit/demo.html?src=github — report compression caught by the gate, a duplicate notification skipped by the ledger, and a pass releasing the next step's lock.

## The four failure modes it covers

| Part | The failure it prevents |
|---|---|
| `report_gate/` | **Silent compression.** A worker writes a detailed report; a relaying agent forwards a one-line summary; you decide on the summary. The gate enforces a 3-line head (summary / decision needed / recommendation) plus six detail slots, and a **retention check** (forwarded ÷ source ≥ 1.0) so detail cannot be dropped in transit. Folded (`<details>`) presentation keeps the chat readable — display folds, content doesn't. |
| `ledger/` | **Double notification.** Two monitors see the same event; you get pinged twice — or worse, a "smart" dedupe swallows a genuinely new event. The ledger (`claim -> done`, file-locked via `fcntl` on Unix / `msvcrt` on Windows) auto-skips **exact key matches only**; semantic duplicates are flagged for a human, never swallowed. Guard scripts decide; an agent wakes only when a condition is met, so quiet weeks cost zero tokens. |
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
no accounts. Linux, macOS, and Windows are supported — CI runs the
test suite on all three (Python 3.11–3.13; macOS on 3.12). Start with the report gate alone if that's your pain —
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

## Evidence

Aggregate counts from the live operation (report-gate runs, ledger cycles),
with counting method and limits: [docs/evidence.md](docs/evidence.md).
Self-reported, not externally verifiable — published as context, not proof.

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

---


## Concierge pilot (2 weeks, US$29)

The tools above are free and MIT-licensed. If you want the gate run for you
on one real workflow, I'm opening a 2-week concierge pilot: we fix pass
criteria up front, I check each deliverable before your next step runs, and
only a pass releases the permission or payment for the next step. Up to 10
gate checks, weekly audit report, full refund if no gate check ever runs.
Five teams at a time, max.
Prepay here: https://buy.stripe.com/8x2aEYb6gficdcd53B18c01
Questions: email cdmeta0714@gmail.com.
Commerce disclosure: [COMMERCE_DISCLOSURE.md](COMMERCE_DISCLOSURE.md)

---

## 日本語

**エージェントの失敗は、音を立てない。** 詳細な報告が中継で一行に
圧縮される。同じ通知が二回来る。先週の行き止まりを今週また試す。
新しいツールを勢いで入れてしまう。どれも例外は投げない。でも、
無人運用への信頼は少しずつ削れていく。

agent-ops-kitは、その静かな失敗を捕まえる統制層。モデルの外側に
置く小さな決定論的スクリプトとプレイブック集で、**ツール内部では
LLM APIを一切呼ばない**。スクリプトで決められることはスクリプトが
決め、決められないことは人間に渡す。勝手に推測しない。

机上の設計ではない。各部品は、日々の無人運用で実際に起きた失敗
への対策として生まれ、今もそこで使われている。

- `report_gate/` 報告ゲート: 冒頭3点（要するに／判断が必要なこと／
  推奨案）＋6スロット検査と、転送保持率>=1.0の機械検査。折りたたみは
  表示のみで、欠落は許さない。判断事項が詳細に埋もれて見落とされる
  事故を防ぐ。
- `ledger/` 二重監視台帳: claim→done、完全一致のみ自動スキップ、
  意味的重複は人間へフラグ。guard判定で条件成立時だけエージェントを
  起こすので、変化のない週はトークン消費ゼロ。
- `task_notes/` dead ends引き継ぎ: 原因3区分（恒久／一時／環境）で、
  一時的なレート制限を恒久的な「不可能」と誤認しない。最大3件・
  約300トークン、観測ログから常駐ルールへの自動昇格は禁止。
- `docs/adoption-vetting.md` 採用精査＋型吸収プレイブック: 一次資料、
  中継・保存先確認、版固定、クリーンルーム比較、限定試行。結論は
  「段階導入」「型だけ吸収して依存は入れない」「見送る」の三択で、
  見送りも成功として扱う。

すぐ試せる: `python3 tests/test_all.py` から。Python 3.9+、標準
ライブラリのみ、インストールもAPIキーも不要。部品ごとに独立して
使えるので、痛いところから1つだけ入れるのがおすすめ。

既存OSSとの重複・差分は英語READMEに正直に記載。単体部品なら成熟した
既存ツールの方が良い場合もある。このキットの価値は束ね方と境界線
——「スクリプトで決められることはスクリプトが、人間が決めることは
人間が、モデルは記録を静かに書き換えない」——にある。

このキットは完成品のスナップショットではなく、実運用に追随して
週次で更新される。運用側でルールやゲートが改善されたら、私的詳細を
合成例に置き換えた形でここへ反映される。変化のない週はコミット
なし。履歴に残るのは、実際に起きた改善と訂正そのもの。

ライセンスはMIT。部品も型も、自由に持っていって自分のものにしてほしい。


### 証拠（集計）

実運用の集計（報告ゲート実行回数、台帳サイクル）と数え方・限界は
[docs/evidence.md](docs/evidence.md)。自己申告であり外部検証はできない
ため、証拠ではなく文脈として公開している。

### コンシェルジュ・パイロット（2週間、US$29）

上記のツールはMITライセンスで無償です。実案件1工程について検収ゲートを
人手で回す2週間のコンシェルジュ・パイロットを募集します。合格基準を
事前に固定し、次工程が走る前に成果物を検収し、通過したときだけ次工程の
権限・決済を解放します。ゲート判定10件まで、週次監査レポート付き、
判定が1件も発生しなければ全額返金、同時5組まで。
申込（前払い）: https://buy.stripe.com/8x2aEYb6gficdcd53B18c01
ご質問は cdmeta0714@gmail.com へメールしてください。
特定商取引法に基づく表記: [COMMERCE_DISCLOSURE.md](COMMERCE_DISCLOSURE.md)
