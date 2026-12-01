#!/usr/bin/env bash
set -euo pipefail

repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd -- "$repo_dir"
mkdir -p out
profile_dir=$(mktemp -d)
trap 'rm -rf -- "$profile_dir"' EXIT

pandoc --standalone --css ../docs/report-print.css docs/report-draft.md -o out/report-draft.html
report_url=$(python -c 'from pathlib import Path; print(Path("out/report-draft.html").resolve().as_uri())')
google-chrome --headless --no-sandbox --no-first-run --disable-background-networking \
  --disable-dev-shm-usage --user-data-dir="$profile_dir" --no-pdf-header-footer \
  --print-to-pdf="$repo_dir/out/report-draft.pdf" "$report_url"
