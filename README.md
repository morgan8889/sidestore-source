# SideStore source for Nick's apps

The [SideStore](https://sidestore.io) source for Ridgeline and Tripfold. Each phone adds it once, and new builds show
up in SideStore as an Update button. Everything here is public on purpose: the IPAs, icons and `source.json` have to
download without a sign-in. The apps' code stays in their own private repos.

**Add to SideStore:** Sources, +, then paste

```
https://raw.githubusercontent.com/morgan8889/sidestore-source/main/source.json
```

## How a build gets here

Each app repo has a **SideStore IPA** workflow (Actions tab, Run workflow, or push a `sidestore-v*` tag). It:

1. Builds the iPhone app on a GitHub macOS runner with code signing off, so no signing secrets live in CI.
2. Ad-hoc signs each bundle with its entitlements (`scripts/package-ipa.sh`), because SideStore reads the App Groups
   and HealthKit an app asks for from its signature, and zips it into an IPA.
3. Uploads the IPA as a release here, named `<app>-<version>-<build>`.
4. Adds the build to `source.json` (`scripts/update_source.py`) and pushes it.

SideStore then re-signs the IPA with the phone's own Apple ID. It changes the bundle ID and renames the App Group as
it does, so both apps look up the App Group they were signed with (`Shared/AppGroup.swift` in each repo).

## Setup (once)

- This repo must be **public** (Settings, General, Danger Zone, Change visibility).
- A fine-grained personal access token with **Contents: Read and write** on this repo only, saved as the
  `SIDESTORE_SOURCE_TOKEN` secret in `ridgeline` and `tripfold` (Settings, Secrets and variables, Actions).

## Keep out of here

Nothing secret: anyone with the link can download these IPAs, so no keys or tokens may be built into the apps.
