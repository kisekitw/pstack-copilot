"""Exact-text edits applied to upstream pstack files during the port.

Each entry is (path relative to upstream `skills/`, find, replace).
`find` must occur in the upstream file at least once, or the port fails,
so an upstream rewording is caught instead of silently skipped.

Placeholders expanded by port.py:
  {{ADAPTER}}  relative link from the edited file to the adapter skill
  {{ROLES}}    where the pstack model roles file lives
"""

ROLES = "the pstack model roles file (`.claude/pstack-models.md` in the project, else `~/.claude/pstack-models.md`)"

NO_DESLOP = "review the diff for AI slop yourself (needless comments, defensive branches, one-caller wrappers). `/deslop` from `cursor-team-kit` is Cursor-only, see the [adapter]({{ADAPTER}})"
NO_CONTROL = "the project's `verify-*` skill (from **create-verification-skill**) or a named driver. `control-ui` and `control-cli` from `cursor-team-kit` are Cursor-only, see the [adapter]({{ADAPTER}})"

POTETO_SUBAGENTS_OLD_START = '**Use `subagent_type: "poteto-agent"` for any subagent you spawn directly inside a playbook step.**'
POTETO_SUBAGENTS_OLD_END = "You own every subagent's work."

POTETO_SUBAGENTS_NEW = """In Claude Code you start a subagent with the Agent tool. Set `subagent_type` to the subagent name (`poteto-agent`, `pstack-worker`, `pstack-seat-a`, `pstack-seat-b`, `pstack-seat-c`, `comment-sicko`) or the built-in `general-purpose`. Ask for independent subagents in one message so they run together. Custom subagents spawned from the main conversation already start in the background. A subagent's model and effort come from its file (`model`, `effort` in `.claude/agents/<name>.md` or `~/.claude/agents/`). An Agent call may override `model` with an alias only (`sonnet`, `opus`, `haiku`, `fable`) and may pass `effort`. The [adapter]({{ADAPTER}}) maps every remaining Cursor-only name.

**Delegate to the `poteto-agent` subagent for any subagent you start directly inside a playbook step.** The chat that receives `/poteto-mode` runs the playbook itself. Routed workflow skills (`interrogate`, `swarm`, `arena`) name their own agents. Respect them.

**Defaults for every delegation.** Give file pointers, not inlined context. Leave the subagent's tools as its file defines them, so it keeps MCP access. Name the role's agent. `/setup-pstack` writes """ + ROLES + """, whose per-role lines name the subagent for each role and override the defaults below and the role agents in the routed skills (`arena`, `swarm`, `interrogate`). A role with no line keeps its default. A line of `inherit-parent` or `auto` runs the role on the parent conversation's model, so start `general-purpose` with `model: inherit`. Each code playbook reads its own line (`feature, refactoring`, `bug-fix`, `perf-issue`, or `hillclimb`), prose and judgment read `judgment and prose`, and trivial mechanical edits read `swarm workers`. If the roles file is missing or its `# budget` line reads `unset`, `/setup-pstack` has not changed the shipped defaults. Use the defaults and tell the user once per session.

- Code, prose, and judgment: `poteto-agent` (`opus`).
- Trivial mechanical edits and verification: `pstack-worker` (`sonnet`).
- Diverse review and design panels: one runner each on `pstack-seat-a` (`opus`), `pstack-seat-b` (`sonnet`), and `pstack-seat-c` (`haiku`). Claude Code runs only Claude models, so the seats differ by family, not by vendor. A seat with no `model` runs on the parent model, so say that the panel was not diverse.

**Match the effort to the job.** Each agent's `effort` is `low`, `medium`, `high`, `xhigh`, or `max`, and which of those the model accepts depends on the model. `/setup-pstack`'s budget sets the field. You may also pass `effort` on that Agent call (Claude Code v2.1.292 or later). `CLAUDE_CODE_EFFORT_LEVEL` overrides both. There is no per-subagent extended-thinking setting: subagents inherit the main conversation's thinking configuration. Do not edit agent files mid-run. If a delegation fails because the model is unavailable, never retry that model. Fall back to the role's default agent, then to `general-purpose` on the parent model, and say so.

**Nesting.** A subagent can spawn its own subagents, up to three layers below the main conversation, unless `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` is set lower. At the depth limit the Agent tool is withheld and that subagent does the work itself. These agent files omit `tools`, so they inherit every tool available to subagents, including MCP. `poteto-agent` may spawn within the limit. `pstack-worker` and the panel seats are told not to spawn and should do the brief themselves. `comment-sicko` lists its tools and does not get Agent. `AskUserQuestion` is not available inside any subagent. When 20 subagents are already running, another spawn fails; run the rest in batches and say so.

**Worktrees.** When parallel workers write, pass `isolation: worktree` on those Agent calls. The worktree branches from the repository's default branch, not from the parent `HEAD`, so name the branch or SHA to check out.

"""

POTETO_FRESH_OLD = "Resume an existing subagent only when the work needs state that lives in it and is costly to move: its checkout, its uncommitted changes, or a process it still runs."
POTETO_FRESH_NEW = "Resume an existing subagent (ask to resume it; Claude Code keeps its conversation) only when the work needs state that lives in it and is costly to move: its checkout, its uncommitted changes, or a process it still runs."

TASK_LIST = "Copy its steps into the task list first (`TaskCreate` / `TaskUpdate` when this session has them, otherwise `TodoWrite` when `CLAUDE_CODE_ENABLE_TASKS=0`, otherwise the reply)."

EDITS = [
    # ---------------------------------------------------------------- poteto-mode
    ("poteto-mode/SKILL.md",
     "- Starting any agent, whether a Task subagent or a Project worker → the first line",
     "- Starting any subagent → the first line"),
    ("poteto-mode/SKILL.md",
     "- Before commit → `/deslop` from the `cursor-team-kit` plugin. Before review → **no-comments**.",
     "- Before commit → " + NO_DESLOP + ". Before review → **no-comments**."),
    ("poteto-mode/SKILL.md",
     "- Shipping UI / IDE / CLI → `control-ui` or `control-cli` from `cursor-team-kit`.",
     "- Shipping UI / IDE / CLI → " + NO_CONTROL + "."),
    ("poteto-mode/SKILL.md",
     "- PR status → the **Babysit** playbook, not Cursor's built-in babysit skill.",
     "- PR status → the **Babysit** playbook, not a built-in or third-party babysit skill."),
    ("poteto-mode/SKILL.md", "@@BLOCK:SUBAGENTS@@", ""),  # handled specially in port.py
    ("poteto-mode/SKILL.md", POTETO_FRESH_OLD, POTETO_FRESH_NEW),
    ("poteto-mode/SKILL.md",
     "Copy its steps into the todolist tool first.",
     TASK_LIST),
    ("poteto-mode/SKILL.md",
     "A second opinion is the same prompt on another vendor's model.",
     "A second opinion is the same prompt on another Claude model family (`opus`, `sonnet`, `haiku`, or `fable`). Claude Code has no other vendor."),

    # ---------------------------------------------------------------- poteto-mode playbooks
    ("poteto-mode/playbooks/authoring-a-skill.md",
     "1. Use the **create-skill** skill (Cursor's built-in for authoring SKILL.md files).",
     "1. Write `.claude/skills/<name>/SKILL.md` by hand, following the [Claude Code skills docs](https://code.claude.com/docs/en/skills). Cursor's built-in **create-skill** is Cursor-only."),
    ("poteto-mode/playbooks/autonomous-run.md",
     "2. Pick the wake mechanism using Cursor's `/loop` command (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.",
     "2. Pick the wake mechanism using Claude Code's `/loop` (a bundled skill, https://code.claude.com/docs/en/scheduled-tasks). It re-runs a prompt while this session stays open, and `--resume` restores tasks that have not expired, with the exceptions that page lists. An event to watch (CI, a merge, a ref advancing) gets a fixed interval such as `/loop 5m` whose prompt runs `gh run watch` or `scripts/watch-pr/watch-pr`. No event gets a dynamic `/loop` whose delay Claude chooses. A skill with `disable-model-invocation: true` is not executed by a scheduled fire, so put the check itself in the loop prompt. If the session must end before the predicate holds, leave a checkpoint per `pause-safely.md`."),
    ("poteto-mode/playbooks/autonomous-run.md",
     "Do not park reversible work for the human or use `AskQuestion`.",
     "Do not park reversible work for the human or call `AskUserQuestion`."),
    ("poteto-mode/playbooks/worktree-cleanup.md",
     "since a hand-typed `myrepo-worktrees/x` misses one that lives at `.cursor/worktrees/myrepo/x` (principle-encode-lessons-in-structure).",
     "since a hand-typed `myrepo-worktrees/x` misses one that an editor or agent created somewhere else (principle-encode-lessons-in-structure)."),
    ("poteto-mode/playbooks/worktree-cleanup.md",
     "and the newest chat that touched it, then suggests a bucket. The transcript scan is slow, so background it.",
     "and the newest chat that touched it, then suggests a bucket. The chat column reads Cursor-only transcripts, so here it shows `-` unless that folder exists. Judge recency from AGE instead. This project's own transcripts are under `~/.claude/projects/`."),
    ("poteto-mode/playbooks/worktree-cleanup.md",
     "`~/Library/Application Support/Cursor` (`state.vscdb.backup`, and `snapshots/roots/<root>` where a `<root>` named for a folder you opened as a workspace balloons)",
     "`~/.claude/projects` (session transcripts; `cleanupPeriodDays` deletes old ones, default 30 days)"),
    ("poteto-mode/playbooks/autopilot-full.md",
     "Each owner is a Cursor cloud agent that builds,",
     "Each owner is a fresh `poteto-agent` subagent with `isolation: worktree` when it writes (Cursor-only cloud agents have no Claude Code equivalent, see the [adapter]({{ADAPTER}})) that builds,"),
    ("poteto-mode/playbooks/autopilot-full.md",
     "The code is ready only after the slop-strip (the `deslop` skill from the `cursor-team-kit` plugin (`/deslop`)) and the `/no-comments` pass,",
     "The code is ready only after the slop-strip (" + NO_DESLOP + ") and the `/no-comments` pass,"),
    ("poteto-mode/playbooks/autopilot-full.md",
     "through its control skill (such as `control-ui` or `control-cli` from `cursor-team-kit`) or a named driver,",
     "through " + NO_CONTROL + ","),
    ("poteto-mode/playbooks/autopilot-full.md",
     "On the operator's go, arm `/loop 1h` to audit until no delegated work is left,",
     "On the operator's go, arm `/loop 1h` to audit until no delegated work is left (Claude Code's `/loop` is session-scoped),"),
    ("poteto-mode/playbooks/shipping.md",
     "One verifier per PR, each a Cursor cloud agent, runs the change the way a user would with the matching control skill (such as `control-ui` or `control-cli` from `cursor-team-kit`),",
     "One verifier per PR, each a fresh subagent with `isolation: worktree` (Cursor-only cloud agents are not available), runs the change the way a user would with " + NO_CONTROL + ","),
    ("poteto-mode/playbooks/opening-a-pr.md",
     "Run `/deslop` from `cursor-team-kit` over the diff before commit.",
     "Before commit, " + NO_DESLOP + "."),
    ("poteto-mode/playbooks/bug-fix.md",
     "Drive a long or stubborn hunt with Cursor's `/loop` command.",
     "Drive a long or stubborn hunt with `/loop` until the check passes (Claude Code's `/loop`, session-scoped)."),
    ("poteto-mode/playbooks/eval.md",
     "An agent that only dispatches, polls, or packs results runs on `claude-opus-5-5-medium-fast`.",
     "An agent that only dispatches, polls, or packs results runs on `pstack-worker`."),
    ("poteto-mode/playbooks/eval.md",
     "6. **Verify the chain from transcripts, not self-report.** Read each candidate's local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names this path). Do not glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects.",
     "6. **Verify the chain from transcripts, not self-report.** Read each candidate's subagent transcript under this project's `~/.claude/projects/<encoded-cwd>/<session-id>/subagents/` (https://code.claude.com/docs/en/sessions). `<encoded-cwd>` replaces every non-alphanumeric character of the working directory with `-`. The JSONL format is internal and changes between versions; when a field is unclear, use `/export`. Do not read other projects."),
    ("poteto-mode/playbooks/session-pickup.md",
     "A local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path. Do not glob across `~/.cursor/projects/*/`, that crosses workspace boundaries and reads private chats from unrelated projects), a cloud-agent URL, or a pushed branch.",
     "A transcript under this project's `~/.claude/projects/<encoded-cwd>/`, a `/export` file, a show-me-your-work decision log, a PR, or a pushed branch. Cursor-only cloud-agent URLs do not exist in Claude Code. Do not read other projects."),

    # ---------------------------------------------------------------- poteto-help
    ("poteto-help/SKILL.md",
     "do the work under it, and mention once that a Custom Mode keeps it on.",
     "do the work under it, and mention once that `claude --agent poteto-mode` (or `\"agent\": \"poteto-mode\"` in settings.json) keeps it on."),
    ("poteto-help/SKILL.md",
     "The links here point into the installed plugin, which the user may not be able to open, so give the user the file's public copy: `https://github.com/cursor/plugins/blob/main/pstack/` followed by its path.",
     "Skill links here point into the installed skills folder (`.claude/skills/` or `~/.claude/skills/`). Guide pages and the README are not installed, so their links point at the upstream public copy."),
    ("poteto-help/SKILL.md",
     "- No `~/.cursor/rules/pstack-models.mdc` means `/setup-pstack` hasn't run for this user, so every role uses its default model.",
     "- No pstack model roles file (`.claude/pstack-models.md` or `~/.claude/pstack-models.md`), or one whose `# budget` line reads `unset`, means `/setup-pstack` has not changed the shipped defaults (`poteto-agent` on `opus`, `pstack-worker` on `sonnet`, seats on `opus` / `sonnet` / `haiku`)."),
    ("poteto-help/SKILL.md",
     "1. Install with `/add-plugin pstack` in chat, or from Customize in the sidebar.",
     "1. Install this port by copying its `.claude/skills/`, `.claude/agents/`, and `.claude/pstack-models.md` into the project, or the skills and agents into `~/.claude/skills/` and `~/.claude/agents/`. The port's README has the commands."),
    ("poteto-help/SKILL.md",
     "It asks for a reasoning budget, maps a model to each role, and writes a rule. The rule applies to new chats.",
     "It asks for an effort budget, maps a Claude model to each role's subagent, and writes the roles file. Both apply to new conversations."),
    ("poteto-help/SKILL.md",
     "pstack is built for Cursor, and it also installs in Claude Code with `/plugin marketplace add cursor/plugins`, then `/plugin install pstack@cursor-plugins`. There, each command takes a `pstack:` prefix, such as `/pstack:poteto-mode`. The [Claude Code adapter](../../docs/harness/claude-code.md) maps the Cursor names, and a step that needs a Cursor-only feature, such as Bugbot or Automations, is skipped with a one-line note.",
     "pstack was written for Cursor. This copy is the Claude Code port, where Cursor-only steps are mapped or skipped. The [adapter]({{ADAPTER}}) maps the remaining Cursor names, and a step that needs a Cursor-only feature, such as a Cursor cloud agent or Automations, is skipped with a one-line note. Commands are `/name` with no plugin prefix."),
    ("poteto-help/SKILL.md",
     "Other tools can read the skills, because they use the Agent Skills format. But most workflow skills, including `/poteto-mode`, `/how`, and `/teach`, spawn Cursor subagents, some with per-role models, and Custom Modes and `/loop` are Cursor features, so those parts may not work there.",
     "In Claude Code, workflow skills such as `/poteto-mode`, `/how`, and `/teach` start subagents with the Agent tool. Each role's model comes from its subagent file. A subagent can spawn its own subagents up to three layers below the main conversation. `/loop` is Claude Code's bundled skill and is session-scoped."),
    ("poteto-help/SKILL.md",
     "- Enter on `/poteto-mode` attaches the skill to one message. It fades as the chat moves on.\n- Option+Enter on Mac or Alt+Enter on Windows, or Use as Mode from the skill entry, makes it a Custom Mode. It stays in context every turn until the user exits the mode, and it stays out of casual turns.\n- Cursor's docs list Custom Modes in the Agents Window and the CLI. Elsewhere, start each new task with `/poteto-mode`.",
     "- `/poteto-mode` in a message attaches the skill to that message. It fades as the chat moves on.\n- `claude --agent poteto-mode`, or `\"agent\": \"poteto-mode\"` in `.claude/settings.json`, keeps it in context every turn until the user starts a session without that agent."),
    ("poteto-help/SKILL.md",
     "Link [Cursor's skills docs](https://cursor.com/docs/skills) when this comes up.",
     "Link [Claude Code's skills docs](https://code.claude.com/docs/en/skills) and [subagent docs](https://code.claude.com/docs/en/sub-agents) when this comes up."),
    ("poteto-help/SKILL.md",
     "To get the same style from a subagent of your own, spawn it with `subagent_type: \"poteto-agent\"`.",
     "To get the same style from a subagent of your own, start it with the Agent tool and `subagent_type` `poteto-agent`."),
    ("poteto-help/SKILL.md",
     "| Run parallel checks over slices, or race workers, as cloud agents |",
     "| Run parallel checks over slices, or race workers, as parallel subagents with `isolation: worktree` when they write |"),
    ("poteto-help/SKILL.md",
     "- `/deslop`, `control-cli`, and `control-ui` ship in the `cursor-team-kit` plugin.\n- `/loop` and `/create-skill` are Cursor built-ins.",
     "- `/deslop`, `control-cli`, and `control-ui` ship in the `cursor-team-kit` plugin and are Cursor-only.\n- `/loop` is Claude Code's bundled skill (session-scoped). `/create-skill` is Cursor-only. In Claude Code, write `.claude/skills/<name>/SKILL.md` by hand."),
    ("poteto-help/SKILL.md",
     "a phrase such as \"babysit this pr\" can start Cursor's own skill for the same job instead.",
     "a phrase such as \"babysit this pr\" can start another installed skill for the same job instead."),
    ("poteto-help/SKILL.md",
     "pstack has no planning skill. Cursor's Plan Mode works alongside it.",
     "pstack has no planning skill. Claude Code plan mode (`EnterPlanMode`) works alongside it."),
    ("poteto-help/SKILL.md",
     "| The mode stopped applying after a few turns | It was started with Enter. Start it as a Custom Mode, or start each task with `/poteto-mode`. |",
     "| The mode stopped applying after a few turns | It was attached to one message. Start with `--agent poteto-mode`, or start each task with `/poteto-mode`. |"),
    ("poteto-help/SKILL.md",
     "| A new model choice had no effect | The rule from `/setup-pstack` applies to new chats. Start one. |",
     "| A new model choice had no effect | The roles file and agent models from `/setup-pstack` apply to new conversations. Start one. |"),
    ("poteto-help/SKILL.md",
     "Give each agent its own worktree, or run them as cloud agents, which each get their own machine.",
     "Give each agent `isolation: worktree`, or name a git worktree in the brief. The isolation worktree branches from the default branch, not from the parent HEAD."),
    ("poteto-help/SKILL.md",
     "| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration.",
     "| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration. It is session-scoped."),
    ("poteto-help/references/prompting.md",
     "- Write done as checks every iteration can run, and give `/loop` that predicate.",
     "- Write done as checks every iteration can run, and give `/loop` that predicate. `/loop` is session-scoped, and a `disable-model-invocation: true` skill is not executed by the fire."),

    # ---------------------------------------------------------------- workflow skills
    ("how/SKILL.md",
     "Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass.",
     "Start one `general-purpose` subagent that explores and explains in one pass. Tell it not to edit files, and check `git status` afterward."),
    ("no-comments/SKILL.md",
     "1. Spawn `Task` with `subagent_type: \"comment-sicko\"`.",
     "1. Start the `comment-sicko` subagent with the Agent tool (`subagent_type` `comment-sicko`)."),
    ("interrogate/SKILL.md",
     "Spawn each adversary as `generalPurpose`.",
     "Run each adversary on its seat's subagent from the `interrogate reviewers` line, or as `general-purpose` for `inherit-parent` or `auto`."),
    ("arena/SKILL.md",
     "3. Pick the runners from the `arena runners` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`. An `auto` or `inherit-parent` entry is the parent model, so omit `model` and spawn `generalPurpose`. If the Task tool rejects a slug, use the nearest valid slug of the same family or drop the seat, keep at least two runners, and say so. Families go by prefix, and the longest match wins: `claude-fable-*`, `claude-*`, and `gemini-*`, after dropping a leading `cursor-`. Any other slug's family is its text before the first hyphen. Spawn more for multiple design directions, and repeat one model when the work is generation-bound, not judgment-sensitive. Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill.",
     "3. Pick the runners from the `arena runners` line in " + ROLES + ", by default `pstack-seat-a` (`opus`), `pstack-seat-b` (`sonnet`), and `pstack-seat-c` (`haiku`). Each entry is a subagent, and its `model` field picks the model. An `auto` or `inherit-parent` entry is the parent model, so start `general-purpose` with `model: inherit`. If a seat's delegation fails because its model is unavailable, drop the seat, keep at least two runners, and say so. Claude Code runs only Claude models. A seat's family is the alias of its `model` (`opus`, `sonnet`, `haiku`, or `fable`). A seat with no `model` runs on the parent model. Start more for multiple design directions, and repeat one agent when the work is generation-bound, not judgment-sensitive. Effort comes from each agent's `effort` field, or from `effort` on that Agent call, per the Subagents section of the **poteto-mode** skill."),
    ("arena/SKILL.md",
     "Spawn all N subagents in one message with `run_in_background: true`, each with",
     "Ask for all N subagents in one message, each with"),
    ("arena/SKILL.md",
     "After all Phase B candidates complete, spawn one readonly judge from the `arena cross-judge pool` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`. The judge is never from the parent's vendor, and Fable counts as Claude for that check, so use the first entry from another vendor. An `auto` or `inherit-parent` entry is the parent model. If you do not know the parent's model, use the first real slug and say that the vendor check did not run. If the Task tool rejects a slug, use the nearest valid slug of the same family, then the next such entry, or skip the judge, and say so.",
     "After all Phase B candidates complete, start one judge from the `arena cross-judge pool` line in " + ROLES + ", by default `pstack-seat-b`, `pstack-seat-c`. Tell it not to edit files, and check `git status` afterward. The judge's model family must differ from the parent's, so use the first entry whose `model` alias differs. There is no other vendor. An `auto` or `inherit-parent` entry, or an agent with no `model`, is the parent model and never judges. If you do not know the parent's model, use the first entry and say that the family check did not run. If the judge's delegation fails because its model is unavailable, use the next entry, or skip the judge, and say so."),
    ("swarm/SKILL.md",
     "3. Pick the worker model from the `swarm workers` line in `~/.cursor/rules/pstack-models.mdc`. If the rule or that line is missing, use `claude-opus-5-5-high-fast`. For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. If the Task tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.",
     "3. Pick the worker agent from the `swarm workers` line in " + ROLES + ". If the file or that line is missing, use `pstack-worker`. For `auto` or `inherit-parent`, start `general-purpose` so the workers run on the parent model. If the worker agent's delegation fails because its model is unavailable, use `pstack-worker`, then `general-purpose`, and say so. For a model race, name each arm's agent up front. Effort comes from the agent file, per the Subagents section of the **poteto-mode** skill."),
    ("swarm/SKILL.md",
     "Spawn all N workers in one message with `subagent_type: generalPurpose`, `environment: \"cloud\"`, `run_in_background: true`, and the step 3 model, left unset for `auto` or `inherit-parent`. Use `environment: \"local\"` only when the worker needs access to something on the user's computer.",
     "Ask for all N workers as independent subagents in one message, each on the step 3 agent, or `general-purpose` for `auto` or `inherit-parent`. Workers run on this machine. When workers write, pass `isolation: worktree` and name the branch to check out. If a spawn fails because 20 subagents are already running, run the rest in batches and say so."),
    ("swarm/SKILL.md",
     "When a worker must start from a non-default pushed branch, pass `cloud_base_branch`.",
     "When a worker must start from a non-default pushed branch, tell it to check that branch out in its worktree first. `isolation: worktree` branches from the default branch, not from the parent HEAD."),
    ("recall/SKILL.md",
     "Transcripts live at `~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl`, where `<slug>` is the workspace path with the leading slash dropped and each \"/\" turned into \"-\" (so `/Users/you/proj` becomes `Users-you-proj`). Every line is one chat message.",
     "Transcripts for this project are JSONL at `~/.claude/projects/<encoded-cwd>/<session-id>.jsonl`, and subagent transcripts are under `<session-id>/subagents/` (https://code.claude.com/docs/en/sessions). `<encoded-cwd>` is the working directory with every non-alphanumeric character replaced by `-` (so `/Users/you/proj` becomes `-Users-you-proj`). The line format is internal and changes between versions, so prefer `/export` when you need a stable reading. Do not read other projects. With no transcript, skip the chat-history mining, say so, and build the brief from the shared record and live state."),
    ("recall/SKILL.md",
     "Spawn one investigator subagent per source, in agent mode because readonly strips MCP access,",
     "Start one investigator subagent per source, with its tools unrestricted so it keeps MCP access,"),
    ("show-me-your-work/SKILL.md",
     "Read this run's transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path). Don't glob across `~/.cursor/projects/*/`. That reads unrelated private chats.",
     "Review this run's own conversation. Its transcript is the current session's JSONL under `~/.claude/projects/<encoded-cwd>/` (https://code.claude.com/docs/en/sessions). The format is internal; `/export` is the stable reading. Don't read other projects."),
    ("show-me-your-work/SKILL.md",
     "spawn a subagent on another vendor's model than the one that did the work.",
     "spawn a subagent on another Claude model family (`opus`, `sonnet`, `haiku`, or `fable`) than the one that did the work. Claude Code has no other vendor."),
    ("reflect/SKILL.md",
     "Never edit a skill under `plugins/cache/`.",
     "Never edit a skill inside an installed plugin or under `~/.claude/skills/synced/`."),
    ("automate-me/SKILL.md",
     "Drafts or revises a personal -mode skill via create-skill + unslop, optionally pulling fresh evidence from recent transcripts.",
     "Drafts or revises a personal -mode skill in the Agent Skills format + unslop, optionally pulling fresh evidence from this project's transcripts."),
    ("automate-me/SKILL.md",
     "Cursor's built-in `create-skill` (authoring)",
     "the [Claude Code skills format](https://code.claude.com/docs/en/skills) (authoring)"),
    ("automate-me/SKILL.md",
     "confirm intent with `AskQuestion`",
     "confirm intent with `AskUserQuestion` when this conversation has it, else in plain text"),
    ("automate-me/SKILL.md",
     "Locate the active workspace's transcripts before fanning out. The system prompt names the workspace's `agent-transcripts/` directory. Use only that path. Don't glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects.",
     "Locate this project's transcripts before fanning out: `~/.claude/projects/<encoded-cwd>/*.jsonl` (https://code.claude.com/docs/en/sessions). The JSONL format is internal; `/export` is the stable reading. Use only that folder. With no transcript, skip mining and lean on step 2."),
    ("automate-me/SKILL.md",
     "Use the `AskQuestion` tool (structured multi-choice) rather than asking the user to type from scratch.",
     "Use `AskUserQuestion` (structured multi-choice) when this conversation has it, rather than asking the user to type from scratch. A subagent does not have that tool, so list numbered options in the report instead."),
    ("automate-me/SKILL.md",
     "Use Cursor's built-in `create-skill` skill to author the skill.",
     "Author the skill as `.claude/skills/<name>/SKILL.md` (personal skills go in `~/.claude/skills/<name>/SKILL.md`)."),
    ("automate-me/SKILL.md",
     "follow `create-skill`'s YAML rules.",
     "follow the Agent Skills YAML rules (`name` matches the folder, `description` at most 1024 characters)."),
    ("automate-me/SKILL.md",
     "Apply the **unslop** skill and `create-skill`'s writing guidelines to every line.",
     "Apply the **unslop** skill and the **technical-writing** skill to every line."),
    ("automate-me/SKILL.md",
     "A `create-skill`-style test/iterate benchmark loop isn't useful here.",
     "A test/iterate benchmark loop isn't useful here."),
    ("automate-me/SKILL.md",
     "- User wants a task-specific skill (not working conventions): `create-skill` alone, no mining required.",
     "- User wants a task-specific skill (not working conventions): write a plain skill, no mining required."),

    # ---------------------------------------------------------------- host-only skill
    ("make-bot-ui/SKILL.md",
     "description: >-\n  Use when building a custom UI (page, dashboard, buttons) that should wake a\n  Grok Bot over a webhook, when the user must provide a webhook sender key, or\n  when exposing that UI on Tailscale.",
     "description: >-\n  Not usable outside its host. Cursor-only Grok Bot steps (webhook routines,\n  update_state, SendToUser) do not exist here. If invoked, say so and stop."),
    ("poteto-help/SKILL.md",
     "| Build a page whose buttons wake a Grok Bot over a webhook | [`/make-bot-ui`](../make-bot-ui/SKILL.md) |",
     "| Build a page whose buttons wake a Grok Bot over a webhook (Cursor-only, skipped in Claude Code) | [`/make-bot-ui`](../make-bot-ui/SKILL.md) |"),
    ("make-bot-ui/SKILL.md",
     "# How to make a bot UI\n",
     "> **Not usable outside its host.** This skill drives a Cursor-only Grok Bot (`update_state`, `SendToUser`, webhook routines on cursor.sh). Claude Code has none of those tools. If this skill was invoked, say that and stop. Do not invent a webhook or a sender key.\n\n# How to make a bot UI\n"),
]
