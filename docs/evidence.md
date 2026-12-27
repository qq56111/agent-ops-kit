# Evidence from live operation (aggregates, as of 2026-12-27)

This kit was extracted from a daily unattended agent operation. The raw
logs of that operation are private, so they cannot be published — which
means the numbers below are **self-reported aggregates, not externally
verifiable proof**. They are published so readers can judge the scale
and shape of the operation, with the counting method stated, instead of
taking "extracted from real use" on faith. Treat them as a claim with a
method, not as an audit.

## Report gate

- Window: 2026-12-26 to 2026-12-27 (the gate-evidence log starts
  2026-12-26; earlier use was not logged in this form).
- 128 gate runs recorded as of 2026-12-27 19:17 JST: 77 PASS, 51 FAIL.
- A FAIL means a draft report was stopped and rewritten before sending
  (missing head lines, missing slots, unfolded delivery, retention
  below 1.0). The count includes self-checks and retries of the same
  report, so it is **not** a count of distinct reports and not a
  failure rate of the operation.
- Retention (forwarded ÷ source) was measured on 7 of those runs;
  the rest were first presentations with no source to compare against.

## Ledger (double-notification guard)

- Window: 2026-12-15 to 2026-12-27. The ledger is append-only: one
  row per state transition, so a completed key has two rows
  (`claimed`, then `done`) and a held key has one (`held`).
- 107 rows at the time of writing: 53 `claimed`, 53 `done`, 1 `held`.
- In other words, 53 notification keys went through the full
  claim → done cycle (53 × 2 rows), and 1 was held rather than sent. Exact-match
  duplicates were skipped by the ledger; semantic duplicates were
  flagged for a human, never auto-swallowed.

## What this does not show

- No external user, star, or fork counts are claimed here; the
  repositories are new (first published 2026-12-27).
- Aggregates cannot show that any single catch mattered. The synthetic
  examples and tests in this repository are the reproducible part;
  this page is context, not proof.
- Numbers will be refreshed on the weekly cadence when they change
  materially; weeks with no meaningful change produce no commit.

---

## 日本語

このキットは日々の無人エージェント運用から切り出したもの。元の運用
ログは私的なため公開できず、以下の数値は**外部から検証できる証拠では
なく、数え方を明記した自己申告の集計**である。「実運用から抽出した」
を鵜呑みにせず、規模と形を判断できるように公開する。

- 報告ゲート: 2026-12-26〜27 19:17 JST時点で128回記録（PASS 77／FAIL 51）。
  FAILは送信前に止めて書き直した回数で、自己点検と再試行を含むため、
  報告の件数でも運用の失敗率でもない。保持率を測ったのはうち7回。
- 二重監視台帳（二重通知の防止）: 2026-12-15〜27、追記型で状態遷移ごとに1行
  （完了キーはclaimed＋doneの2行、保留キーはheldの1行）。
  107行（claimed 53／done 53／held 1）で、53件の通知キーが
  claim→doneを完了し、1件は送らず保留された。完全一致の重複は
  台帳がスキップし、意味的重複は自動で飲み込まず人間へフラグする。
- 外部の利用者数・スター・フォークはここでは主張しない（リポジトリは
  2026-12-27公開の新しいもの）。再現できるのは合成例とテストの方で、
  このページは証拠ではなく文脈である。数値は実質的な変化がある週に
  週次で更新し、変化のない週はコミットしない。
