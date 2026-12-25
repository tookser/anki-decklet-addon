#!/usr/bin/env bash
# Run from the repository root:
# bash build.sh v1.2.3
set -euo pipefail

version=${1:?Usage: bash build.sh v1.2.3}
version=${version#v}
file="AnkiDecklets-$version.ankiaddon"
git archive --format=zip -o "$file" HEAD:ankidecklets -- . \
  ':!meta.json' ':!user_files' ':!tests' ':!**/__pycache__/**' ':!*.pyc'
unzip -p "$file" manifest.json | python3 -m json.tool >&2
unzip -t "$file" __init__.py >&2

echo "$file"

