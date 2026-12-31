#!/bin/sh
# Puts the 200 IQ skill into the instruction file your coding agent reads.
#   sh install.sh [FILE]            FILE is AGENTS.md when you name none
#   sh install.sh --remove [FILE]
# Running it again updates the skill; it is never added twice. Your own text in the file is not touched.
set -eu
start='<!-- 200-iq:start -->' end='<!-- 200-iq:end -->' url=https://raw.githubusercontent.com/Xer0bit/200-iq/main/skills/200-iq
remove=; [ "${1:-}" = --remove ] && { remove=1; shift; }
file=${1:-AGENTS.md}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

if [ -z "$remove" ]; then
  here=$(dirname "$0")/skills/200-iq/SKILL.md
  if [ -f "$here" ]; then cp "$here" "$tmp/raw"; else curl -fsSL "$url/SKILL.md" -o "$tmp/raw"; fi
  awk 'n>1; /^---$/{n++}' "$tmp/raw" | sed "s#(references/tools.md)#($url/references/tools.md)#" > "$tmp/skill"
  grep -q '^# 200 IQ' "$tmp/skill" || { echo "The skill could not be read. Nothing was changed." >&2; exit 1; }
fi

if [ -f "$file" ]; then
  s=$(grep -cxF "$start" "$file" || true); e=$(grep -cxF "$end" "$file" || true)
  [ "$s" = "$e" ] && [ "$s" -le 1 ] || { echo "$file has a broken 200-iq block. Repair or delete it by hand; nothing was changed." >&2; exit 1; }
  # everything outside our block, without the empty lines it leaves at the end
  awk -v a="$start" -v b="$end" '$0==a{skip=1} !skip{ if ($0=="") {gap=gap "\n"} else {printf "%s%s\n", gap, $0; gap=""} } $0==b{skip=0}' "$file" > "$tmp/own"
elif [ -n "$remove" ]; then echo "$file does not exist. Nothing to remove."; exit 0
else : > "$tmp/own"; mkdir -p "$(dirname "$file")"; fi

cp "$tmp/own" "$tmp/new"
if [ -z "$remove" ]; then { [ -s "$tmp/own" ] && echo; echo "$start"; cat "$tmp/skill"; echo "$end"; } >> "$tmp/new"; fi
cat "$tmp/new" > "$file"
[ -n "$remove" ] && echo "Removed from $file." || echo "200 IQ is in $file. Start a new session of your agent."
