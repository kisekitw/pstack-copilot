<!-- pstack-copilot:begin -->
## pstack (VS Code Copilot port)

pstack skills live in `.github/skills/` (or `~/.copilot/skills/`). They were ported to Copilot from a Cursor plugin. When a pstack skill names a Cursor-only tool, field, path, or feature, read the `pstack-copilot-adapter` skill (`.github/skills/pstack-copilot-adapter/SKILL.md`, or the same folder under `~/.copilot/skills/`) once per session and map the name with it.

pstack subagent roles are in `.github/pstack-models.md`, else `~/.copilot/pstack-models.md`. Each role names a custom agent in `.github/agents/` or `~/.copilot/agents/`, whose `model` field picks the model. Run `/setup-pstack` to choose models.
<!-- pstack-copilot:end -->
