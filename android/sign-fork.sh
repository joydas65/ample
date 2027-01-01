#!/usr/bin/env bash
# Local signing only. This tool never generates keys and takes no password arguments.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
if [[ -n "${CI:-}" || -n "${GITHUB_ACTIONS:-}" || ! -t 0 || $# != 3 ]]; then
  echo "From the repo root in a local terminal: bash android/sign-fork.sh CANDIDATE_DIR KEYSTORE CERT_SHA256" >&2
  exit 2
fi
candidate=$1
keystore=$2
pin=${3//:/}
[[ -f "$keystore" && "$pin" =~ ^[a-fA-F0-9]{64}$ ]] || { echo 'Check keystore and trusted certificate fingerprint.' >&2; exit 1; }
[[ "$(git branch --show-current)" == release/android-fork && -z "$(git status --porcelain)" ]] ||
  { echo 'Use a clean release/android-fork checkout.' >&2; exit 1; }
[[ "$(cat "$candidate/commit.txt")" == "$(git rev-parse HEAD)" ]] ||
  { echo 'Artifact and checkout commits differ.' >&2; exit 1; }
bash android/check-fork-version.sh
unsigned="$candidate/ample-joy-unsigned.apk"
[[ "$(cd "$candidate" && shasum -a 256 ample-joy-unsigned.apk)" == "$(cat "$candidate/SHA256SUMS")" ]] ||
  { echo 'Unsigned APK checksum mismatch.' >&2; exit 1; }
python3 tests/android-bundle.py --fork-unsigned "$unsigned"

out="dist/android-joy-v1.0.$(cat android/fork-version.txt)"
mkdir -p dist
mkdir "$out" # Refuse to overwrite an earlier release.
apksigner sign --ks "$keystore" --ks-key-alias ample-joy --out "$out/candidate.apk" "$unsigned"
python3 tests/android-bundle.py --fork-signed "$out/candidate.apk" --certificate "$pin"
mv "$out/candidate.apk" "$out/ample-joy.apk"
(cd "$out" && shasum -a 256 ample-joy.apk > SHA256SUMS)
echo "Verified $out/ample-joy.apk. Test it on an emulator before publishing."
