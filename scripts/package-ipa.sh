#!/bin/bash
# Turns an app built with CODE_SIGNING_ALLOWED=NO into an IPA that SideStore can install.
#
#   scripts/package-ipa.sh <path/to/App.app> <folder with the entitlements> <out.ipa>
#
# SideStore re-signs every bundle with the phone's own Apple ID, but it reads the entitlements each bundle asks for
# (App Groups, HealthKit) from the bundle's current signature. An unsigned build has none, so each bundle is ad-hoc
# signed ("-") here with its own entitlements file, innermost first: frameworks, then extensions and Watch apps, then
# the app. The entitlements for a bundle named X.app or X.appex are looked up as <folder>/X/X.entitlements, the layout
# XcodeGen writes for Ridgeline and Tripfold. A bundle with no file is signed without entitlements.
set -euo pipefail

app="$1"; ents="$2"
out="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
[ -d "$app" ] || { echo "no app at $app" >&2; exit 1; }

sign() {
  local bundle="$1" name ent
  name="$(basename "$bundle")"; name="${name%.*}"
  ent="$ents/$name/$name.entitlements"
  if [ -f "$ent" ]; then
    echo "sign $bundle with $ent"
    codesign --force --sign - --timestamp=none --generate-entitlement-der --entitlements "$ent" "$bundle"
  else
    echo "sign $bundle"
    codesign --force --sign - --timestamp=none "$bundle"
  fi
}

# Deepest paths first, so every bundle's nested code is already signed when its parent is.
while IFS= read -r path; do
  case "$path" in
    *.framework|*.dylib) codesign --force --sign - --timestamp=none "$path" ;;
    *.appex|*.app) sign "$path" ;;
  esac
done < <(find "$app" -mindepth 1 \( -name '*.framework' -o -name '*.dylib' -o -name '*.appex' -o -name '*.app' \) \
  | awk '{ print gsub("/", "/"), $0 }' | sort -rn | cut -d' ' -f2-)
sign "$app"

work="$(mktemp -d)"
mkdir "$work/Payload"
cp -R "$app" "$work/Payload/"
(cd "$work" && zip -qry "$out.tmp" Payload)
mv "$out.tmp" "$out"
rm -rf "$work"
codesign -d --entitlements - "$app" 2>/dev/null | head -40 || true
echo "wrote $out ($(du -h "$out" | cut -f1))"
