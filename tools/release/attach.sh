#!/usr/bin/env bash
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
#
# Finishes a release on a Mac, since GitHub's runners have no Unreal Engine.
# Finds the draft release-please made when the release pull request was merged,
# builds and tests the plugin from the draft's commit in a separate worktree,
# packs Scenario-<version>-UE<x.y>-Mac.zip, attaches it with SHA256SUMS, and
# starts the publish job of .github/workflows/release-please.yml, which checks
# the files again and publishes the draft. Needs gh signed in with write access.
# The Windows zips made by tools/release/build-win64.ps1 from the same commit,
# one per engine (release.py zip-names), are checked first, then attached with
# the macOS zip and listed in SHA256SUMS.
#
# Usage: tools/release/attach.sh [--no-publish] Scenario-<version>-UE<x.y>-Win64.zip ...
# Engine: $UE_ROOT, as for tools/build.sh. The build runs in /tmp; files go to
# Build/release-<version>/dist/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
REPO="scenario-labs/unreal-plugin"
RELEASE_PY="$ROOT/tools/release/release.py"

publish=1
windows=()
for arg in "$@"; do
  case "$arg" in
    --no-publish) publish=0 ;;
    -h|--help) sed -n '4,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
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
while read -r needed; do
  case "$needed" in *-Win64.zip) ;; *) continue ;; esac
  found=0
  for zip in ${windows[@]+"${windows[@]}"}; do
    [ "${zip##*/}" = "$needed" ] && found=1
  done
  if [ "$found" = 0 ]; then
    echo "Missing $needed: build it on Windows with tools/release/build-win64.ps1 first (RELEASING.md)." >&2
    exit 1
  fi
done < <(python3 "$RELEASE_PY" zip-names "$version")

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
work="$(cd "$(mktemp -d /tmp/scenario-release.XXXXXX)" && pwd -P)/source"
git -C "$ROOT" fetch --quiet origin "$sha"
git -C "$ROOT" worktree add --quiet --detach "$work" "$sha"
trap 'git -C "$ROOT" worktree remove --force "$work"; rmdir "${work%/source}"' EXIT

# The tests run in the release worktree, whatever SCENARIO_TEST_PROJECT the shell has.
(cd "$work" && tools/build.sh --host && SCENARIO_TEST_PROJECT="$work/ScenarioHost.uproject" tools/test.sh)

packages=("$work"/Build/Scenario-"$version"-UE*)
if [ "${#packages[@]}" -ne 1 ] || [ ! -d "${packages[0]}" ]; then
  echo "Expected one package folder Build/Scenario-$version-UE<x.y> in the release worktree." >&2
  exit 1
fi
engine="${packages[0]##*-UE}"
zip="Scenario-$version-UE$engine-Mac.zip"
python3 "$RELEASE_PY" pack "${packages[0]}" "$dist/$zip"
names=("$zip")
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
