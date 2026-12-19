#!/usr/bin/env bash
# Import pinned tool repositories for the Manhwa project.
# Usage: bash tools/import-tools.sh [--group core|consistency|refinement|authoring|lettering|all] [--include-research] [--ids id1,id2]
# --ids imports only the listed manifest repo ids (for example: --ids comfyui,comfyui-ipadapter-plus).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$ROOT/tools/manifest.json"
GROUP="core"
INCLUDE_RESEARCH=0
IDS=""

while [ $# -gt 0 ]; do
  case "$1" in
    --group) GROUP="${2:-core}"; shift 2 ;;
    --include-research) INCLUDE_RESEARCH=1; shift ;;
    --ids) IDS="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

python3 - "$MANIFEST" "$GROUP" "$INCLUDE_RESEARCH" "$ROOT" "$IDS" <<'PY' > /tmp/manhwa_repos.tsv
import json, sys
manifest, group, include_research, root, ids = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
data = json.load(open(manifest, encoding="utf-8"))
groups = {"core", "consistency", "refinement", "authoring", "lettering", "all"}
if group not in groups:
    sys.exit(f"Unknown group: {group}. Use one of: {', '.join(sorted(groups))}")
wanted = {i.strip() for i in ids.split(",") if i.strip()}
known = {r["id"] for r in data["repos"]}
if wanted - known:
    sys.exit(f"Unknown repo ids: {', '.join(sorted(wanted - known))}")
for r in data["repos"]:
    if r.get("research_only") and not include_research:
        continue
    if wanted:
        if r["id"] not in wanted:
            continue
    elif group != "all" and r["group"] != group:
        continue
    print("\t".join([r["id"], r["repo"], r["commit"], r["license_file"], r["group"]]))
PY

mkdir -p "$ROOT/tools/repos"
COUNT=0
while IFS=$'\t' read -r id repo commit license_file group; do
  [ -z "$id" ] && continue
  dest="$ROOT/tools/repos/$id"
  if [ ! -f "$ROOT/$license_file" ]; then
    echo "MISSING license file: $license_file" >&2
    exit 1
  fi
  if [ -d "$dest/.git" ]; then
    echo "== $id (already imported, checking commit)"
    current="$(git -C "$dest" rev-parse HEAD || true)"
    if [ "$current" != "$commit" ]; then
      git -C "$dest" fetch --depth 1 origin "$commit"
      git -C "$dest" checkout --detach FETCH_HEAD
    fi
  else
    echo "== importing $id [$group] @ $commit"
    mkdir -p "$dest"
    git -C "$dest" init -q
    git -C "$dest" remote add origin "$repo"
    git -C "$dest" fetch --depth 1 origin "$commit"
    git -C "$dest" checkout -q --detach FETCH_HEAD
  fi
  printf "   %s: %s\n" "$id" "$(git -C "$dest" rev-parse --short HEAD)"
  COUNT=$((COUNT + 1))
done < /tmp/manhwa_repos.tsv

echo "Imported/verified $COUNT repositories in $ROOT/tools/repos"
echo "License copies: $ROOT/licenses/"
