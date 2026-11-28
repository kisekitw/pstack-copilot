---
name: setup-pstack
description: >
  Configure which Claude models pstack uses per role and at what effort, for
  Claude Code. Sets model and effort on pstack's subagents and writes the
  pstack model roles file. Use for /setup-pstack, "configure pstack models",
  "pstack budget", or changing pstack's model choices.
disable-model-invocation: true
---

# Setup pstack (Claude Code)

Adapted from upstream pstack's `setup-pstack`, which writes a Cursor-only rule file and picks multi-vendor model slugs. Claude Code runs only Claude models. A subagent's model and effort come from its file (`model`, `effort`), and an Agent call may override the model with an alias only (`sonnet`, `opus`, `haiku`, `fable`). This skill sets those fields and writes the roles file that tells each skill which subagent plays which role. The [adapter](../pstack-claude-adapter/SKILL.md) explains the mapping.

Documented model aliases are `sonnet`, `opus`, `haiku`, and `fable`. A full model id such as `claude-opus-5-5` is also valid in the file when the user confirms that `/model` accepts it. Documented effort levels are `low`, `medium`, `high`, `xhigh`, and `max`. Which of those a given model accepts depends on the model. There is no per-subagent extended-thinking setting; subagents inherit the main conversation's thinking configuration.

## Where things live

Pick one scope and use it for every file below. Prefer the project scope when the workspace has `.claude/skills/poteto-mode/`.

| | Project | User |
| --- | --- | --- |
| Roles file | `.claude/pstack-models.md` | `~/.claude/pstack-models.md` |
| Agents | `.claude/agents/<name>.md` | `~/.claude/agents/<name>.md` |

The agents are `poteto-agent`, `pstack-worker`, `pstack-seat-a`, `pstack-seat-b`, and `pstack-seat-c`. If one is missing, stop and tell the user to reinstall the port.

## Steps

### 1. Detect available models

Claude Code gives the agent no tool that lists the account's models. Ask the user to run `/model` and tell you which aliases and full ids they can actually select. The aliases `sonnet`, `opus`, `haiku`, and `fable` are the documented names; still do not write `fable` or a full id unless the user confirms `/model` offers it. `opus`, `sonnet`, and `haiku` are the defaults already in the agent files. The aliases `inherit-parent` and `auto` are always valid role values. Never write a model the user has not confirmed, apart from those three defaults when the user says to keep them.

Ask which effort levels `/effort` offers for each model they picked. Do not invent a level. The documented set is `low`, `medium`, `high`, `xhigh`, `max`.

### 2. Load current state

Read the roles file. Its `# budget` line and its role values are the current choices. `# budget: unset` means this skill has not changed the shipped defaults. Read the `model` and `effort` lines of each agent file. A role line whose role is not in step 5 is retired. Drop it and tell the user.

### 3. Budget, models, and confirm

**(a) Ask for a budget.** Use `AskUserQuestion` if this conversation has it (a subagent does not). Otherwise ask in plain text. Offer these labels and name the current budget when there is one:

- `large — highest effort the chosen model accepts`
- `medium — one step lower`
- `small — two steps lower`

**(b) Pick a model per agent.** Defaults, before the user changes anything:

- `poteto-agent`: `opus`.
- `pstack-worker`: `sonnet`.
- `pstack-seat-a`, `pstack-seat-b`, `pstack-seat-c`: `opus`, `sonnet`, and `haiku`, in that order. Say that the panel is one vendor (Anthropic) and that the seats differ by family only. Offer `fable` as a swap only when the user confirmed it. Do not claim a cross-vendor panel. That is impossible here.

Set each agent's `effort` from the budget and from the levels the user confirmed for that model: `large` takes the highest confirmed level, `medium` one step lower, `small` two steps lower, never below the lowest confirmed level. When the user has not confirmed any level, write `high` for `poteto-agent` and the seats and `medium` for `pstack-worker`, and say that those are the shipped defaults, not a probe of the model.

**(c) Show and confirm.** Show every agent with its model, family, and effort, and every role line. Ask whether to accept or change specific entries, offering the confirmed models plus `inherit-parent` and `auto` (both mean the role runs on the parent model, so the skill starts `general-purpose`). Panel roles are lists, and one subagent runs per entry, so the list length sets the count. `arena cross-judge pool` is ordered by preference. Arena uses the first entry whose `model` family differs from the parent. A different vendor is not available.

### 4. Validate

Every model written must be one the user confirmed, or one of `opus`, `sonnet`, `haiku` when they kept the default. Every effort written must be one of `low`, `medium`, `high`, `xhigh`, `max`, and should be one the user confirmed for that model. Every role value must be an agent from the list above, or `inherit-parent` or `auto`. If something fails, ask again.

### 5. Write

Edit only the `model` and `effort` lines of each agent file. Keep every other line.

```yaml
model: opus
effort: high
```

Then overwrite the whole roles file so re-runs stay idempotent:

```
# pstack model roles (Claude Code). One line per role. Delete a line to fall back to the skill default.
# Values are subagent names, or inherit-parent / auto (the built-in general-purpose subagent on the parent model).
# A subagent's model and effort live in its own .claude/agents file. /setup-pstack sets them.
# Claude Code runs only Claude models. Seats differ by family (opus, sonnet, haiku), not by vendor.
# defaults: claude-1
# budget: large
feature, refactoring: poteto-agent
bug-fix: poteto-agent
perf-issue: poteto-agent
hillclimb: poteto-agent
judgment and prose: poteto-agent
arena runners: pstack-seat-a, pstack-seat-b, pstack-seat-c
arena cross-judge pool: pstack-seat-b, pstack-seat-c
swarm workers: pstack-worker
interrogate reviewers: pstack-seat-a, pstack-seat-b, pstack-seat-c
```

### 6. Confirm

Tell the user what changed and that it applies to new conversations. Re-running this skill updates it. Suggest `/tasks` while a subagent is running (Claude Code v2.1.242 or later) to see the model and effort it actually got.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke `/create-verification-skill`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /create-formal-verification-skill." On yes, invoke `/create-formal-verification-skill`. On no, move on without pushing.
