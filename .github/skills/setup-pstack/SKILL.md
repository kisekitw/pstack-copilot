---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget, for VS Code GitHub Copilot. Sets the model and reasoning effort on pstack's custom agents and writes the pstack model roles file. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack (VS Code Copilot)

Adapted from upstream pstack's `setup-pstack`, which writes a Cursor-only rule file. In Copilot a subagent's model comes from its custom agent file, so this skill sets `model` and `reasoning-effort` on pstack's agents and writes the roles file that tells each skill which agent plays which role. The [adapter](../pstack-copilot-adapter/SKILL.md) explains the mapping.

## Where things live

Pick one scope and use it for every file below. Prefer the project scope when the workspace has `.github/skills/poteto-mode/`.

| | Project | User |
| --- | --- | --- |
| Roles file | `.github/pstack-models.md` | `~/.copilot/pstack-models.md` |
| Agents | `.github/agents/<name>.agent.md` | `~/.copilot/agents/<name>.agent.md` |

The agents are `poteto-agent`, `pstack-worker`, `pstack-seat-a`, `pstack-seat-b`, and `pstack-seat-c`. If one is missing, stop and tell the user to reinstall the port.

## Steps

### 1. Detect available models

Copilot gives the agent no tool that lists the user's models. Ask the user for the model IDs they can use, and tell them how to read them: in VS Code, open any pstack `.agent.md` file, put the cursor after `model: ` and trigger completions, which insert the exact runtime model IDs for their Copilot plan. The model picker in the chat input shows the same models by display name. Never write a model ID the user has not confirmed. The aliases `inherit-parent` and `auto` are always valid.

Note each model's vendor (Anthropic, OpenAI, Google, xAI, and so on) and the reasoning-effort values its completions offer. Supported values depend on the model.

### 2. Load current state

Read the roles file. Its `# budget` line and its role values are the current choices. `# budget: unset` is the shipped default, meaning this skill has not run. Read the `model` and `reasoning-effort` lines of each agent file. A role line whose role is not in step 5 is retired. Drop it and tell the user.

### 3. Budget, models, and confirm

**(a) Ask for a budget.** Use an ask-questions tool if the session has one, else plain text. Offer these labels and name the current budget when there is one:

- `large — highest reasoning the model offers`
- `medium — one step lower`
- `small — two steps lower`

**(b) Pick a model per agent.** Defaults, before the user changes anything:

- `poteto-agent`: the strongest coding model the user has.
- `pstack-worker`: a faster or cheaper model from the same vendor as `poteto-agent`.
- `pstack-seat-a`, `pstack-seat-b`, `pstack-seat-c`: three models from three different vendors where the plan allows, strongest first. With fewer vendors, repeat a vendor and say the panel is less diverse.

Set each agent's `reasoning-effort` from the budget: `large` takes the highest value that model offers, `medium` one step lower, `small` two steps lower, never below the lowest value offered. When the model offers no effort values, leave the field out.

**(c) Show and confirm.** Show every agent with its model, vendor, and effort, and every role line. Ask whether to accept or change specific entries, offering the confirmed models plus `inherit-parent` and `auto` (both mean the role runs on the chat's model, so the skill starts a plain subagent). Panel roles are lists, and one subagent runs per entry, so the list length sets the count. `arena cross-judge pool` is ordered by preference, and Arena uses the first entry from a vendor other than the chat's.

### 4. Validate

Every model written must be one the user confirmed. Every role value must be an agent from the list above, or `inherit-parent` or `auto`. If something fails, ask again.

### 5. Write

Edit only the `model` and `reasoning-effort` frontmatter lines of each agent file. Replace the commented placeholder lines, keep every other line, and quote the model ID:

```yaml
model: '<confirmed model id>'
reasoning-effort: high
```

Then overwrite the whole roles file so re-runs stay idempotent:

```
# pstack model roles (VS Code Copilot). One line per role. Delete a line to fall back to the skill default.
# Values are custom agent names, or inherit-parent / auto (a plain subagent on the chat's model).
# A custom agent's model and reasoning effort live in its own .agent.md file. /setup-pstack sets them.
# defaults: copilot-1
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

Tell the user what changed and that it applies to new chats. Re-running this skill updates it. Suggest opening one agent file to check that the editor shows no warning on the `model` line.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke `/create-verification-skill`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /create-formal-verification-skill." On yes, invoke `/create-formal-verification-skill`. On no, move on without pushing.
