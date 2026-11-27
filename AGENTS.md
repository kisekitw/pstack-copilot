# Working on this repository

This repo is a port of pstack (https://github.com/cursor/plugins/tree/main/pstack) to VS Code GitHub Copilot. The payload is `.github/skills/`, `.github/agents/`, `.github/pstack-models.md`, and the block in `.github/copilot-instructions.md`.

- Never hand-edit a ported skill under `.github/skills/<upstream name>/`. Change `port/edits.py`, `port/overrides/`, or the rules in `port/port.py`, then run `python3 port/port.py`.
- Hand-written files: `.github/skills/pstack-copilot-adapter/`, `.github/agents/*.agent.md` except `comment-sicko`, `.github/pstack-models.md`, `.github/copilot-instructions.md`, `templates/`, `install.sh`.
- To move to a newer upstream commit, change `commit` and `version` in `port/UPSTREAM.json`, run `python3 port/port.py`, fix any edit it reports as no longer matching, and review the diff.
- Before committing, run `scripts/validate --strict` (needs `pip install pyyaml skills-ref`) and `python3 port/port.py --check`. Both must pass.
