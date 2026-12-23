#!/usr/bin/env python3
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Release steps around release-please (stdlib only). See RELEASING.md.

  find-draft              Finds the release draft release-please made when the
                          release pull request was merged. Writes found=false, or
                          found=true with tag_name and sha, to $GITHUB_OUTPUT
                          (to stdout without it).
  sync-version UPLUGIN MANIFEST
                          Sets "VersionName" to the version in release-please's
                          manifest and the whole number "Version" from it (1.2.3
                          is 10203), keeping the descriptor's layout.
  pack PACKAGE ZIP        Zips a BuildPlugin package as Plugins/Scenario/,
                          without Intermediate/.
  check-zip ZIP VERSION [--commit SHA]
                          Checks one zip's name, layout, version, engine and
                          module binaries, and with SHA that it was built from
                          that commit.
  check-files DIR VERSION [--commit SHA]
                          Checks the zips and SHA256SUMS in DIR, that every zip
                          a release carries is there, and with SHA that each
                          zip was built from that commit.
  zip-names VERSION       Prints the names of the zips every release carries.
  check-draft TAG --dir D [--publish]
                          Checks the draft, its commit and its files (downloaded
                          into D); with --publish, then publishes that release
                          if nothing changed since the check.

gh runs with GH_TOKEN and GH_REPO from the environment, git in this checkout. Errors print only this
script's own messages: API answers and gh output may hold private data.
"""
import argparse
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


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
# What BuildPlugin copies unchanged from the plugin's folder into the package.
COPIED_DIRS = ("Source", "Resources", "Content")
# The zips every release carries, as (engine, platform), which the README's Install section offers:
# Windows for each supported engine, macOS for the engines the release Mac has. macOS with Unreal 5.6
# and 5.7 builds from source with the installer.
RELEASE_ZIPS = (("5.6", "Win64"), ("5.7", "Win64"), ("5.8", "Win64"), ("5.9", "Win64"), ("5.8", "Mac"), ("5.9", "Mac"))
# An editor module's library in Binaries/<platform>/.
MODULE_FILES = {"Win64": "UnrealEditor-{}.dll", "Mac": "libUnrealEditor-{}.dylib"}
# A folder in someone's home. Compilers record source paths in binaries and debug files, so a
# package built under /Users/<name>/ or C:\Users\<name>\ would publish that name. A drive letter
# makes it a Windows path, written with either slash; a name holds no control bytes (a debug file can
# split a path across its pages, with other data in between).
HOME_PATH_RE = re.compile(
    rb"(?<![A-Z]:)/Users/(?!Shared/)[^/\x00-\x20\x7f]+/"
    rb"|[A-Z]:[\\/]+Users[\\/]+(?!Public[\\/])[^\\/\x00-\x20\x7f]+[\\/]", re.IGNORECASE)


class ReleaseError(Exception):
    """A failed check. Its message is ours and safe to print."""


def _run(tool, args):
    try:
        done = subprocess.run([tool, *args], capture_output=True, text=True, timeout=300, check=False, cwd=REPO_ROOT)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ReleaseError(f"{tool} {args[0]} could not run ({type(error).__name__})") from None
    if done.returncode != 0:
        raise ReleaseError(f"{tool} {args[0]} failed with exit code {done.returncode}")
    return done.stdout


def gh(args):
    return _run("gh", args)


def git(args):
    return _run("git", args)


def blob_id(data):
    """Git's object id of a file's content, to compare a package with a commit without a checkout."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tracked_files(sha, run=git):
    """{path under Plugins/Scenario/: blob id} at a commit, fetched first if needed."""
    if not SHA_RE.match(sha or ""):
        raise ReleaseError("The release commit must be a full SHA")
    run(["fetch", "--quiet", "--no-tags", "--depth=1", "origin", sha])
    files = {}
    for record in run(["ls-tree", "-r", "-z", sha, "--", ROOT_IN_ZIP]).split("\0"):
        if not record:
            continue
        meta, path = record.split("\t", 1)
        files[path[len(ROOT_IN_ZIP):]] = meta.split()[2]
    if "Scenario.uplugin" not in files:
        raise ReleaseError(f"The commit {sha} has no {UPLUGIN}")
    return files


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


def check_sources(archive, name, tracked):
    """The package's copied files are the commit's, byte for byte, and none is missing.

    BuildPlugin copies Source/, Resources/ and Content/ unchanged, rewrites
    Scenario.uplugin and adds Binaries/, so a zip built from another commit
    differs in at least one source file.
    """
    entries = {entry[len(ROOT_IN_ZIP):]: entry for entry in archive.namelist() if not entry.endswith("/")}
    for path, entry in sorted(entries.items()):
        if path == "Scenario.uplugin" or path.startswith("Binaries/"):
            continue
        if tracked.get(path) != blob_id(archive.read(entry)):
            raise ReleaseError(f"{name}: {path} is not the release commit's")
    missing = sorted(path for path in tracked if path.split("/")[0] in COPIED_DIRS and path not in entries)
    if missing:
        raise ReleaseError(f"{name}: {len(missing)} files of the release commit are missing, such as {missing[0]}")


def check_no_home_paths(archive, name):
    """No file names a folder in someone's home, in ASCII or in UTF-16 (TEXT(__FILE__)).

    The message names the file, never the path: it lands in public Actions logs.
    """
    for entry in archive.namelist():
        data = archive.read(entry)
        if HOME_PATH_RE.search(data) or HOME_PATH_RE.search(data.replace(b"\x00", b"")):
            raise ReleaseError(f"{name}: {entry} names a folder in a user's home; build the release outside home folders")


def zip_names(version):
    return [f"Scenario-{version}-UE{engine}-{platform}.zip" for engine, platform in RELEASE_ZIPS]


def check_binaries(names, name, descriptor, engine, platform):
    """Built with the engine the name says (BuildPlugin writes EngineVersion), with a library for
    every module the descriptor loads on this platform."""
    if not str(descriptor.get("EngineVersion", "")).startswith(engine + "."):
        raise ReleaseError(f"{name}: Scenario.uplugin names Unreal {descriptor.get('EngineVersion') or 'no version'}, not {engine}")
    modules = [module for module in descriptor.get("Modules", [])
               if platform in module.get("PlatformAllowList", [platform])]
    if not modules:
        raise ReleaseError(f"{name}: Scenario.uplugin lists no modules")
    for module in modules:
        library = f"Binaries/{platform}/" + MODULE_FILES[platform].format(module.get("Name"))
        if ROOT_IN_ZIP + library not in names:
            raise ReleaseError(f"{name}: no {library}")


def check_zip(zip_path, version, tracked=None):
    name = pathlib.Path(zip_path).name
    match = re.fullmatch(rf"Scenario-{re.escape(version)}-UE(\d+\.\d+)-(Mac|Win64)\.zip", name)
    if not match:
        raise ReleaseError(f"{name}: expected Scenario-{version}-UE<x.y>-Mac.zip or -Win64.zip")
    engine, platform = match.groups()
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        outside = [entry for entry in names if not entry.startswith(ROOT_IN_ZIP)]
        if outside:
            raise ReleaseError(f"{name}: {len(outside)} entries outside {ROOT_IN_ZIP}")
        if any(entry.startswith(ROOT_IN_ZIP + "Intermediate/") for entry in names):
            raise ReleaseError(f"{name}: holds Intermediate/")
        try:
            descriptor = json.loads(archive.read(UPLUGIN).decode("utf-8-sig"))
        except KeyError:
            raise ReleaseError(f"{name}: no {UPLUGIN}") from None
        check_binaries(names, name, descriptor, engine, platform)
        if tracked is not None:
            check_sources(archive, name, tracked)
        check_no_home_paths(archive, name)
    if descriptor.get("VersionName") != version or descriptor.get("Version") != version_number(version):
        raise ReleaseError(f"{name}: Scenario.uplugin is not version {version}")
    return platform


def check_files(directory, version, tracked=None):
    """Every zip is listed in SHA256SUMS with its hash, SHA256SUMS lists nothing else, and every zip
    a release carries (RELEASE_ZIPS) is there.

    With tracked (from tracked_files), every zip is also checked against the release commit.
    """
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
    missing = [name for name in zip_names(version) if name not in zips]
    if missing:
        raise ReleaseError(f"The release lacks {', '.join(missing)} (RELEASING.md)")
    for name in zips:
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != listed[name]:
            raise ReleaseError(f"{name} does not match its SHA-256 in {SUMS}")
        check_zip(directory / name, version, tracked)
    return zips


RELEASE_FIELDS = "{draft, tag_name, target_commitish, assets: [.assets[] | {id, name, size, updated_at, digest}]}"


def release_state(repo, release_id, run=gh):
    """The release as checked: draft flag, tag, target and every asset's id, size and digest."""
    return json.loads(run(["api", f"repos/{repo}/releases/{release_id}", "--jq", RELEASE_FIELDS]))


def check_draft(repo, tag, directory, run=gh, run_git=git, publish=False):
    """Checks the draft and its files; with publish, publishes that same release if nothing changed since."""
    if not TAG_RE.match(tag or ""):
        raise ReleaseError("The tag must be unreal-plugin-vX.Y.Z")
    draft = find_draft(repo, run)
    if draft["found"] != "true" or draft["tag_name"] != tag:
        raise ReleaseError(f"{tag} is not the release draft")
    version = tag[len(PREFIX):]
    before = release_state(repo, draft["release_id"], run)
    if before.get("draft") is not True or before.get("tag_name") != tag or before.get("target_commitish") != draft["sha"]:
        raise ReleaseError(f"{tag} changed while being checked")
    tracked = tracked_files(draft["sha"], run_git)
    descriptor = json.loads(run_git(["show", f"{draft['sha']}:{UPLUGIN}"]).lstrip("\ufeff"))
    if descriptor.get("VersionName") != version or descriptor.get("Version") != version_number(version):
        raise ReleaseError(f"Scenario.uplugin at the release commit is not version {version}")
    directory = pathlib.Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise ReleaseError(f"{directory} must be empty")
    run(["release", "download", tag, "--repo", repo, "--dir", str(directory)])
    if release_state(repo, draft["release_id"], run) != before:
        raise ReleaseError(f"{tag} changed while its files were downloaded")
    for asset in before["assets"]:
        data = (directory / asset["name"]).read_bytes()
        digest = asset.get("digest")
        if len(data) != asset["size"] or (digest and digest != "sha256:" + hashlib.sha256(data).hexdigest()):
            raise ReleaseError(f"{asset['name']} does not match the draft's file")
    zips = check_files(directory, version, tracked)
    if publish:
        # The release published is the one checked, by id, with the same commit and files.
        if release_state(repo, draft["release_id"], run) != before:
            raise ReleaseError(f"{tag} changed after its check; run the publish job again")
        run(["api", "--method", "PATCH", f"repos/{repo}/releases/{draft['release_id']}", "-F", "draft=false", "--silent"])
        # GitHub cannot publish on a condition, so an upload in the last round trip is caught here, loudly.
        if release_state(repo, draft["release_id"], run) != dict(before, draft=False):
            raise ReleaseError(f"{tag} is published, but its commit or files changed while it was published: check it by hand")
    return zips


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
    one = commands.add_parser("check-zip")
    one.add_argument("zip")
    one.add_argument("version")
    one.add_argument("--commit")
    files = commands.add_parser("check-files")
    files.add_argument("dir")
    files.add_argument("version")
    files.add_argument("--commit")
    names = commands.add_parser("zip-names")
    names.add_argument("version")
    draft = commands.add_parser("check-draft")
    draft.add_argument("tag")
    draft.add_argument("--dir", required=True)
    draft.add_argument("--publish", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "find-draft":
            write_outputs(find_draft(os.environ.get("GH_REPO")))
        elif args.command == "sync-version":
            print("Version updated" if sync_version(args.uplugin, args.manifest) else "Version already set")
        elif args.command == "pack":
            print(f"{pack(args.package, args.zip)} files in {pathlib.Path(args.zip).name}")
        elif args.command == "check-zip":
            tracked = tracked_files(args.commit) if args.commit else None
            platform = check_zip(args.zip, args.version, tracked)
            print(f"Checked: {pathlib.Path(args.zip).name} ({platform})")
        elif args.command == "check-files":
            tracked = tracked_files(args.commit) if args.commit else None
            print("Checked: " + ", ".join(check_files(args.dir, args.version, tracked)))
        elif args.command == "zip-names":
            print("\n".join(zip_names(args.version)))
        else:
            zips = check_draft(os.environ.get("GH_REPO"), args.tag, args.dir, publish=args.publish)
            print(("Published: " if args.publish else "Checked: ") + ", ".join(zips))
    except ReleaseError as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        print(f"::error::{args.command} failed ({type(error).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
