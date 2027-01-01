#!/usr/bin/env bash
# Compare with fork release tags. Rebuilding the same unpublished candidate is fine.
set -euo pipefail
cd "$(dirname "$0")/.."
revision=$(cat android/fork-version.txt)
if [[ ! "$revision" =~ ^[1-9][0-9]{0,9}$ ]] || (( revision > 2100000000 )); then
  echo "Expected android/fork-version.txt to contain a version code from 1 to 2100000000." >&2
  exit 1
fi
tags=$(git tag --list 'android-joy-v1.0.*')
while IFS= read -r tag; do
  [[ -n "$tag" ]] || continue
  if [[ ! "$tag" =~ ^android-joy-v1\.0\.([1-9][0-9]{0,9})$ ]] || (( revision <= BASH_REMATCH[1] )); then
    echo "Choose a fork version code newer than $tag." >&2
    exit 1
  fi
done <<< "$tags"
echo "Fork release candidate 1.0.$revision"
