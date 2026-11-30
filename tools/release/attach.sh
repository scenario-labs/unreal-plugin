#!/usr/bin/env bash
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
#
# Finishes a release on a Mac, since GitHub's runners have no Unreal Engine.
# Finds the draft release-please made when the release pull request was merged,
# builds and tests the plugin from the draft's commit in a separate worktree,
# packs Scenario-<version>-UE<x.y>-Mac.zip, attaches it with SHA256SUMS, and
# starts the publish job of .github/workflows/release-please.yml, which checks
# the files again and publishes the draft. Needs gh signed in with write access.
#
# Usage: tools/release/attach.sh [--no-publish]
# Engine: $UE_ROOT, as for tools/build.sh. Files go to Build/release-<version>/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
REPO="scenario-labs/unreal-plugin"
RELEASE_PY="$ROOT/tools/release/release.py"

publish=1
case "${1:-}" in
  "") ;;
  --no-publish) publish=0 ;;
  -h|--help) sed -n '4,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
  *) echo "Unknown option: $1 (see --help)" >&2; exit 2 ;;
esac

draft="$(GH_REPO="$REPO" GITHUB_OUTPUT= python3 "$RELEASE_PY" find-draft)"
tag="$(sed -n 's/^tag_name=//p' <<<"$draft")"
sha="$(sed -n 's/^sha=//p' <<<"$draft")"
if [ -z "$tag" ]; then
  echo "No release draft. Merge the release pull request first." >&2
  exit 1
fi
version="${tag#unreal-plugin-v}"
echo "Release draft $tag, commit $sha"

out="$ROOT/Build/release-$version"
work="$out/source"
dist="$out/dist"
if [ -e "$out" ]; then
  echo "$out exists: move it away first." >&2
  exit 1
fi
mkdir -p "$dist"
git -C "$ROOT" fetch --quiet origin "$sha"
git -C "$ROOT" worktree add --quiet --detach "$work" "$sha"
trap 'git -C "$ROOT" worktree remove --force "$work"' EXIT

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
(cd "$dist" && shasum -a 256 "$zip" > SHA256SUMS && cat SHA256SUMS)
python3 "$RELEASE_PY" check-files "$dist" "$version" --commit "$sha"

gh release upload "$tag" "$dist/$zip" "$dist/SHA256SUMS" --clobber --repo "$REPO"
echo "Attached $zip and SHA256SUMS to the draft."

if [ "$publish" = 1 ]; then
  gh workflow run release-please.yml --repo "$REPO" --ref main -f tag="$tag"
  echo "Publish job started: gh run list --repo $REPO --workflow release-please.yml"
else
  echo "Publish later: gh workflow run release-please.yml --repo $REPO --ref main -f tag=$tag"
fi
