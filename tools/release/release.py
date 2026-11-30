#!/usr/bin/env python3
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Release steps around release-please (stdlib only). See RELEASING.md.

  find-draft              Finds the release draft release-please made when the
                          release pull request was merged. Writes found=false, or
                          found=true with tag_name and sha, to $GITHUB_OUTPUT
                          (to stdout without it).
  sync-version UPLUGIN MANIFEST
                          Sets "VersionName" to the version in release-please's
                          manifest and the whole number "Version" from it (0.3.0
                          is 300), keeping the descriptor's layout.
  pack PACKAGE ZIP        Zips a BuildPlugin package as Plugins/Scenario/,
                          without Intermediate/.
  check-files DIR VERSION Checks the zips and SHA256SUMS in DIR.
  check-draft TAG --dir D Checks the draft, its commit and its files (downloaded
                          into D) before the publish job publishes it.

gh runs with GH_TOKEN and GH_REPO from the environment. Errors print only this
script's own messages: API answers and gh output may hold private data.
"""
import argparse
import base64
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import zipfile

PREFIX = "unreal-plugin-v"
# The GitHub App that creates release-please's drafts and publishes them.
RELEASE_APP = "gh-actions-token-retriever-public[bot]"
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
TAG_RE = re.compile(r"^unreal-plugin-v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
UPLUGIN = "Plugins/Scenario/Scenario.uplugin"
ROOT_IN_ZIP = "Plugins/Scenario/"
SUMS = "SHA256SUMS"
DRAFT_FIELDS = (
    "map(select(.draft == true) | "
    "{id, tag_name, draft, prerelease, target_commitish, author: {login: .author.login}})"
)


class ReleaseError(Exception):
    """A failed check. Its message is ours and safe to print."""


def gh(args):
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=120, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ReleaseError(f"gh {args[0]} could not run ({type(error).__name__})") from None
    if done.returncode != 0:
        raise ReleaseError(f"gh {args[0]} failed with exit code {done.returncode}")
    return done.stdout


def version_number(version_name):
    """The whole number Unreal compares: major * 10000 + minor * 100 + patch."""
    match = re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version_name or "")
    if not match:
        raise ReleaseError(f"VersionName {version_name!r} is not X.Y.Z")
    major, minor, patch = (int(part) for part in match.groups())
    if minor > 99 or patch > 99:
        raise ReleaseError(f"VersionName {version_name} has a part above 99, which Version cannot hold")
    return major * 10000 + minor * 100 + patch


def find_draft(repo, run=gh):
    if not REPO_RE.match(repo or ""):
        raise ReleaseError("GH_REPO must identify an owner/repository")
    output = run(["api", f"repos/{repo}/releases?per_page=100", "--paginate", "--jq", DRAFT_FIELDS])
    drafts = []
    for line in output.splitlines():
        if not line.strip():
            continue
        page = json.loads(line)
        if not isinstance(page, list):
            raise ReleaseError("GitHub returned an invalid release list")
        for release in page:
            if not isinstance(release, dict):
                raise ReleaseError("GitHub returned an invalid release")
            tag = release.get("tag_name")
            if release.get("draft") is True and isinstance(tag, str) and tag.startswith(PREFIX):
                drafts.append(release)
    if len(drafts) > 1:
        raise ReleaseError("More than one unreal-plugin release draft exists; delete the extra ones first")
    if not drafts:
        return {"found": "false"}
    draft = drafts[0]
    if not TAG_RE.match(draft["tag_name"]) or draft.get("prerelease") is not False:
        raise ReleaseError("The release draft must have a stable unreal-plugin-vX.Y.Z tag")
    if (draft.get("author") or {}).get("login") != RELEASE_APP:
        raise ReleaseError("The release draft was not created by the release GitHub App")
    sha = draft.get("target_commitish")
    if not isinstance(sha, str) or not SHA_RE.match(sha):
        raise ReleaseError("The release draft must target a full commit SHA, not a branch")
    if not isinstance(draft.get("id"), int) or draft["id"] <= 0:
        raise ReleaseError("The release draft has no valid release ID")
    return {"found": "true", "tag_name": draft["tag_name"], "sha": sha.lower(), "release_id": str(draft["id"])}


def sync_version(path, manifest):
    """Writes VersionName and Version in place from the manifest, keeping the file's layout.

    release-please's JSON updater would rewrite the whole descriptor (every inline
    array on its own lines), so the two fields are replaced as text. Returns True
    when the file changed.
    """
    path = pathlib.Path(path)
    version = json.loads(pathlib.Path(manifest).read_text(encoding="utf-8")).get(".")
    number = version_number(version)
    text = path.read_text(encoding="utf-8-sig")
    updated = text
    for field, value in (("VersionName", f'"{version}"'), ("Version", str(number))):
        pattern = r'^(\s*"' + field + r'"\s*:\s*)("[^"\n]*"|\d+)'
        updated, count = re.subn(pattern, lambda m, value=value: m.group(1) + value, updated, count=1, flags=re.M)
        if count != 1:
            raise ReleaseError(f"{path.name} has no {field} field")
    if json.loads(updated).get("VersionName") != version or json.loads(updated).get("Version") != number:
        raise ReleaseError(f"{path.name} did not take version {version}")
    if updated == text:
        return False
    path.write_text(updated, encoding="utf-8")
    return True


def pack(package, zip_path):
    """Zips a BuildPlugin package under Plugins/Scenario/, sorted, without Intermediate/."""
    package = pathlib.Path(package)
    if not (package / "Scenario.uplugin").is_file():
        raise ReleaseError(f"{package} is not a BuildPlugin package (no Scenario.uplugin)")
    files = sorted(
        path for path in package.rglob("*")
        if path.is_file() and path.relative_to(package).parts[0] != "Intermediate"
    )
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo.from_file(path, ROOT_IN_ZIP + path.relative_to(package).as_posix())
            info.compress_type = zipfile.ZIP_DEFLATED
            with path.open("rb") as source:
                archive.writestr(info, source.read())
    return len(files)


def check_zip(zip_path, version):
    name = pathlib.Path(zip_path).name
    match = re.fullmatch(rf"Scenario-{re.escape(version)}-UE\d+\.\d+-(Mac|Win64)\.zip", name)
    if not match:
        raise ReleaseError(f"{name}: expected Scenario-{version}-UE<x.y>-Mac.zip or -Win64.zip")
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        outside = [entry for entry in names if not entry.startswith(ROOT_IN_ZIP)]
        if outside:
            raise ReleaseError(f"{name}: {len(outside)} entries outside {ROOT_IN_ZIP}")
        if any(entry.startswith(ROOT_IN_ZIP + "Intermediate/") for entry in names):
            raise ReleaseError(f"{name}: holds Intermediate/")
        if not any(entry.startswith(f"{ROOT_IN_ZIP}Binaries/{match.group(1)}/") for entry in names):
            raise ReleaseError(f"{name}: no Binaries/{match.group(1)}/")
        try:
            descriptor = json.loads(archive.read(UPLUGIN).decode("utf-8-sig"))
        except KeyError:
            raise ReleaseError(f"{name}: no {UPLUGIN}") from None
    if descriptor.get("VersionName") != version or descriptor.get("Version") != version_number(version):
        raise ReleaseError(f"{name}: Scenario.uplugin is not version {version}")
    return match.group(1)


def check_files(directory, version):
    """Every zip is listed in SHA256SUMS with its hash, and SHA256SUMS lists nothing else."""
    directory = pathlib.Path(directory)
    names = sorted(path.name for path in directory.iterdir() if path.is_file())
    zips = [name for name in names if name.endswith(".zip")]
    others = [name for name in names if name not in zips and name != SUMS]
    if others:
        raise ReleaseError(f"Unexpected release files: {', '.join(others)}")
    if SUMS not in names:
        raise ReleaseError(f"{SUMS} is missing")
    listed = {}
    for line in (directory / SUMS).read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](\S+)", line.strip())
        if not match:
            raise ReleaseError(f"{SUMS} has a line that is not '<sha256>  <file>'")
        listed[match.group(2)] = match.group(1)
    if sorted(listed) != zips:
        raise ReleaseError(f"{SUMS} must list exactly the zips: {', '.join(zips) or 'none'}")
    platforms = set()
    for name in zips:
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != listed[name]:
            raise ReleaseError(f"{name} does not match its SHA-256 in {SUMS}")
        platforms.add(check_zip(directory / name, version))
    if "Mac" not in platforms:
        raise ReleaseError("No macOS zip")
    return zips


def check_draft(repo, tag, directory, run=gh):
    if not TAG_RE.match(tag or ""):
        raise ReleaseError("The tag must be unreal-plugin-vX.Y.Z")
    draft = find_draft(repo, run)
    if draft["found"] != "true" or draft["tag_name"] != tag:
        raise ReleaseError(f"{tag} is not the release draft")
    version = tag[len(PREFIX):]
    content = run(["api", f"repos/{repo}/contents/{UPLUGIN}?ref={draft['sha']}", "--jq", ".content"])
    descriptor = json.loads(base64.b64decode(content).decode("utf-8-sig"))
    if descriptor.get("VersionName") != version or descriptor.get("Version") != version_number(version):
        raise ReleaseError(f"Scenario.uplugin at the release commit is not version {version}")
    directory = pathlib.Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise ReleaseError(f"{directory} must be empty")
    run(["release", "download", tag, "--repo", repo, "--dir", str(directory)])
    return check_files(directory, version)


def write_outputs(outputs):
    lines = "".join(f"{key}={value}\n" for key, value in outputs.items())
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(lines)
    else:
        sys.stdout.write(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("find-draft")
    sync = commands.add_parser("sync-version")
    sync.add_argument("uplugin")
    sync.add_argument("manifest")
    packer = commands.add_parser("pack")
    packer.add_argument("package")
    packer.add_argument("zip")
    files = commands.add_parser("check-files")
    files.add_argument("dir")
    files.add_argument("version")
    draft = commands.add_parser("check-draft")
    draft.add_argument("tag")
    draft.add_argument("--dir", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "find-draft":
            write_outputs(find_draft(os.environ.get("GH_REPO")))
        elif args.command == "sync-version":
            print("Version updated" if sync_version(args.uplugin, args.manifest) else "Version already set")
        elif args.command == "pack":
            print(f"{pack(args.package, args.zip)} files in {pathlib.Path(args.zip).name}")
        elif args.command == "check-files":
            print("Checked: " + ", ".join(check_files(args.dir, args.version)))
        else:
            print("Checked: " + ", ".join(check_draft(os.environ.get("GH_REPO"), args.tag, args.dir)))
    except ReleaseError as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        print(f"::error::{args.command} failed ({type(error).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
