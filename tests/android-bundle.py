"""Verify the debug APK by default, or a fork release. Requires Android SDK command-line tools."""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
APK = ROOT / "android/app/build/outputs/apk/debug/app-debug.apk"
A = "{http://schemas.android.com/apk/res/android}"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def analyze(*args):
    # The APK contains binary XML. Decode it with the SDK's command-line tools.
    tool = shutil.which("apkanalyzer") or Path(os.environ["ANDROID_HOME"]) / "cmdline-tools/latest/bin/apkanalyzer"
    return subprocess.check_output([tool, *args, APK], text=True).strip()


def resource(kind, name):
    return analyze("resources", "value", "--config", "default", "--type", kind, "--name", name)


def verify_assets(apk):
    web = ROOT / "www"
    files = [p for p in web.rglob("*") if p.is_file() and p.name != ".DS_Store"]
    require({web / "index.html", web / "app.js", web / "styles.css"}.issubset(files), "Missing web entry files")
    for source in files:
        path = "assets/public/" + source.relative_to(web).as_posix()
        require(path in apk.namelist() and apk.read(path) == source.read_bytes(), f"Missing or stale {path}")

    plugins = {p["classpath"] for p in json.loads(apk.read("assets/capacitor.plugins.json"))}
    for name in ("com.capacitorjs.plugins.app.AppPlugin", "com.capacitorjs.plugins.haptics.HapticsPlugin"):
        require(name in plugins, f"Missing Capacitor plugin {name}")
    print(f"Verified {len(files)} packaged web files and App and Haptics plugins.")


def verify_entry_points(fork):
    namespace = json.loads((ROOT / "capacitor.config.json").read_text())["appId"]
    package = "com.joydas65.ample" if fork else namespace
    manifest = ElementTree.fromstring(analyze("manifest", "print"))
    require(manifest.get("package") == package, "Unexpected APK package")
    if fork:
        version = (ROOT / "android/fork-version.txt").read_text().strip()
        require(re.fullmatch(r"[1-9][0-9]{0,9}", version) and int(version) <= 2100000000,
                "Invalid fork version code")
        require(manifest.get(A + "versionCode") == version and
                manifest.get(A + "versionName") == "1.0." + version, "Unexpected fork version")
        require(manifest.find("application").get(A + "debuggable", "false") == "false", "Debuggable release")
        provider = manifest.find(f"./application/provider[@{A}name='androidx.core.content.FileProvider']")
        require(provider is not None and provider.get(A + "authorities") == package + ".fileprovider"
                and provider.get(A + "exported") == "false", "Wrong file provider")
        require(resource("string", "app_name") == resource("string", "title_activity_main") == "Ample (Joy)"
                and resource("string", "package_name") == package, "Wrong fork resources")
        print(f"Verified {package} 1.0.{version}, app label and private file provider.")
    target = namespace + ".MainActivity"
    activity = manifest.find(f"./application/activity[@{A}name='{target}']")
    require(activity is not None and activity.get(A + "exported") == "true", "Missing exported MainActivity")
    require(activity.find(f"meta-data[@{A}name='android.app.shortcuts'][@{A}resource]") is not None,
            "Missing launcher shortcut registration")

    # Release optimization shortens resource paths, so resolve the name in the APK.
    shortcuts = ElementTree.fromstring(analyze("resources", "xml", "--file", resource("xml", "shortcuts")))
    intent = shortcuts.find(f"shortcut[@{A}shortcutId='add_spend'][@{A}enabled='true']/intent")
    require(intent is not None and intent.get(A + "targetPackage") == package
            and intent.get(A + "targetClass") == target and intent.get(A + "data") == "nest://add"
            and intent.get(A + "action") == "android.intent.action.VIEW", "Invalid Add spend shortcut")

    tile = manifest.find(f"./application/service[@{A}name='{namespace}.AddSpendTileService']")
    require(tile is not None and tile.get(A + "exported") == "true"
            and tile.get(A + "permission") == "android.permission.BIND_QUICK_SETTINGS_TILE"
            and tile.find(f"intent-filter/action[@{A}name='android.service.quicksettings.action.QS_TILE']") is not None,
            "Invalid Quick Settings tile registration")
    print("Verified MainActivity, Add spend shortcut and Quick Settings tile registration.")


def verify_unsigned(apk):
    # Inspect both JAR signature entries and the v2/v3 block before the ZIP central directory.
    require(not any(re.match(r"META-INF/[^/]+\.(SF|RSA|DSA|EC)$", n, re.I) for n in apk.namelist()),
            "Unexpected JAR signature")
    with APK.open("rb") as stream:
        stream.seek(apk.start_dir - 16)
        require(stream.read(16) != b"APK Sig Block 42", "Unexpected APK signing block")


def verify_signer(fingerprint):
    require(re.fullmatch(r"[0-9a-f]{64}", fingerprint), "Expected a SHA-256 certificate fingerprint")
    report = subprocess.check_output(["apksigner", "verify", "--verbose", "--print-certs", APK], text=True)
    digests = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]+)$", report, re.M)
    require([value.lower() for value in digests] == [fingerprint], "Unexpected signer")
    print("Verified the APK signature and pinned certificate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fork-unsigned", type=Path, metavar="APK")
    mode.add_argument("--fork-signed", type=Path, metavar="APK")
    parser.add_argument("--certificate", help="Trusted signing certificate SHA-256 for --fork-signed")
    args = parser.parse_args()
    if bool(args.fork_signed) != bool(args.certificate):
        parser.error("--fork-signed and --certificate must be used together")
    fork = args.fork_unsigned or args.fork_signed
    if fork:
        APK = fork
        subprocess.run(["zipalign", "-c", "-P", "16", "4", APK], check=True)
        if args.fork_signed:
            verify_signer(args.certificate.lower().replace(":", ""))
    with ZipFile(APK) as apk:
        if args.fork_unsigned:
            verify_unsigned(apk)
        verify_assets(apk)
    verify_entry_points(fork)
