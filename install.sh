#!/usr/bin/env bash
# Install the pstack VS Code Copilot port.
#   ./install.sh project [DIR]   copy into DIR/.github (default: current directory)
#   ./install.sh user            copy into ~/.copilot (all your workspaces)
# Options:
#   --force                  overwrite agent files and the roles file you already have
#                            (they hold your /setup-pstack model choices)
#   --with-ts-instructions   also install an instructions file that applies
#                            typescript-best-practices to *.ts / *.tsx automatically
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
  project) base=$(cd "$dir" && pwd)/.github; instr="$base/copilot-instructions.md"; instr_dir="$base/instructions" ;;
  user) base="$HOME/.copilot"; instr="$base/copilot-instructions.md"; instr_dir="$base/instructions" ;;
  *) sed -n '2,10p' "$0"; exit 2 ;;
esac

mkdir -p "$base/skills" "$base/agents"

# Skills: every ported skill plus the adapter. Same-name folders are replaced.
n=0
for s in $(tr -d '\r' < "$here/port/SKILLS.txt") pstack-copilot-adapter; do
  rm -rf "${base:?}/skills/$s"
  cp -R "$here/.github/skills/$s" "$base/skills/$s"
  n=$((n+1))
done
echo "skills: $n folders -> $base/skills"

# Agents and roles file: keep the user's copies (model choices) unless --force.
copy_keep() {
  if [ -e "$2" ] && [ $force = 0 ]; then echo "kept   $2 (use --force to overwrite)"; else cp "$1" "$2"; echo "wrote  $2"; fi
}
for f in "$here"/.github/agents/*.agent.md; do copy_keep "$f" "$base/agents/$(basename "$f")"; done
copy_keep "$here/.github/pstack-models.md" "$base/pstack-models.md"

# Instructions: replace the marked pstack block, or append it.
block=$(cat "$here/.github/copilot-instructions.md")
if [ -f "$instr" ] && grep -q 'pstack-copilot:begin' "$instr"; then
  python3 - "$instr" "$here/.github/copilot-instructions.md" <<'PY'
import re, sys
p, b = sys.argv[1], open(sys.argv[2]).read().strip()
s = open(p).read()
s = re.sub(r"<!-- pstack-copilot:begin -->.*?<!-- pstack-copilot:end -->", lambda m: b, s, flags=re.S)
open(p, "w").write(s)
PY
  echo "updated pstack block in $instr"
else
  { [ -s "$instr" ] && printf '\n'; printf '%s\n' "$block"; } >> "$instr"
  echo "added pstack block to $instr"
fi

if [ $ts = 1 ]; then
  mkdir -p "$instr_dir"
  cp "$here/templates/instructions/pstack-typescript.instructions.md" "$instr_dir/"
  echo "wrote  $instr_dir/pstack-typescript.instructions.md"
fi

echo "done. Open a new Copilot chat, type / and look for poteto-mode. Then run /setup-pstack."
