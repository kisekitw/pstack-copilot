# pstack for Claude Code

把 [pstack](https://github.com/cursor/plugins/tree/main/pstack)（Cursor plugin，作者 Lauren Tan）移植到 **Claude Code**（Anthropic 的 CLI 與 IDE 擴充）的版本。內容是上游全部 skills、playbooks、principles、agents，加上一份 Cursor → Claude Code 對照表（adapter skill），以及自動驗證。

- 上游版本：pstack `0.15.48`，commit [`b7b93c3`](https://github.com/cursor/plugins/tree/b7b93c36be9bcc36a74db438e0fd385d660bc559/pstack)（記在 [`port/UPSTREAM.json`](port/UPSTREAM.json)）
- 授權：MIT，保留原作者著作權聲明，見 [`LICENSE`](LICENSE)
- 目標環境：Claude Code。文件以 2026-11-28 抓到的官方頁為準（`https://docs.anthropic.com/en/docs/claude-code/...` 與 `https://code.claude.com/docs/en/...` 是同一份文件；下面連結用 code.claude.com，因為抓下來的頁面自己這麼索引）。

## 安裝

需要 bash 與 python3（macOS、Linux、WSL 或 Git Bash）。

Git for Windows（`core.autocrlf=true`）會把文字檔 checkout 成 CRLF。`.gitattributes` 把這個 repo 定成 LF。這個修正之前的 clone 請重新 clone，或在 repo 根目錄執行 `git rm --cached -r . && git reset --hard`，讓檔案回到 LF。`install.sh` 讀 `port/SKILLS.txt` 時仍會去掉 `\r`。

這個移植目前在 [kisekitw/pstack-copilot](https://github.com/kisekitw/pstack-copilot) 的分支 `pstack-claude`（建立 `kisekitw/pstack-claude` 私有 repo 時，GitHub token 回 `Resource not accessible by integration`）。不要把它合併進該 repo 的 `main`：`main` 是 VS Code Copilot 移植。

```bash
git clone -b pstack-claude https://github.com/kisekitw/pstack-copilot.git pstack-claude
cd pstack-claude

# 裝進某個專案（skills/agents 寫入 <專案>/.claude/，指示區塊合併進 <專案>/CLAUDE.md）
./install.sh project /path/to/your-project

# 或裝成使用者層級（寫入 ~/.claude/，所有專案都能用）
./install.sh user
```

安裝內容：

| 項目 | 專案層級 | 使用者層級 |
| --- | --- | --- |
| Skills（上游全部 + adapter） | `.claude/skills/` | `~/.claude/skills/` |
| Subagents | `.claude/agents/` | `~/.claude/agents/` |
| 模型角色檔 | `.claude/pstack-models.md` | `~/.claude/pstack-models.md` |
| 常駐指示（加一段有標記的區塊） | `CLAUDE.md` | `~/.claude/CLAUDE.md` |

- 重新安裝會更新 skills，但**保留**你已有的 agent 檔與角色檔（裡面是 `/setup-pstack` 選的模型）。要覆蓋就加 `--force`。
- `--with-ts-instructions` 會多裝 `.claude/rules/pstack-typescript.md`（`paths: **/*.ts`, `**/*.tsx`），讓 Claude 碰到 TypeScript 時讀 `typescript-best-practices`。上游是手動叫用，所以預設不裝。
- `install.sh` 複製文字檔時也會去掉行尾 CR。
- 不產生 `.claude/commands/`。Claude Code 把 skill 當成 slash command，輸入 `/poteto-mode` 就會跑。

## 開始使用

1. 開一個 Claude Code session，輸入 `/`，應該看得到 `poteto-mode`、`setup-pstack` 等 skill。`disable-model-invocation: true` 的 skill 不會被 Claude 自己啟動，但你打 `/name` 會跑。`pstack-claude-adapter` 是 `user-invocable: false`，不出現在選單，Claude 需要時會自己讀。
2. 跑 `/setup-pstack`：問你 effort 預算，請你用 `/model` 確認帳號真正能選的別名（`opus`、`sonnet`、`haiku`，以及你確認有的 `fable` 或完整 model id），然後寫入各 agent 的 `model` / `effort` 與角色檔。不跑也能用：出廠預設是 `poteto-agent` → `opus`、`pstack-worker` → `sonnet`、三個席位 → `opus` / `sonnet` / `haiku`。
3. 做事：`/poteto-mode <目標>，完成條件是 <可判定的檢查>`。想讓它整段對話常駐，用 `claude --agent poteto-mode`，或在 `.claude/settings.json` 設 `"agent": "poteto-mode"`。
4. 不知道用哪個：`/poteto-help <問題>`。

## 結構

```
.claude/
  skills/
    <上游每個 skill>/            由 port/port.py 從上游產生，不要手改
    pstack-claude-adapter/       Cursor 名稱 → Claude Code 對照表（不出現在 / 選單）
  agents/
    poteto-mode.md               常駐 session agent（claude --agent poteto-mode）
    poteto-agent.md              poteto-mode 的委派子代理
    comment-sicko.md             no-comments 用的註解審查者（本文取自上游）
    pstack-worker.md             swarm worker、驗證、機械式修改
    pstack-seat-{a,b,c}.md       arena / interrogate 的席位（Claude 模型家族，不是多廠商）
  pstack-models.md               角色 → agent 對照
CLAUDE.md                        常駐指示區塊（install.sh 會合併進你的檔案）
port/                            UPSTREAM.json、port.py、edits.py、overrides、allowlist.yml
scripts/validate                 驗證腳本
templates/rules/                 選用的 TypeScript path rule
install.sh
```

## Cursor → Claude Code

完整對照在 [`pstack-claude-adapter`](.claude/skills/pstack-claude-adapter/SKILL.md)。每一處改動都在 [`port/edits.py`](port/edits.py)。下表的「文件」是這次移植抓過的官方頁。

| Cursor | Claude Code | 文件 |
| --- | --- | --- |
| `.cursor/skills/`、`~/.cursor/skills/` | `.claude/skills/<name>/SKILL.md`、`~/.claude/skills/` | [skills](https://code.claude.com/docs/en/skills) |
| `/skill-name` | 同一個 `/name`。Skill 就是 slash command。不另做 `.claude/commands/` | 同上；`/docs/.../slash-commands` 會開到同一頁 |
| `disable-model-invocation: true` | 支援。Claude 不會自己叫，你打 `/name` 仍會跑 | 同上 |
| `user-invocable: false` | 支援。從 `/` 選單隱藏，打 `/name` 也不跑 | 同上 |
| `paths`（skill） | 保留。Claude Code 的 skill 欄位有 `paths` | 同上 |
| `Task` 工具、`subagent_type` | `Agent` 工具，`subagent_type` 設成 agent 的 `name`（或內建 `general-purpose`） | [sub-agents](https://code.claude.com/docs/en/sub-agents)、[tools](https://code.claude.com/docs/en/tools-reference) |
| 子代理再開子代理 | **可以**。預設最多在主對話下面三層。`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` 關掉。worker、席位、comment-sicko 的 `disallowedTools` 含 `Agent` | [sub-agents](https://code.claude.com/docs/en/sub-agents)（Let subagents spawn their own subagents） |
| 每次呼叫的模型 slug | 檔案裡的 `model`：`sonnet` / `opus` / `haiku` / `fable` / 完整 id / `inherit`。單次呼叫只能覆寫成別名，不能傳完整 id | 同上 |
| reasoning level | `effort`：`low` `medium` `high` `xhigh` `max`（模型實際接受哪些要看模型）。沒有逐子代理的 extended thinking 開關，子代理繼承主對話的 thinking | 同上；skill 的 `effort` 見 [skills](https://code.claude.com/docs/en/skills) |
| `AskQuestion` | 主對話的 `AskUserQuestion`。子代理拿不到這個工具 | [tools](https://code.claude.com/docs/en/tools-reference) |
| todolist | `TaskCreate` / `TaskGet` / `TaskList` / `TaskUpdate`。`TodoWrite` 只在 `CLAUDE_CODE_ENABLE_TASKS=0`。較新的模型預設沒有這些工具，要 `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` | 同上（Task tool availability） |
| `Grep` / `Glob` | 同名工具。macOS、Linux、WSL 的主對話預設沒有，改走 `Bash`。子代理仍可能拿到 | 同上 |
| `readonly: true` | 簡報寫「不要改檔」，事後看 `git status`。要硬擋就把 `Edit` / `Write` 放進 `disallowedTools` | [sub-agents](https://code.claude.com/docs/en/sub-agents) |
| `environment: cloud`、各自的機器 | 沒有 Cursor cloud agent。平行寫檔時在 Agent 呼叫上傳 `isolation: worktree`（worktree 從預設分支長出來，不是從父對話的 HEAD） | 同上 |
| 恢復子代理 | 可以。請 Claude resume；它用 `SendMessage` 接到同一個子代理 | 同上、[sessions](https://code.claude.com/docs/en/sessions) |
| Custom Mode | `claude --agent poteto-mode`，或 settings 的 `agent` | [settings](https://code.claude.com/docs/en/settings)、[sub-agents](https://code.claude.com/docs/en/sub-agents) |
| `~/.cursor/rules` | `CLAUDE.md` / `~/.claude/CLAUDE.md`；路徑規則用 `.claude/rules/*.md` 的 `paths` | [memory](https://code.claude.com/docs/en/memory) |
| `/loop` | Claude Code 自己的 `/loop`（session 還開著才會跑；`disable-model-invocation: true` 的 skill 不會被排程觸發執行） | [scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks) |
| 對話紀錄 | `~/.claude/projects/<encoded-cwd>/*.jsonl`，子代理在 `<session>/subagents/`。格式是內部的、會變；要穩定讀法用 `/export` | [sessions](https://code.claude.com/docs/en/sessions)、[directory](https://code.claude.com/docs/en/claude-directory) |
| hooks | 在 `settings.json` 的 `hooks`，或 skill / agent frontmatter。這個移植沒有附 hook | [hooks](https://code.claude.com/docs/en/hooks) |

## 沒有對應的功能

遇到這些步驟時，skill 會在回覆中寫一行「Skipped in Claude Code: …」然後繼續。

| Cursor 功能 | 狀況 |
| --- | --- |
| 多廠商席位（Gemini、GPT、Grok…） | 做不到。席位只在 `opus` / `sonnet` / `haiku` /（你確認有的）`fable` 之間換家族。arena 的「不同廠商裁判」改成「不同 model 家族」 |
| Cursor cloud agents、Project workers | 無對應。本機子代理 + `isolation: worktree`。不要拿 Claude 的 cloud session 或 Desktop scheduled task 充數 |
| Cursor Automations | 無對應。`/schedule` 是另一個產品 |
| `/deslop`、`control-ui`、`control-cli`（`cursor-team-kit`） | 沒有隨附。改為自行審查 diff；UI/CLI 驗證改用 `/create-verification-skill` 產生的 `verify-*` skill |
| `/create-skill` | 手寫 `.claude/skills/<name>/SKILL.md` |
| Bugbot 的啟動與設定 | PR 上已有的 Bugbot 留言照常分流；要去打開或設定 Bugbot 的步驟略過 |
| Canvas | 無對應。`Artifact` 工具不是 Cursor canvas |
| `make-bot-ui` | 保留上游正文，但標成 **在 Cursor 宿主以外不能用**（Grok Bot 的 webhook routine、`update_state`、`SendToUser`）。被叫到就停 |
| `watch-pr`（`#!/usr/bin/env bun`） | 不是 Cursor 專屬，但需要 Bun。沒有 Bun 時改用 `gh pr checks <pr> --watch` 或 `gh run watch` |

`poteto-mode`、`poteto-agent`、`pstack-worker`、三個席位**不寫** `tools` 欄位，所以繼承子代理可用的全部工具（含 MCP）。Claude Code 沒有 Copilot 那種 `tools: ['*']`。`comment-sicko` 維持明確的工具清單，沒有 `Agent`。

## 驗證

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml skills-ref
scripts/validate --strict      # skills / agents / rules / 角色檔 / Cursor 與 Copilot 殘留 / 連結 / 授權 / LF
scripts/test-validate          # 每種錯誤注入一次，確認驗證腳本抓得到
python3 port/port.py --check   # 確認 .claude/skills 與重新從上游產生的結果一致
```

GitHub Actions（[`.github/workflows/validate.yml`](.github/workflows/validate.yml)）在每次 push 與 PR 跑上述指令，並實際跑 `install.sh`（專案、使用者，以及一份 CRLF 的 `SKILLS.txt`）。

## 更新上游

改 `port/UPSTREAM.json` 的 `commit` 與 `version`，跑 `python3 port/port.py`。上游改了措辭導致某條替換對不上時，port 會直接失敗並指出是哪一條，修 `port/edits.py` 後重跑，再跑驗證。

## 推論，不是文件寫死的

- 出廠把 `effort: high`（worker 是 `medium`）寫進 agent 檔。文件列出這些等級，但也說「模型實際接受哪些要看模型」。`/setup-pstack` 會改成你確認過的等級。
- 子代理的 `tools` 清單裡寫了 `Grep` 和 `Glob`。文件說主對話在 Linux 上預設沒有它們，但子代理仍可能拿到；清單裡只要有一個工具對得上，通常就不會因為其餘名字而拒絕啟動。這一點是從「全部對不上才失敗」那段推論的。
- `name` 必須等於資料夾名是這個移植的規則。文件說 frontmatter `name` 和資料夾名都可以當成指令，兩者不同會變成兩個指令。

## 仍需在真實 Claude Code 裡確認

- 你的帳號 `/model` 裡有沒有 `fable`、完整 id，以及每個模型的 `/effort` 有哪些等級。
- 預設的 `opus` / `sonnet` / `haiku` 在你的供應商（Bedrock、Vertex、Foundry、gateway）上解析成哪一版。
- 巢狀子代理在你這版的實際深度，以及同時 20 個的上限會不會先被用量擋住。
- `poteto-mode` 當 session agent 時，會不會真的先讀 skill 再做事。
- JSONL 轉錄檔的欄位（文件明說格式會變）。

## 致謝

pstack 由 Lauren Tan 撰寫，原始碼在 [github.com/cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack)，MIT 授權。本 repo 只做 Claude Code 相容性移植；skill 內容的設計與文字屬於原作者。
