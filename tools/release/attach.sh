#!/usr/bin/env bash
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
#
# Finishes a release on a Mac, since GitHub's runners have no Unreal Engine.
# Finds the draft release-please made when the release pull request was merged,
# builds and tests the plugin from the draft's commit in a separate worktree for
# each macOS zip release.py zip-names lists, packs Scenario-<version>-UE<x.y>-Mac.zip
# with that Unreal version, attaches them with SHA256SUMS, and
# starts the publish job of .github/workflows/release-please.yml, which checks
# the files again and publishes the draft. Needs gh signed in with write access.
# The Windows zips made by tools/release/build-win64.ps1 from the same commit,
# one per engine (release.py zip-names), are checked first, then attached with
# the macOS zips and listed in SHA256SUMS.
#
# Usage: tools/release/attach.sh [--no-publish] Scenario-<version>-UE<x.y>-Win64.zip ...
# Engines: $UE_PARENT/UE_<x.y> for each macOS zip, UE_PARENT defaulting to
# /Users/Shared/Epic Games (launcher installs). The builds run in /tmp; files go
# to Build/release-<version>/dist/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
REPO="scenario-labs/unreal-plugin"
RELEASE_PY="$ROOT/tools/release/release.py"
UE_PARENT="${UE_PARENT:-/Users/Shared/Epic Games}"

publish=1
windows=()
for arg in "$@"; do
  case "$arg" in
    --no-publish) publish=0 ;;
    -h|--help) sed -n '4,18p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *-Win64.zip)
      [ -f "$arg" ] || { echo "No file $arg" >&2; exit 2; }
      windows+=("$(cd "$(dirname "$arg")" && pwd -P)/$(basename "$arg")") ;;
    *) echo "Unknown option: $arg (see --help)" >&2; exit 2 ;;
  esac
done

draft="$(GH_REPO="$REPO" GITHUB_OUTPUT= python3 "$RELEASE_PY" find-draft)"
tag="$(sed -n 's/^tag_name=//p' <<<"$draft")"
sha="$(sed -n 's/^sha=//p' <<<"$draft")"
if [ -z "$tag" ]; then
  echo "No release draft. Merge the release pull request first." >&2
  exit 1
fi
version="${tag#unreal-plugin-v}"
echo "Release draft $tag, commit $sha"
# Before the build, so a Windows zip from another commit or version stops it early.
for zip in ${windows[@]+"${windows[@]}"}; do
  python3 "$RELEASE_PY" check-zip "$zip" "$version" --commit "$sha"
done
mac_engines=()
while read -r needed; do
  case "$needed" in
    *-Mac.zip) engine="${needed##*-UE}"; mac_engines+=("${engine%-Mac.zip}"); continue ;;
    *-Win64.zip) ;;
    *) continue ;;
  esac
  found=0
  for zip in ${windows[@]+"${windows[@]}"}; do
    [ "${zip##*/}" = "$needed" ] && found=1
  done
  if [ "$found" = 0 ]; then
    echo "Missing $needed: build it on Windows with tools/release/build-win64.ps1 first (RELEASING.md)." >&2
    exit 1
  fi
done < <(python3 "$RELEASE_PY" zip-names "$version")
for engine in ${mac_engines[@]+"${mac_engines[@]}"}; do
  if [ ! -x "$UE_PARENT/UE_$engine/Engine/Build/BatchFiles/RunUAT.sh" ]; then
    echo "No Unreal $engine in $UE_PARENT/UE_$engine: install it, or set UE_PARENT." >&2
    exit 1
  fi
done

out="$ROOT/Build/release-$version"
dist="$out/dist"
if [ -e "$out" ]; then
  echo "$out exists: move it away first." >&2
  exit 1
fi
mkdir -p "$dist"
# The build runs outside the home folder: the compiler records source paths in the binaries,
# which must not name the user (release.py check-zip refuses them). mktemp makes it private;
# pwd -P spells it /private/tmp, since Unreal's build accelerator expects one spelling of a path.
base="$(cd "$(mktemp -d /tmp/scenario-release.XXXXXX)" && pwd -P)"
cleanup() {
  for work in "$base"/UE*; do
    [ -d "$work" ] && git -C "$ROOT" worktree remove --force "$work"
  done
  rmdir "$base"
}
trap cleanup EXIT
git -C "$ROOT" fetch --quiet origin "$sha"

# One worktree per engine, so the builds share no intermediate files. The tests run in the
# release worktree, whatever SCENARIO_TEST_PROJECT the shell has.
names=()
for engine in ${mac_engines[@]+"${mac_engines[@]}"}; do
  work="$base/UE$engine"
  git -C "$ROOT" worktree add --quiet --detach "$work" "$sha"
  (cd "$work" && export UE_ROOT="$UE_PARENT/UE_$engine" && tools/build.sh --host && SCENARIO_TEST_PROJECT="$work/ScenarioHost.uproject" tools/test.sh)
  package="$work/Build/Scenario-$version-UE$engine"
  if [ ! -d "$package" ]; then
    echo "Expected the package folder Build/Scenario-$version-UE$engine in the release worktree." >&2
    exit 1
  fi
  zip="Scenario-$version-UE$engine-Mac.zip"
  python3 "$RELEASE_PY" pack "$package" "$dist/$zip"
  names+=("$zip")
done
for windows_zip in ${windows[@]+"${windows[@]}"}; do
  name="${windows_zip##*/}"
  if [ -e "$dist/$name" ]; then
    echo "Two Windows zips are named $name." >&2
    exit 1
  fi
  cp "$windows_zip" "$dist/$name"
  names+=("$name")
done
(cd "$dist" && shasum -a 256 "${names[@]}" > SHA256SUMS && cat SHA256SUMS)
python3 "$RELEASE_PY" check-files "$dist" "$version" --commit "$sha"

(cd "$dist" && gh release upload "$tag" "${names[@]}" SHA256SUMS --clobber --repo "$REPO")
echo "Attached ${names[*]} and SHA256SUMS to the draft."

if [ "$publish" = 1 ]; then
  gh workflow run release-please.yml --repo "$REPO" --ref main -f tag="$tag"
  echo "Publish job started: gh run list --repo $REPO --workflow release-please.yml"
else
  echo "Publish later: gh workflow run release-please.yml --repo $REPO --ref main -f tag=$tag"
fi
