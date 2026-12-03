#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
command -v google-chrome >/dev/null || { echo 'Google Chrome is required.' >&2; exit 1; }
profile=$(mktemp -d)
trap 'rm -rf -- "$profile"' EXIT
if ! google-chrome --headless --no-pdf-header-footer --disable-extensions \
    --disable-background-networking --user-data-dir="$profile/chrome" \
    --print-to-pdf="$profile/report.pdf" "file://$here/report.html" \
    >"$profile/chrome.log" 2>&1; then
  cat "$profile/chrome.log" >&2
  exit 1
fi
test -s "$profile/report.pdf"
if command -v pdfinfo >/dev/null; then
  pages=$(LC_ALL=C pdfinfo "$profile/report.pdf" | awk '/^Pages:/ {print $2}')
  [[ "$pages" == 9 ]] || { echo "Expected 9 report pages, got $pages." >&2; exit 1; }
fi
install -m 0644 "$profile/report.pdf" "$here/report.pdf"
printf 'Built %s\n' "$here/report.pdf"
