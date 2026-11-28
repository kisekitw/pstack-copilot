---
name: pstack-copilot-adapter
description: Maps Cursor names in pstack skills (Task, subagent_type, model slugs, AskQuestion, ~/.cursor paths, /loop, Bugbot, cursor-team-kit) to their VS Code GitHub Copilot equivalents, and says which Cursor-only steps to skip. Use whenever you run any pstack skill (poteto-mode, arena, swarm, interrogate, how, teach, recall, and the rest) in VS Code Copilot and it names a Cursor tool, field, path, or feature.
user-invocable: false
---

# pstack in VS Code GitHub Copilot

pstack was written for Cursor. This port already rewrote most Cursor names in the skills. When a pstack skill or playbook still names a Cursor tool, field, path, or feature, map it with the tables below. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

This targets the Copilot harness in VS Code. The Local harness is deprecated and is removed in February 2027, so nothing here relies on prompt files, chat modes, handoffs, or `agent/runSubagent`.

## Tools

| Cursor | VS Code Copilot |
| --- | --- |
| `Task` (start a subagent) | Ask for delegation in plain words, such as "Use the poteto-agent subagent to ...". Copilot runs it with its native `task` tool. Do not write tool arguments. |
| `AskQuestion` | An ask-questions tool if the session offers one (in VS Code it is `vscode/askQuestions`). Otherwise ask in plain text with numbered options. |
| Open a todolist | Copilot's `todo` tool. |
| Run another pstack skill (`/name` or "the **name** skill") | Read `../<name>/SKILL.md` from this folder and follow it. When the user should type it, write `/<name>`. |
| `Grep`, `Glob` | The `search` tools, or `rg` in the terminal. |

## Subagent fields

| Cursor | VS Code Copilot |
| --- | --- |
| `subagent_type: generalPurpose` | A plain subagent, with no custom agent named. It runs on the chat's model. |
| `subagent_type: "poteto-agent"`, `"comment-sicko"` | The custom agents of the same name in `.github/agents/` or `~/.copilot/agents/`. |
| `model: <cursor slug>` | Never passed per call. A custom agent's `model` field picks its model. Each role names an agent in the roles file (below). |
| Reasoning level per call | Not settable per call. The agent's `reasoning-effort` field sets it. |
| `readonly: true` | Say "do not edit files" in the brief and check `git status` afterward. Instructions alone do not enforce it. |
| `environment: "cloud"` | Omit. Subagents run locally. When workers write, give each its own git worktree and name it in the brief. |
| `cloud_base_branch: <b>` | Tell the worker to check out `<b>` in its worktree first. |
| `run_in_background: true` | Omit. Ask for independent subagents together in one message. |
| `resume` | Start a fresh subagent and paste the earlier result and branch into its brief. |
| `is_background`, `file_attachments` | Omit. List file paths in the brief. |

## Limits

- Do not rely on a subagent starting another subagent. VS Code documents nesting only for the deprecated Local harness (off by default). Run `arena`, `swarm`, and `interrogate` fan-outs from the main chat. A delegate that cannot start a subagent owns its diff directly.
- VS Code documents no fixed limit on parallel subagents. If the host rejects a delegation because of a concurrency limit, run the remaining workers in batches and say so.
- `../poteto-mode/scripts/watch-pr/watch-pr` starts with `#!/usr/bin/env bun` and installs its dependency with `bun install`. With no `bun` on the machine, use `gh pr checks <pr> --watch` and `gh run watch` instead, and say so.
- Every subagent makes its own model requests and spends the user's Copilot usage. `chat.subagents.showCreditUsage` shows it per subagent.

## Models and roles

| Cursor | VS Code Copilot |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | The pstack model roles file: `.github/pstack-models.md` in the project, else `~/.copilot/pstack-models.md`. It is not loaded automatically, so read it when a skill needs a role. |
| `claude-opus-*-xhigh-fast` (code, prose, judgment) | `poteto-agent` |
| `claude-opus-*-high-fast`, `*-medium-fast` (workers, verification, mechanical edits) | `pstack-worker` |
| Panel seats (`claude-fable-*`, `claude-opus-*`, `gemini-*`) | `pstack-seat-a`, `pstack-seat-b`, `pstack-seat-c` |
| `auto`, `inherit-parent` | A plain subagent on the chat's model. |
| A seat's vendor | The vendor of its agent's `model`. An agent with no `model` runs on the chat's model. |

`/setup-pstack` writes the roles file and fills in each agent's `model` and `reasoning-effort`.

## Paths

| Cursor | VS Code Copilot |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.github/skills/`, `~/.copilot/skills/` |
| `.cursor/rules/*.mdc`, always applied | `.github/copilot-instructions.md` or `AGENTS.md` |
| `.cursor/rules/*.mdc` with globs | `.github/instructions/*.instructions.md` with `applyTo` |
| `~/.cursor/plugins/.../skills/poteto-mode/SKILL.md` | `.github/skills/poteto-mode/SKILL.md`, else `~/.copilot/skills/poteto-mode/SKILL.md` |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | No documented location. Use chats the user exports with **Chat: Export Chat...**, or skip the step. |
| `https://github.com/cursor/plugins/blob/.../pstack/docs/...` | Upstream guide pages. They are not installed. Give the user the URL. |

## Cursor-only features

When a step needs one of these, put one line in your reply, `Skipped in VS Code Copilot: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry.

| Cursor | VS Code Copilot |
| --- | --- |
| `/loop` | Nothing wakes a finished chat. Keep iterating in the session until the check passes, with a blocking watcher (`gh run watch`, `gh pr checks <pr> --watch`, or `../poteto-mode/scripts/watch-pr/watch-pr`, which needs Bun) or a terminal `sleep` re-check. If the session must end, write a checkpoint per the Pause safely playbook. |
| Custom Mode for `/poteto-mode` | The **Poteto Mode** custom agent in the agents dropdown. |
| Cursor cloud agents, Project workers | Local subagents, each in its own git worktree. Skip steps that need the cloud agent itself (its dashboard, its own machine). |
| Cursor Automations | Skip with the line. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads. Triage them, and Copilot code review comments, per the Babysit playbook. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check. |
| `/deslop` (`cursor-team-kit`) | Review the diff for AI slop yourself before commit. |
| `control-ui`, `control-cli` (`cursor-team-kit`) | The project's `verify-*` skill from **create-verification-skill**, or a named driver. |
| `/create-skill` | **Chat: Open Customizations** → Skills → New Skill, or write the folder by hand in the Agent Skills format. |
| Plan Mode | VS Code's built-in Plan agent. |
| `make-bot-ui` skill (Grok Bot webhook routines: `update_state`, `SendToUser`) | Skip with the line. VS Code Copilot has no webhook routines. |
