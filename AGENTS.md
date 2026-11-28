# Working on this repository

This repo is a port of pstack (https://github.com/cursor/plugins/tree/main/pstack) to Claude Code. The payload is `.claude/skills/`, `.claude/agents/`, `.claude/pstack-models.md`, and the block in `CLAUDE.md`.

- Never hand-edit a ported skill under `.claude/skills/<upstream name>/`. Change `port/edits.py`, `port/overrides/`, or the rules in `port/port.py`, then run `python3 port/port.py`.
- Hand-written files: `.claude/skills/pstack-claude-adapter/`, `.claude/agents/*.md` except `comment-sicko`, `.claude/pstack-models.md`, `CLAUDE.md`, `templates/`, `install.sh`.
- Do not add `.claude/commands/` wrappers. Claude Code invokes a skill with `/name`.
- To move to a newer upstream commit, change `commit` and `version` in `port/UPSTREAM.json`, run `python3 port/port.py`, fix any edit it reports as no longer matching, and review the diff.
- Before committing, run `scripts/validate --strict` (needs `pip install pyyaml skills-ref`) and `python3 port/port.py --check`. Both must pass.
