#!/usr/bin/env python3
"""Add a new build of one app to source.json.

Run by the app repos' "SideStore IPA" workflows after they upload an IPA to this repo's releases:

    python3 scripts/update_source.py --bundle-id com.morgan8889.ridgeline --version 0.1.0 --build 42 \
        --ipa Ridgeline.ipa --url https://github.com/.../Ridgeline.ipa --min-os 26.0 --notes "..."

The newest build goes first in the app's `versions`, and the app's top-level `version`, `versionDate`,
`downloadURL` and `size` are set to it too, because SideStore refuses a source without a top-level `downloadURL`
(SideStore issue #735). Only the last KEEP builds are listed.
"""
import argparse
import datetime
import json
import os
import sys

KEEP = 5
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source.json")


def add_build(source: dict, bundle_id: str, version: str, build: str, size: int, url: str,
              min_os: str, notes: str, date: str) -> dict:
    app = next((a for a in source["apps"] if a["bundleIdentifier"] == bundle_id), None)
    if app is None:
        raise SystemExit(f"{bundle_id} isn't in source.json: add the app entry by hand first")
    entry = {
        "version": version,
        "buildVersion": build,
        "date": date,
        "localizedDescription": notes,
        "downloadURL": url,
        "size": size,
        "minOSVersion": min_os,
    }
    versions = [v for v in app.get("versions", []) if not (v["version"] == version and v.get("buildVersion") == build)]
    app["versions"] = [entry] + versions[: KEEP - 1]
    app.update({"version": version, "versionDate": date, "downloadURL": url, "size": size,
                "versionDescription": notes})
    return source


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bundle-id", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--build", required=True)
    p.add_argument("--ipa", required=True, help="path to the IPA, for its size")
    p.add_argument("--url", required=True)
    p.add_argument("--min-os", required=True)
    p.add_argument("--notes", default="")
    a = p.parse_args()
    with open(SOURCE) as f:
        source = json.load(f)
    date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    add_build(source, a.bundle_id, a.version, a.build, os.path.getsize(a.ipa), a.url, a.min_os,
              a.notes or f"Build {a.build}", date)
    with open(SOURCE, "w") as f:
        json.dump(source, f, indent=2)
        f.write("\n")
    print(f"source.json: {a.bundle_id} {a.version} ({a.build})", file=sys.stderr)


if __name__ == "__main__":
    main()
