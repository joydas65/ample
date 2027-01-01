#!/usr/bin/env bash
# Exercise version reuse and CI signing guards in a disposable repository, without any signing inputs.
set -euo pipefail
cd "$(dirname "$0")/.."
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
mkdir "$scratch/android"
cp android/check-fork-version.sh "$scratch/android/"
if CI=true bash android/sign-fork.sh unused unused unused; then
  echo 'The signer must refuse CI.' >&2
  exit 1
fi
cd "$scratch"
git init -q
git -c user.name=Test -c user.email=test@example.invalid -c commit.gpgsign=false commit -q --allow-empty -m baseline
git tag --no-sign v1.0.999
echo 1 > android/fork-version.txt
bash android/check-fork-version.sh
git tag --no-sign android-joy-v1.0.9
for rejected in 0 01 2 9 2100000001 invalid; do
  echo "$rejected" > android/fork-version.txt
  if bash android/check-fork-version.sh 2>/dev/null; then
    echo "Incorrectly accepted $rejected" >&2
    exit 1
  fi
done
echo 10 > android/fork-version.txt
bash android/check-fork-version.sh
echo 'Fork release checks passed.'
