# pstack for VS Code GitHub Copilot

把 [pstack](https://github.com/cursor/plugins/tree/main/pstack)（Cursor plugin，作者 Lauren Tan）移植到 **VS Code GitHub Copilot（Copilot harness）** 的版本。內容是 59 個 Agent Skills、7 個 custom agent、一份 Cursor → Copilot 對照表（adapter skill），以及自動驗證。

- 上游版本：pstack `0.15.48`，commit [`b7b93c3`](https://github.com/cursor/plugins/tree/b7b93c36be9bcc36a74db438e0fd385d660bc559/pstack)（記在 [`port/UPSTREAM.json`](port/UPSTREAM.json)）
- 授權：MIT，保留原作者著作權聲明，見 [`LICENSE`](LICENSE)
- 目標環境：VS Code + GitHub Copilot，**Copilot harness**。Local harness 已棄用、2027 年 2 月移除，這個移植不依賴它（不用 prompt files、chat modes、handoffs、`agent/runSubagent`）。

## 安裝

需要 bash 與 python3（macOS、Linux、WSL 或 Git Bash）。

Git for Windows（`core.autocrlf=true`）會把文字檔 checkout 成 CRLF。這個修正之前的 clone 請重新 clone，或在 repo 根目錄執行 `git rm --cached -r . && git reset --hard`，讓檔案回到 LF。

```bash
git clone https://github.com/kisekitw/pstack-copilot.git
cd pstack-copilot

# 裝進某個專案（寫入 <專案>/.github/）
./install.sh project /path/to/your-project

# 或裝成使用者層級（寫入 ~/.copilot/，所有 workspace 都能用）
./install.sh user
```

安裝內容：

| 項目 | 專案層級 | 使用者層級 |
| --- | --- | --- |
| Skills（59 個 + adapter） | `.github/skills/` | `~/.copilot/skills/` |
| Custom agents（7 個） | `.github/agents/` | `~/.copilot/agents/` |
| 模型角色檔 | `.github/pstack-models.md` | `~/.copilot/pstack-models.md` |
| 常駐指示（加一段有標記的區塊） | `.github/copilot-instructions.md` | `~/.copilot/copilot-instructions.md` |

- 重新安裝會更新 skills，但**保留**你已有的 agent 檔與角色檔（裡面是 `/setup-pstack` 選的模型）。要覆蓋就加 `--force`。
- `--with-ts-instructions` 會多裝一個 `pstack-typescript.instructions.md`（`applyTo: '**/*.ts, **/*.tsx'`），讓 Copilot 碰到 TypeScript 自動套用 `typescript-best-practices`。上游是手動叫用，所以預設不裝。
- Windows 不用 bash 時，手動複製：`.github/skills/*` 和 `.github/agents/*.agent.md` 到上表位置，`.github/pstack-models.md` 一份，再把 `.github/copilot-instructions.md` 的內容貼進你的 instructions 檔。

## 開始使用

1. 開一個新的 Copilot chat（Copilot harness），輸入 `/`，應該看得到 `poteto-mode`、`setup-pstack` 等 skill。
2. 跑 `/setup-pstack`：問你推理預算，請你提供模型 ID（在任一 `.agent.md` 的 `model:` 後觸發自動完成即可看到你的方案可用的 ID），然後寫入各 agent 的 `model` / `reasoning-effort` 與角色檔。不跑也能用，所有 agent 會沿用當下 chat 的模型。
3. 做事：`/poteto-mode <目標>，完成條件是 <可判定的檢查>`。想讓它整段對話常駐，就在 agents 下拉選單選 **Poteto Mode**（取代 Cursor 的 Custom Mode）。
4. 不知道用哪個：`/poteto-help <問題>`。

## 結構

```
.github/
  skills/
    <59 個上游 skill>/          由 port/port.py 從上游產生，不要手改
    pstack-copilot-adapter/     Cursor 名稱 → Copilot 對照表（自動載入、不出現在 / 選單）
  agents/
    poteto-mode.agent.md        常駐模式（取代 Cursor Custom Mode）
    poteto-agent.agent.md       poteto-mode 的委派子代理
    comment-sicko.agent.md      no-comments 用的註解審查者（本文取自上游）
    pstack-worker.agent.md      swarm worker、驗證、機械式修改
    pstack-seat-{a,b,c}.agent.md  arena / interrogate 的多模型評審席位
  pstack-models.md              角色 → agent 對照（取代 ~/.cursor/rules/pstack-models.mdc）
  copilot-instructions.md       常駐指示區塊（install.sh 會合併進你的檔案）
  workflows/validate.yml        CI
port/
  UPSTREAM.json                 上游 repo、commit、版本
  port.py                       抓上游 → 產生 .github/skills 與 comment-sicko（--check 檢查是否過期）
  edits.py                      逐字替換清單（上游改字時會直接報錯，不會默默略過）
  overrides/setup-pstack/       整檔改寫的 setup-pstack
  allowlist.yml                 刻意保留的 Cursor 名稱與理由
scripts/validate                驗證腳本
templates/instructions/         選用的 TypeScript instructions
install.sh
```

## 改了什麼

| Cursor（上游） | Copilot（本移植） |
| --- | --- |
| `Task` 工具、`subagent_type`、`run_in_background` | 用自然語言要求委派（「Use the poteto-agent subagent to …」），Copilot 以內建 `task` 工具執行；要平行就在同一則訊息一次要求 |
| `subagent_type: "poteto-agent"` / `"comment-sicko"` | `.github/agents/` 的同名 custom agent |
| 每次呼叫指定模型 slug（`claude-opus-5-5-xhigh-fast` 等） | 模型寫在 agent 檔的 `model` 欄位；角色檔指定每個角色用哪個 agent。預設：程式／判斷 → `poteto-agent`，worker／驗證 → `pstack-worker`，多模型評審 → `pstack-seat-a/b/c` |
| 每次呼叫調整 reasoning level | agent 檔的 `reasoning-effort`，由 `/setup-pstack` 的預算決定，無法逐次調整 |
| `~/.cursor/rules/pstack-models.mdc` | `.github/pstack-models.md` 或 `~/.copilot/pstack-models.md` |
| `/setup-pstack` 偵測可用模型 | Copilot 沒有列模型的工具，改成請使用者提供模型 ID（整檔改寫，見 `port/overrides/`） |
| `.cursor/skills/`、`~/.cursor/skills/` | `.github/skills/`、`~/.copilot/skills/` |
| `AskQuestion` | 有提問工具就用（VS Code 的 `vscode/askQuestions`），沒有就純文字列選項 |
| `readonly: true` | 在指示中寫「不要改檔」，事後檢查 `git status` |
| `environment: "cloud"`、`cloud_base_branch` | 本機子代理，各自一個 git worktree |
| 恢復（resume）既有子代理 | 開新的子代理，把前一個的結果與分支貼進指示 |
| Custom Mode | **Poteto Mode** custom agent |
| poteto-mode 的 `icon`、`color`；typescript-best-practices 的 `paths` | 移除（不在 VS Code SKILL.md 欄位表內）；`paths` 改由選用的 `.instructions.md` 的 `applyTo` 取代 |
| 上游 agent 檔沒有 `tools` 欄位（不限制工具） | 本移植的 delegate agent 與 Poteto Mode 用 `tools: ['*']`，MCP、瀏覽器等工具照常可用。`comment-sicko` 維持 `['read', 'search', 'edit', 'execute']` |
| 指向上游 `docs/guide/`、`README.md` 的相對連結 | 改成指向上游固定 commit 的 GitHub 網址（guide 沒有隨附） |

完整對照在 [`pstack-copilot-adapter`](.github/skills/pstack-copilot-adapter/SKILL.md)。每一處改動都在 [`port/edits.py`](port/edits.py)，可以逐條審。

## 沒有對應的功能

遇到這些步驟時，skill 會在回覆中寫一行「Skipped in VS Code Copilot: …」然後繼續，或改用下表的替代做法。

| Cursor 功能 | 狀況 |
| --- | --- |
| `/loop`（定時喚醒 chat） | 無對應。改成在同一個 session 內反覆執行，用 `gh run watch`、`watch-pr` 或終端機 `sleep` 等待；必須結束時依 Pause safely playbook 留下檢查點 |
| Cursor cloud agents、Project workers | 無對應。改成本機子代理 + 各自的 git worktree |
| Cursor Automations（含 `automations/benny`） | 無對應，benny 沒有移植 |
| `make-bot-ui` skill（用 Grok Bot 的 webhook routine：`update_state`、`SendToUser`） | 無對應。skill 保留，內文開頭加了 Cursor-only 標註，agent 會回報略過 |
| `watch-pr`（`#!/usr/bin/env bun`） | 不是 Cursor 專屬，但需要安裝 Bun。沒有 Bun 時改用 `gh pr checks <pr> --watch`、`gh run watch` |
| `/deslop`、`control-ui`、`control-cli`（`cursor-team-kit`） | 沒有隨附。改為自行審查 diff 的 AI 味；UI/CLI 驗證改用 `/create-verification-skill` 產生的 `verify-*` skill |
| `/create-skill` | 改用 **Chat: Open Customizations → Skills → New Skill** 或手寫 |
| 對話紀錄（`agent-transcripts/`） | VS Code 沒有公開文件化的轉錄檔位置。`recall`、`automate-me`、`session-pickup`、`eval`、`show-me-your-work` 改為請使用者用 **Chat: Export Chat...** 匯出，否則跳過該步驟；`worktree-audit.sh` 的 LAST_CHAT 欄會顯示 `-` |
| Bugbot | Bugbot 留在 GitHub PR 上的留言就是一般 review thread，babysit 照常分流（Copilot code review 留言也一樣）；需要啟動或設定 Bugbot 的步驟會略過 |
| 子代理再開子代理（巢狀） | VS Code 只為已棄用的 Local harness 記載巢狀（預設關閉），所以 arena / swarm / interrogate 一律從主 chat 發起，子代理自己做完不再委派 |
| 多廠商模型評審 | 取決於你的 Copilot 方案有哪些模型；`/setup-pstack` 會盡量讓三個席位來自不同廠商，否則明說評審不夠多元 |

## 驗證

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml skills-ref
scripts/validate --strict      # 檢查 skills / agents / instructions / 角色檔 / Cursor 殘留 / 連結 / 授權
python3 port/port.py --check   # 確認 .github/skills 與重新從上游產生的結果一致
```

`scripts/validate` 檢查：

1. 每個 `SKILL.md` 的 YAML frontmatter 能解析，`name` 等於資料夾名、符合字元與 64 字限制，`description` 不超過 1024 字，欄位只用 VS Code 文件或 Agent Skills 規格有記載的；並呼叫官方參考實作 [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) 的驗證（VS Code 擴充欄位 `user-invocable`、`disable-model-invocation` 等先排除，因為官方規格不認得它們）。
2. 每個 `.agent.md` 只用 VS Code custom agent reference 為 Copilot harness 記載的欄位（拒絕 `handoffs`、`agents`、`argument-hint`、`advancedOptions`、`infer`），`tools` 只用 Copilot 別名或 `<namespace>/<tool>`。
3. `*.instructions.md` 只用 `name`、`description`、`applyTo`。
4. 角色檔的角色名稱正確、引用的 agent 都存在；skill 裡提到的 agent 也都存在。
5. `.github/` 內沒有殘留 Cursor 專屬名稱（`Task`、`subagent_type`、`.cursor/`、`/loop`、Bugbot、`cursor-team-kit`、模型 slug 等），除非該行寫明 `Cursor-only`，或列在 [`port/allowlist.yml`](port/allowlist.yml) 並附理由；過期的 allowlist 項目也會報錯。
6. 所有相對 Markdown 連結與反引號內的相對檔案路徑都存在。
7. `LICENSE` 保留上游 MIT 全文與著作權。

GitHub Actions（[`.github/workflows/validate.yml`](.github/workflows/validate.yml)）在每次 push 與 PR 跑上述兩個指令，並實際跑一次 `install.sh`（專案與使用者層級）確認安裝結果。

## 更新上游

改 `port/UPSTREAM.json` 的 `commit` 與 `version`，跑 `python3 port/port.py`。上游改了措辭導致某條替換對不上時，port 會直接失敗並指出是哪一條，修 `port/edits.py` 後重跑，再跑驗證。

## 仍需在真實 VS Code + Copilot 中確認

下列項目文件沒有給出答案，只能實際操作確認：

- 子代理同時執行的上限（VS Code 文件沒寫數字；被拒時 skill 會分批執行）。
- Copilot harness 中 `vscode/askQuestions` 是否可用（skill 已有純文字備案）。
- 你的 Copilot 方案能選哪些模型、各模型支援哪些 `reasoning-effort` 值。
- 子代理是否會遵守「先讀 worker.md／SKILL.md」等指示，以及 `poteto-mode` 整套流程的實際效果。
- `pstack-copilot-adapter`（`user-invocable: false`）是否會在需要時被自動載入；`copilot-instructions.md` 已明確要求讀它，作為備案。

## 致謝

pstack 由 Lauren Tan 撰寫，原始碼在 [github.com/cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack)，MIT 授權。本 repo 只做 Copilot 相容性移植；skill 內容的設計與文字屬於原作者。
