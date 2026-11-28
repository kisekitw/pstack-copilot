<!-- pstack-claude:begin -->
## pstack (Claude Code port)

pstack skills live in `.claude/skills/` (or `~/.claude/skills/`). They were ported to Claude Code from a Cursor plugin. When a pstack skill names a Cursor-only tool, field, path, or feature, read the `pstack-claude-adapter` skill (`.claude/skills/pstack-claude-adapter/SKILL.md`, or the same folder under `~/.claude/skills/`) once per session and map the name with it.

pstack subagent roles are in `.claude/pstack-models.md`, else `~/.claude/pstack-models.md`. Each role names a subagent in `.claude/agents/` or `~/.claude/agents/`, whose `model` and `effort` fields pick the Claude model and effort. Run `/setup-pstack` to choose them. To keep poteto-mode on for every turn, start with `claude --agent poteto-mode` or set `"agent": "poteto-mode"` in `.claude/settings.json` (user scope: `~/.claude/settings.json`).
<!-- pstack-claude:end -->
