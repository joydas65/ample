# Android releases for joydas65/ample

The fork installs as **Ample (Joy)** with ID `com.joydas65.ample`. It can coexist with official Ample. Neither installation can update the other. To move data, keep the original app installed, make a private backup, preview and restore it in the fork, then verify balances and history after relaunch. The fork uses `Ample-Joy-backup-` in Documents/Ample. Both installations can handle external `nest://add` links, so Android may offer a choice. The shortcut and Quick Settings tile target their own installation.

## Build a candidate

Keep the inherited **Build APK** workflow disabled on the fork. Keep `main` synchronized with the original project. Work on `release/android-fork` in a separate checkout. Merge reviewed changes from the synchronized main into that branch. Keep the fork's Gradle and workflow changes out of upstream pull requests.

1. Increment the integer in `android/fork-version.txt` before each new published version. Code N becomes version 1.0.N. Rebuilds of an unpublished candidate may reuse N. Keep published tags so the version check can reject reuse.
2. Confirm that the remote named `fork` points to `joydas65/ample`. Push only the release branch with `git push fork HEAD:refs/heads/release/android-fork`.
3. Check [Actions](https://github.com/joydas65/ample/actions) for **Android fork candidate** on the intended commit. Its read-only job runs the JS suite and release unit tests, builds unsigned and verifies the APK. No signing secrets belong in GitHub. The artifact expires after 14 days.

For local checks use Node 24, JDK 21, the Android 36 SDK, current command-line tools and Build Tools 35.0.0. Set `JAVA_HOME`, `ANDROID_HOME` and add their tools to PATH. From the repo root run

```bash
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/build-tools/35.0.0:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
bash android/check-fork-version.sh
bash tests/android-fork.sh
npm ci
npm test
npm run sync
(cd android && ./gradlew --no-daemon :app:assembleRelease :app:testReleaseUnitTest)
python3 tests/android-bundle.py --fork-unsigned android/app/build/outputs/apk/release/app-release-unsigned.apk
```

## Verify the download

Use a clean, reviewed checkout of that commit. Set `RUN_ID` and `ATTEMPT` from the successful Actions run. Confirm the head repository, branch, full commit and run attempt. Download into an empty directory and compare the SHA-256 digest against the build log as well as the bundled checksum.

```bash
gh run view "$RUN_ID" --repo joydas65/ample --json headBranch,headSha,conclusion,attempt,url
candidate=$(mktemp -d)
gh run download "$RUN_ID" --repo joydas65/ample \
  --name "ample-joy-unsigned-$(git rev-parse HEAD)-$ATTEMPT" --dir "$candidate"
test "$(cat "$candidate/commit.txt")" = "$(git rev-parse HEAD)"
(cd "$candidate" && shasum -a 256 -c SHA256SUMS)
python3 tests/android-bundle.py --fork-unsigned "$candidate/ample-joy-unsigned.apk"
```

Stop on any mismatch. The checksum detects transfer errors. Review the source and workflow before trusting the artifact.

## Sign locally only after owner approval

The signing helper never creates a key. Obtain explicit approval before generating a dedicated long-lived key. Keep the encrypted keystore outside all repositories, use alias `ample-joy`, and keep a secure independent backup of the key and recovery details. Preserve the original certificate SHA-256 fingerprint separately. Losing this key can prevent future updates. Never send a password in chat, put it on the command line or save it to GitHub.

With fresh fork tags, the approved keystore path in `KEYSTORE` and the trusted public certificate fingerprint in `CERT_SHA256`, run from the repository root in a local terminal

```bash
git fetch fork 'refs/tags/android-joy-v1.0.*:refs/tags/android-joy-v1.0.*'
bash android/sign-fork.sh "$candidate" "$KEYSTORE" "$CERT_SHA256"
```

Enter the password only at the Android SDK prompt. The helper verifies the source revision, version, unsigned checksum and package before signing. It checks the signature against the pinned certificate and rechecks the bundle. Use only the verified `ample-joy.apk` and `SHA256SUMS` under `dist/android-joy-v1.0.N/`. A failed attempt may leave a candidate in that directory. Investigate before retrying.

## Validate and publish

1. Use an isolated Android emulator and fictional data. Test a fresh install, a cold launch, Add spend from the launcher shortcut, and the Quick Settings tile. Make a dated backup and confirm its filename. Confirm the official app and its backup remain intact.
2. Test an upgrade from the last signed fork release with the same certificate. For the first release, use a separate local rehearsal with two increasing codes and the same signing identity. Record an offline expense, restart, install the newer build with `adb -s "$EMULATOR" install -r "$APK"` and check the expense appears once, balances and goals match, and backup and restore still work. Never uninstall to force a failed upgrade.
3. After approval to publish, create a release **only** in `joydas65/ample` using tag `android-joy-v1.0.N` at the exact tested commit. Attach only the signed `ample-joy.apk` and its checksum. Include the application ID, public certificate fingerprint and verification results in the notes. Download and verify the published bytes. Fix regressions with a higher version code.

See [Android app signing](https://developer.android.com/studio/publish/app-signing), [apksigner](https://developer.android.com/tools/apksigner) and [versioning](https://developer.android.com/studio/publish/versioning).
