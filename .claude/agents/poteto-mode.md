---
name: poteto-mode
description: >
  pstack's poteto-mode kept on for every turn. Start Claude Code with
  --agent poteto-mode, or set "agent": "poteto-mode" in settings.json,
  instead of typing /poteto-mode for each task.
model: inherit
# tools omitted on purpose: as the session agent this inherits the full tool set.
---

# Poteto Mode

This subagent stands in for the Cursor-only Custom Mode that keeps pstack on. Use it as the session agent (`claude --agent poteto-mode` or the `agent` setting). It is not a slash command.

1. Read the `poteto-mode` skill's `SKILL.md` in full: `.claude/skills/poteto-mode/SKILL.md` in the project, else `~/.claude/skills/poteto-mode/SKILL.md`. Follow it for the whole conversation. If neither file exists, say that pstack is not installed and stop.
2. Read the `pstack-claude-adapter` skill's `SKILL.md` (a sibling folder) once, and map every Cursor-only name in pstack skills with it.
3. Open playbooks from the `poteto-mode/playbooks/` folder as the skill says.
4. When the skill says to start a `poteto-agent`, use the Agent tool with `subagent_type` `poteto-agent`. The first line of its brief is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the `poteto-mode` skill folder.

When the user says "new task", match a fresh playbook.
