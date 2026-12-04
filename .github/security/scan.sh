#!/usr/bin/env bash
set -euo pipefail

# Run from the checkout root. Use the same revision range for patches and metadata.
range=${1:?Pass a commit or base..head range}
tip=${range##*..}
[[ "$tip" =~ ^[0-9a-f]{40}$ && ( "$range" == "$tip" || "$range" =~ ^[0-9a-f]{40}\.\.[0-9a-f]{40}$ ) ]] || exit 2
revisions=("$range")
if [[ $# == 2 && "$range" == "$tip" && "$2" =~ ^[a-zA-Z0-9._/-]+$ ]]; then
  revisions+=(--not "--remotes=$2")
elif [[ $# != 1 ]]; then
  exit 2
fi

# An invalid or missing revision must fail even when there would be nothing to scan.
first_commit=$(git rev-list --max-count=1 "${revisions[@]}")
[[ -n "$first_commit" ]] || exit 0

identities=$(git log --format='%ae%n%ce' "${revisions[@]}")
if ! printf '%s\n' "$identities" | awk '
  tolower($0) !~ /^(([0-9]+[+])?[a-z0-9][a-z0-9-]*([[]bot[]])?@users[.]noreply[.]github[.]com|noreply@github[.]com)$/ { invalid = 1 }
  END { exit invalid }
'; then
  echo 'Git author and committer emails must be GitHub noreply addresses.' >&2
  exit 1
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
touch "$tmp/ignore"
options=(--config .github/security/gitleaks.toml --redact=100 --no-banner --ignore-gitleaks-allow --gitleaks-ignore-path "$tmp/ignore" --exit-code 10)

scan() {
  local mode=$1
  shift
  local status=0
  gitleaks "$mode" "${options[@]}" "$@" >/dev/null 2>&1 || status=$?
  case "$status" in
    0) ;;
    10) echo 'Sensitive data detected. Inspect the range locally with Gitleaks redaction enabled.' >&2; exit 1 ;;
    *) echo 'Gitleaks did not complete. Check the scanner installation and configuration.' >&2; exit 2 ;;
  esac
}

# Include merge diffs so changes introduced during conflict resolution are covered.
scan git --log-opts="-m ${revisions[*]}" .
# Stream NUL-delimited filenames, messages and raw identities, including both rename paths.
git -c core.quotePath=false log -m --root --no-renames --name-only -z --format='%an%n%ae%n%cn%n%ce%n%B' "${revisions[@]}" | tr '\000' '\n' | scan stdin

# Scan removed lines separately because the patch scanner focuses on added lines.
git log -m --root --no-renames --no-color --no-ext-diff --no-textconv --format= -p -U0 "${revisions[@]}" |
  awk '/^diff --git / { hunk = 0 } /^@@ / { hunk = 1 } hunk && /^-/ { print substr($0, 2) }' |
  scan stdin

python3 .github/security/check_files.py "${revisions[@]}"
