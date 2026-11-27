#!/usr/bin/env python3
"""Port upstream pstack (Cursor plugin) into this repo's VS Code Copilot layout.

Usage:
  python3 port/port.py                 # fetch the pinned upstream commit and regenerate
  python3 port/port.py --upstream DIR  # use a local checkout of cursor/plugins (DIR/pstack)
  python3 port/port.py --check         # regenerate into a temp dir and fail if the repo differs

What it generates (and owns):
  .github/skills/<every upstream skill>/      copied, then edited (see port/edits.py)
  .github/agents/comment-sicko.agent.md       upstream body + Copilot frontmatter
Everything else under .github/ is hand-written and never touched.
"""
from __future__ import annotations

import argparse
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = ROOT / "port"
sys.path.insert(0, str(PORT))
import edits as E  # noqa: E402

UP = json.loads((PORT / "UPSTREAM.json").read_text())
BLOB = f"{UP['repository']}/blob/{UP['commit']}/{UP['path']}"
ADAPTER = Path(".github/skills/pstack-copilot-adapter/SKILL.md")

# Frontmatter keys that are Cursor-only (not in the VS Code SKILL.md field table).
DROP_KEYS = {"icon", "color", "paths"}

# Global rewrites, applied after the exact edits, to every Markdown file in a skill.
RULES = [
    (re.compile(r"`~/\.cursor/skills/"), "`~/.copilot/skills/"),
    (re.compile(r"`\.cursor/skills/"), "`.github/skills/"),
    (re.compile(r"(\w+) model \(default `claude-opus-5-5-xhigh-fast`\)"),
     r"\1 role's agent from the pstack model roles file (default `poteto-agent`)"),
]

LINK = re.compile(r"\]\(([^)\s]+)\)")


def fetch_upstream(dest: Path) -> Path:
    repo = dest / "plugins"
    run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True)  # noqa: E731
    run("git", "init", "-q", str(repo))
    run("git", "-C", str(repo), "remote", "add", "origin", UP["repository"] + ".git")
    run("git", "-C", str(repo), "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", UP["commit"])
    run("git", "-C", str(repo), "sparse-checkout", "set", UP["path"])
    run("git", "-C", str(repo), "checkout", "-q", "FETCH_HEAD")
    return repo / UP["path"]


def strip_keys(text: str, path: str, log: list[str]) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.index("\n---", 4)
    head, body = text[4:end].split("\n"), text[end:]
    out, skipping = [], False
    for line in head:
        key = line.split(":", 1)[0] if line and not line.startswith((" ", "-")) else None
        if key is not None:
            skipping = key in DROP_KEYS
            if skipping:
                log.append(f"{path}: dropped Cursor-only frontmatter key `{key}`")
                continue
        elif skipping:
            continue
        out.append(line)
    return "---\n" + "\n".join(out) + body


def rewrite_links(text: str, src: Path, skills_up: Path, pstack_up: Path) -> str:
    def fix(m: re.Match) -> str:
        target = m.group(1)
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return m.group(0)
        bare, _, frag = target.partition("#")
        resolved = (src.parent / bare).resolve()
        try:
            resolved.relative_to(skills_up.resolve())
            return m.group(0)  # stays inside skills/, still valid after the move
        except ValueError:
            pass
        rel = resolved.relative_to(pstack_up.resolve()).as_posix()
        if not (pstack_up / rel).exists():
            raise SystemExit(f"{src}: link {target} points outside skills/ at a missing file")
        return f"]({BLOB}/{rel}{'#' + frag if frag else ''})"
    return LINK.sub(fix, text)


def apply_edits(rel: str, text: str, used: set[int]) -> str:
    if rel == "poteto-mode/SKILL.md":
        a = text.index(E.POTETO_SUBAGENTS_OLD_START)
        b = text.index(E.POTETO_SUBAGENTS_OLD_END)
        text = text[:a] + E.POTETO_SUBAGENTS_NEW + text[b:]
    for i, (path, find, repl) in enumerate(E.EDITS):
        if path != rel or find.startswith("@@BLOCK"):
            if find.startswith("@@BLOCK") and path == rel:
                used.add(i)
            continue
        if find not in text:
            raise SystemExit(f"port: edit #{i} for {rel} no longer matches upstream:\n  {find[:120]}")
        text = text.replace(find, repl)
        used.add(i)
    return text


def expand(text: str, dest_file: Path, out_root: Path) -> str:
    adapter = os.path.relpath(out_root / ADAPTER, dest_file.parent)
    return text.replace("{{ADAPTER}}", Path(adapter).as_posix()).replace("{{ROLES}}", E.ROLES)


def generate(pstack_up: Path, out_root: Path) -> list[str]:
    log: list[str] = []
    skills_up = pstack_up / "skills"
    skills_out = out_root / ".github" / "skills"
    skills_out.mkdir(parents=True, exist_ok=True)
    used: set[int] = set()
    names = sorted(p.name for p in skills_up.iterdir() if p.is_dir())
    for name in names:
        dst = skills_out / name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(skills_up / name, dst, ignore=shutil.ignore_patterns("node_modules", ".DS_Store"))
        for f in sorted(dst.rglob("*.md")):
            rel = f.relative_to(skills_out).as_posix()
            src = skills_up / rel
            text = f.read_text()
            if f.name == "SKILL.md":
                text = strip_keys(text, rel, log)
            text = apply_edits(rel, text, used)
            for rx, repl in RULES:
                text = rx.sub(repl, text)
            text = rewrite_links(text, src, skills_up, pstack_up)
            text = expand(text, f, out_root)
            f.write_text(text)
        override = PORT / "overrides" / name
        if override.exists():
            for f in override.rglob("*"):
                if f.is_file():
                    target = dst / f.relative_to(override)
                    target.write_text(expand(f.read_text(), target, out_root))
                    log.append(f"{name}: replaced {f.relative_to(override)} with port/overrides version")
    unused = [i for i in range(len(E.EDITS)) if i not in used]
    if unused:
        raise SystemExit(f"port: edits never applied (file missing upstream?): {unused}")

    # comment-sicko: upstream body, Copilot frontmatter.
    up = (pstack_up / "agents" / "comment-sicko.md").read_text()
    body = up[up.index("\n---", 4) + 4:].lstrip("\n")
    tmpl = (PORT / "templates" / "comment-sicko.agent.md").read_text()
    agents_out = out_root / ".github" / "agents"
    agents_out.mkdir(parents=True, exist_ok=True)
    (agents_out / "comment-sicko.agent.md").write_text(tmpl.replace("{{UPSTREAM_BODY}}", body))
    (PORT / "SKILLS.txt").write_text("\n".join(names) + "\n") if out_root == ROOT else None
    return log


def tree_diff(a: Path, b: Path) -> list[str]:
    cmp = filecmp.dircmp(a, b)
    out = [f"only in repo: {a / x}" for x in cmp.left_only] + [f"only in fresh port: {b / x}" for x in cmp.right_only]
    out += [f"differs: {a / x}" for x in cmp.diff_files]
    for sub in cmp.common_dirs:
        out += tree_diff(a / sub, b / sub)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--upstream", type=Path, help="local cursor/plugins checkout")
    ap.add_argument("--check", action="store_true", help="fail if committed output is stale")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pstack_up = (args.upstream / UP["path"]) if args.upstream else fetch_upstream(tmp)
        if args.check:
            fresh = tmp / "fresh"
            generate(pstack_up, fresh)
            problems = []
            for name in sorted(p.name for p in (pstack_up / "skills").iterdir() if p.is_dir()):
                problems += tree_diff(ROOT / ".github/skills" / name, fresh / ".github/skills" / name)
            if not filecmp.cmp(ROOT / ".github/agents/comment-sicko.agent.md",
                               fresh / ".github/agents/comment-sicko.agent.md", shallow=False):
                problems.append("differs: .github/agents/comment-sicko.agent.md")
            for p in problems:
                print("STALE", p)
            print("port --check:", "FAIL" if problems else "OK (committed output matches a fresh port)")
            return 1 if problems else 0
        for line in generate(pstack_up, ROOT):
            print(line)
        print(f"ported pstack {UP['version']} @ {UP['commit'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
