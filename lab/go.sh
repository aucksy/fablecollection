#!/usr/bin/env bash
# Watch the newest lab run on a branch, then collect every photo into one folder.
#   go.sh <branch> <output folder>
set -u
R=aucksy/fablecollection; B="$1"; OUT="$2"
SHA=$(git rev-parse HEAD)
for i in $(seq 1 12); do ID=$(gh run list -R $R -b "$B" -w lab -L 5 --json databaseId,headSha -q ".[]|select(.headSha==\"$SHA\")|.databaseId" | head -1); [ -n "$ID" ] && break; sleep 5; done
[ -n "${ID:-}" ] || { echo "no lab run for $SHA"; exit 1; }
for i in $(seq 1 90); do s=$(gh run view $ID -R $R --json status -q .status 2>/dev/null); [ "$s" = completed ] && break; sleep 15; done
echo "run $ID"; gh run view $ID -R $R --json jobs -q '.jobs[]|"\(.name): \(.conclusion)"'
rm -rf "$OUT.tmp"; mkdir -p "$OUT.tmp" "$OUT"; gh run download $ID -R $R -D "$OUT.tmp" 2>/dev/null
find "$OUT.tmp" \( -name '*.png' -o -name '*.mp4' \) -exec mv -f {} "$OUT/" \; ; rm -rf "$OUT.tmp"; ls "$OUT" | wc -l
