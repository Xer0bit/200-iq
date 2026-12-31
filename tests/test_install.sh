#!/bin/sh
# Checks install.sh: first time, twice, with the user's own text, removed, broken block, another file name.
set -eu
i=$(cd "$(dirname "$0")/.." && pwd)/install.sh; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; cd "$t"
sh "$i" >/dev/null; grep -q 'A danger you noticed\|a danger you noticed' AGENTS.md
printf '# Mine\n\nUse tabs.\n' > own.md; cp own.md before.md
sh "$i" own.md >/dev/null; cp own.md once.md; sh "$i" own.md >/dev/null; cmp once.md own.md; [ "$(grep -c '^# 200 IQ' own.md)" = 1 ]
echo 'Added later.' >> own.md; sh "$i" own.md >/dev/null; grep -qx 'Added later.' own.md; grep -qx 'Use tabs.' own.md
cp before.md own.md; sh "$i" own.md >/dev/null; sh "$i" --remove own.md >/dev/null; cmp before.md own.md
sh "$i" .rules/a/agent.md >/dev/null; [ -s .rules/a/agent.md ]
printf 'x\n<!-- 200-iq:start -->\ny\n' > bad.md; cp bad.md bad0.md; if sh "$i" bad.md 2>/dev/null; then exit 1; fi; cmp bad.md bad0.md
sh "$i" --remove none.md >/dev/null
echo ok
