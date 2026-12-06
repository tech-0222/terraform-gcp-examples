---
name: secret-scan
description: Commitまたはpushの前にgit-guardrails（Betterleaks）でAPIキー、トークン、パスワード、秘密鍵などを検査する。
allowed-tools: Bash
---

# Secret scan

初回は信頼できるgit-guardrailsクローンを固定版 `98b9f24ad9100653f97e7c5e2bf611e247c1672b` に切り替え、そのクローンで `python3 scripts/cli.py bootstrap` を実行する。続けて、このリポジトリでHookを導入する。

```bash
bash scripts/security/install-hooks.sh /absolute/path/to/git-guardrails
```

commit前は個別に `git add` したあと、次を実行する。

```bash
python3 scripts/security/guardrails.py staged
```

コミットメッセージとpushする各refはHookで検査する。履歴全体を手動で調べる場合は次を実行する。

```bash
python3 scripts/security/guardrails.py history
```

- 検査不能・検出ありの状態でcommit/pushしない。
- `--no-verify`、`SKIP`、Hookの削除で回避しない。
- 検出値そのものを会話やログへ転載しない。結果と、確認できた範囲で検出種別やファイル・行だけを報告する。
- 誤検出と思ってもallowlistへ勝手に追加しない。最小の除外案を示して確認を得る。
- 既にcommitしたSecretは削除だけで解決しない。利用停止・ローテーションを先に提案し、履歴改変は明示的な許可を得る。
