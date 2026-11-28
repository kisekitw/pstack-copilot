#!/usr/bin/env bash
# Install the pstack Claude Code port.
#   ./install.sh project [DIR]   copy into DIR (skills/agents under DIR/.claude, block into DIR/CLAUDE.md)
#   ./install.sh user            copy into ~/.claude (all your projects)
# Options:
#   --force                  overwrite agent files and the roles file you already have
#                            (they hold your /setup-pstack model choices)
#   --with-ts-instructions   also install a path-scoped rule that applies
#                            typescript-best-practices to *.ts / *.tsx
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
mode=${1:-}; shift || true
dir=.; force=0; ts=0
for a in "$@"; do
  case $a in
    --force) force=1 ;;
    --with-ts-instructions) ts=1 ;;
    -*) echo "unknown option $a" >&2; exit 2 ;;
    *) dir=$a ;;
  esac
done

case $mode in
  project) root=$(cd "$dir" && pwd); base="$root/.claude"; instr="$root/CLAUDE.md"; rules="$base/rules" ;;
  user) base="$HOME/.claude"; instr="$base/CLAUDE.md"; rules="$base/rules" ;;
  *) sed -n '2,11p' "$0"; exit 2 ;;
esac

mkdir -p "$base/skills" "$base/agents"

strip_cr() {
  find "$1" -type f \( \
    -name '*.md' -o -name '*.sh' -o -name '*.yml' -o -name '*.yaml' -o -name '*.txt' \
    -o -name '*.json' -o -name '*.py' -o -name '*.ts' -o -name '*.js' -o -name '*.tla' \
    -o -name '*.cfg' -o -name '*.mmd' -o -name 'watch-pr' \
  \) -exec sed -i 's/\r$//' {} +
}

# Skills: every ported skill plus the adapter. Same-name folders are replaced.
# port/SKILLS.txt may be CRLF. Strip CR so the folder name is not "name<CR>".
n=0
while IFS= read -r s || [ -n "$s" ]; do
  s=${s//$'\r'/}
  [ -n "$s" ] || continue
  rm -rf "${base:?}/skills/$s"
  cp -R "$here/.claude/skills/$s" "$base/skills/$s"
  strip_cr "$base/skills/$s"
  n=$((n+1))
done < "$here/port/SKILLS.txt"
rm -rf "${base:?}/skills/pstack-claude-adapter"
cp -R "$here/.claude/skills/pstack-claude-adapter" "$base/skills/pstack-claude-adapter"
strip_cr "$base/skills/pstack-claude-adapter"
n=$((n+1))
echo "skills: $n folders -> $base/skills"

# Agents and roles file: keep the user's copies (model choices) unless --force.
copy_keep() {
  if [ -e "$2" ] && [ $force = 0 ]; then
    echo "kept   $2 (use --force to overwrite)"
  else
    cp "$1" "$2"
    sed -i 's/\r$//' "$2"
    echo "wrote  $2"
  fi
}
for f in "$here"/.claude/agents/*.md; do copy_keep "$f" "$base/agents/$(basename "$f")"; done
copy_keep "$here/.claude/pstack-models.md" "$base/pstack-models.md"

# Instructions: replace the marked pstack block, or append it.
block=$(sed 's/\r$//' "$here/CLAUDE.md")
if [ -f "$instr" ] && grep -q 'pstack-claude:begin' "$instr"; then
  python3 - "$instr" "$here/CLAUDE.md" <<'PY'
import re, sys
p, b = sys.argv[1], open(sys.argv[2], newline="").read().replace("\r\n", "\n").replace("\r", "\n").strip()
s = open(p, newline="").read().replace("\r\n", "\n").replace("\r", "\n")
s = re.sub(r"<!-- pstack-claude:begin -->.*?<!-- pstack-claude:end -->", lambda m: b, s, flags=re.S)
open(p, "w", newline="\n").write(s)
PY
  echo "updated pstack block in $instr"
else
  { [ -s "$instr" ] && printf '\n'; printf '%s\n' "$block"; } >> "$instr"
  sed -i 's/\r$//' "$instr"
  echo "added pstack block to $instr"
fi

if [ $ts = 1 ]; then
  mkdir -p "$rules"
  cp "$here/templates/rules/pstack-typescript.md" "$rules/"
  sed -i 's/\r$//' "$rules/pstack-typescript.md"
  echo "wrote  $rules/pstack-typescript.md"
fi

echo "done. Open Claude Code, type / and look for poteto-mode. Then run /setup-pstack."
echo "To keep poteto-mode on every turn: claude --agent poteto-mode"
