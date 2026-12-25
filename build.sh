#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
mkdir -p "$home/managed-skills"
HOME="$home" node node_modules/@knolo/box/bin/knolo-box.mjs init --config "$home/box.config.json" --skills "$root/skills" --managed-skills "$home/managed-skills" --agent wavepublisher >/dev/null
HOME="$home" node node_modules/@knolo/box/bin/knolo-box.mjs build --config "$home/box.config.json"
cmp evidence/skills.v5 "$home/.knolo/box/skills.v5"
echo 'Rebuilt image byte-identical to shipped V5 image.'
