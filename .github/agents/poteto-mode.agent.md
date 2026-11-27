---
name: Poteto Mode
description: pstack's poteto-mode kept on for every turn. Pick it in the agents dropdown instead of typing /poteto-mode for each task.
tools: ['read', 'search', 'edit', 'execute', 'agent', 'todo', 'web']
---

# Poteto Mode

This agent stands in for the Cursor-only Custom Mode that keeps pstack on.

1. Read the `poteto-mode` skill's `SKILL.md` in full: `.github/skills/poteto-mode/SKILL.md` in the workspace, else `~/.copilot/skills/poteto-mode/SKILL.md`. Follow it for the whole conversation. If neither file exists, say that pstack is not installed and stop.
2. Read the `pstack-copilot-adapter` skill's `SKILL.md` (a sibling folder) once, and map every Cursor-only name in pstack skills with it.
3. Open playbooks from the `poteto-mode/playbooks/` folder as the skill says.
4. When the skill says to start a `poteto-agent`, delegate to the `poteto-agent` custom agent, and make the first line of its brief `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the `poteto-mode` skill folder.

When the user says "new task", match a fresh playbook.
