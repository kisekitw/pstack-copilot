---
name: pstack-claude-adapter
description: >
  Maps Cursor names in pstack skills (Task, subagent_type, model slugs,
  AskQuestion, ~/.cursor paths, /loop, Bugbot, cursor-team-kit, canvas) to
  their Claude Code equivalents, and says which Cursor-only steps to skip.
  Use whenever you run any pstack skill (poteto-mode, arena, swarm,
  interrogate, how, teach, recall, and the rest) in Claude Code and it names
  a Cursor tool, field, path, or feature.
user-invocable: false
---

# pstack in Claude Code

pstack was written for Cursor. This port already rewrote most Cursor names in the skills. When a pstack skill or playbook still names a Cursor tool, field, path, or feature, map it with the tables below. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Skills are slash commands. Type `/name`. This port does not generate `.claude/commands/` wrappers. A skill with `disable-model-invocation: true` still runs when you type `/name`; Claude will not start it on its own. A skill with `user-invocable: false` (this adapter) is hidden from the `/` menu.

Doc sources, fetched for this port: [skills](https://code.claude.com/docs/en/skills) (also served at `https://docs.anthropic.com/en/docs/claude-code/skills`; the slash-commands URL serves this same page), [subagents](https://code.claude.com/docs/en/sub-agents), [tools](https://code.claude.com/docs/en/tools-reference), [memory](https://code.claude.com/docs/en/memory), [directory](https://code.claude.com/docs/en/claude-directory), [settings](https://code.claude.com/docs/en/settings), [hooks](https://code.claude.com/docs/en/hooks), [scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks), [sessions](https://code.claude.com/docs/en/sessions).

## Tools

| Cursor | Claude Code |
| --- | --- |
| `Task` (start a subagent) | The `Agent` tool. Set `subagent_type` to the subagent `name` (`poteto-agent`, `pstack-worker`, `pstack-seat-a`, `pstack-seat-b`, `pstack-seat-c`, `comment-sicko`) or the built-in `general-purpose`. An Agent call that omits `subagent_type` fails when no general-purpose fallback exists. |
| `AskQuestion` | `AskUserQuestion` in the main conversation. It is removed from every subagent, so a subagent puts the decision in its report. |
| Open a todolist | `TaskCreate`, `TaskGet`, `TaskList`, and `TaskUpdate` when the session has them. `TodoWrite` only when `CLAUDE_CODE_ENABLE_TASKS=0`. On models that have neither, keep the list in the reply. See the task-tool note below. |
| `Grep`, `Glob` | `Grep` and `Glob` when the session has them. On macOS, Linux, and WSL the main conversation leaves them out by default and searches with `Bash` (`grep` / `find`, embedded `ugrep` / `bfs`). A subagent can still receive `Grep` and `Glob`. |
| `Read`, `Edit` / `StrReplace`, `Write`, `Shell` | `Read`, `Edit`, `Write`, `Bash`. |
| `WebFetch`, `WebSearch` | `WebFetch`, `WebSearch`. |
| Run another pstack skill (`/name` or "the **name** skill") | The `Skill` tool, or read `../<name>/SKILL.md` and follow it. When the user should type it, write `/<name>`. |
| Resume a subagent | Ask to resume it. Claude Code continues that subagent's conversation (`SendMessage` to its id or name). |

## Subagent fields

| Cursor | Claude Code |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: general-purpose`, or omit a custom name and pass `model: inherit`. |
| `subagent_type: "poteto-agent"`, `"comment-sicko"` | The same `name` in `.claude/agents/` or `~/.claude/agents/`. Files are `<name>.md`, not `*.agent.md`. |
| `model: <cursor slug>` | Not a Cursor slug. The subagent file's `model` is `sonnet`, `opus`, `haiku`, `fable`, a full Claude model id, or `inherit`. On an Agent call you may pass only an alias (`sonnet`, `opus`, `haiku`, `fable`), which overrides the file for that spawn. A full id on the call is not accepted. |
| Reasoning level per call | The file's `effort` (`low`, `medium`, `high`, `xhigh`, `max`; which values the model accepts depends on the model). You may also pass `effort` on that Agent call (Claude Code v2.1.292 or later). `CLAUDE_CODE_EFFORT_LEVEL` overrides both. There is no per-subagent extended-thinking setting; subagents inherit the main conversation's thinking configuration. |
| `readonly: true` | Say "do not edit files" in the brief and check `git status` afterward. For a hard block, `disallowedTools` includes `Edit` and `Write`. Instructions alone do not enforce it. |
| `environment: "cloud"` | Omit. There is no Cursor cloud agent here. When workers write in parallel, pass `isolation: worktree` on those Agent calls. The worktree branches from the repository's default branch, not from the parent `HEAD`, so name the branch or SHA to check out. |
| `cloud_base_branch: <b>` | Tell the worker to check out `<b>` in its worktree first. |
| `run_in_background: true` | Omit. Custom subagents spawned from the main conversation already start in the background. Ask for independent subagents in one message. |
| `is_background`, `file_attachments` | Omit. List file paths in the brief. |

## Limits

- A subagent can spawn its own subagents, up to three layers below the main conversation. Set `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to `1` in `settings.json` `env` to turn nesting off. At the depth limit the `Agent` tool is withheld and the subagent does the work itself. `poteto-mode`, `poteto-agent`, `pstack-worker`, and the seats omit `tools`, so they inherit every tool available to subagents (MCP included). Claude Code has no `*` tools value; omitting the field is the unrestricted set. `pstack-worker` and the seats are told not to spawn. `comment-sicko` lists its tools and does not include `Agent`.
- When 20 subagents are already running, another `Agent` call fails with a concurrency error (v2.1.217 or later). Run the rest in batches and say so. `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` changes the cap. There is no documented cap on the total spawned over a session.
- `../poteto-mode/scripts/watch-pr/watch-pr` starts with `#!/usr/bin/env bun` and installs its dependency with `bun install`. With no `bun` on the machine, use `gh pr checks <pr> --watch` and `gh run watch` instead, and say so.
- `AskUserQuestion` is not available inside a subagent.
- Claude Code runs only Claude models. Seats differ by family (`opus`, `sonnet`, `haiku`, `fable`), never by vendor. A cross-vendor judge is impossible; say so and use a different family from the parent.

## Models and roles

| Cursor | Claude Code |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | The pstack model roles file: `.claude/pstack-models.md` in the project, else `~/.claude/pstack-models.md`. It is not loaded automatically, so read it when a skill needs a role. |
| `claude-opus-*-xhigh-fast` (code, prose, judgment) | `poteto-agent` (`model: opus`, `effort: high` until `/setup-pstack` changes it) |
| `claude-opus-*-high-fast`, `*-medium-fast` (workers, verification, mechanical edits) | `pstack-worker` (`model: sonnet`, `effort: medium`) |
| Panel seats (`claude-fable-*`, `claude-opus-*`, `gemini-*`) | `pstack-seat-a` (`opus`), `pstack-seat-b` (`sonnet`), `pstack-seat-c` (`haiku`). `fable` is a documented alias `/setup-pstack` may use when the user confirms it. |
| `auto`, `inherit-parent` | `general-purpose` with `model: inherit`. |
| A seat's vendor | The model family of its `model` alias. There is no other vendor. An agent with no `model` runs on the parent model. |

`/setup-pstack` writes the roles file and fills in each agent's `model` and `effort`.

## Task list tools

Documented in the [tools reference](https://code.claude.com/docs/en/tools-reference). `TaskCreate`, `TaskGet`, `TaskList`, and `TaskUpdate` are on by default only for Opus 4.7, Sonnet 4.6, Haiku 4.5, and earlier models (Claude Code v2.1.268 or later). `TodoWrite` is the checklist when `CLAUDE_CODE_ENABLE_TASKS=0`. On every other model the tools are off unless you set `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`, name one in `--allowedTools`, or list them in `--tools`. A subagent has them only when the session does. With none of them, keep the checklist in the reply.

## Paths

| Cursor | Claude Code |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.claude/skills/`, `~/.claude/skills/` |
| `.cursor/rules/*.mdc`, always applied | `CLAUDE.md` or `~/.claude/CLAUDE.md` |
| `.cursor/rules/*.mdc` with globs | `.claude/rules/*.md` or `~/.claude/rules/*.md` with `paths:` |
| `~/.cursor/plugins/.../skills/poteto-mode/SKILL.md` | `.claude/skills/poteto-mode/SKILL.md`, else `~/.claude/skills/poteto-mode/SKILL.md` |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `~/.claude/projects/<encoded-cwd>/<session-id>.jsonl`, subagents in `<session-id>/subagents/`. `<encoded-cwd>` replaces every non-alphanumeric character in the working directory with `-`. The JSONL format is internal and changes between versions. Prefer `/export` for a stable reading. Do not read other projects. |
| `https://github.com/cursor/plugins/blob/.../pstack/docs/...` | Upstream guide pages. They are not installed. Give the user the URL. |

## Cursor-only features

When a step needs one of these and the row says to skip, put one line in your reply, `Skipped in Claude Code: <step>. <reason>.`, then go on. Do not stop, ask, or retry.

| Cursor | Claude Code |
| --- | --- |
| `/loop` | Claude Code's own `/loop` (bundled skill). It re-runs a prompt while the session stays open; `--resume` restores tasks that have not expired, with the exceptions on the scheduled-tasks page. A skill with `disable-model-invocation: true` is not executed by a scheduled fire; the fire sees that text as plain text, so put the check in the loop prompt. Minimum interval is one minute. |
| Custom Mode for `/poteto-mode` | Session agent: `claude --agent poteto-mode`, or `"agent": "poteto-mode"` in `settings.json`. `/poteto-mode` still attaches the skill to one message. |
| Cursor cloud agents, Project workers | No equivalent. Local subagents. Pass `isolation: worktree` when they write in parallel. Do not substitute a Claude cloud session or Desktop scheduled task; those are different products. |
| Cursor Automations | Skip with the line. Claude scheduled tasks (`/schedule`, `RemoteTrigger`) are a different product. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads. Triage them per the Babysit playbook. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check. |
| `/deslop`, `control-ui`, `control-cli` (`cursor-team-kit`) | Review the diff for AI slop yourself. For UI or CLI proof, use the project's `verify-*` skill from **create-verification-skill**, or a named driver. |
| `/create-skill` | Write `.claude/skills/<name>/SKILL.md` by hand. See the skills docs. |
| Plan Mode | Claude Code plan mode (`EnterPlanMode`, or `permissionMode: plan` on a subagent). |
| Canvas | No equivalent. Skip with the line. The `Artifact` tool publishes a page to claude.ai; it is not a Cursor canvas. Do not substitute it unless the user asked for an artifact. |
| `make-bot-ui` (Grok Bot webhook routines: `update_state`, `SendToUser`) | Skip with the line. Claude Code has no Grok Bot webhook routines. |
| Cursor model slugs (`claude-opus-5-5-xhigh-fast` and the rest) | The aliases and `effort` values above. Never write a Cursor slug into `model`. |
