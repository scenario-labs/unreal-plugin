# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Tests of tools/release/release.py, with fake gh answers."""
import hashlib
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "release"))
import release  # noqa: E402

REPO = "scenario-labs/unreal-plugin"
SHA = "a" * 40
APP = {"login": release.RELEASE_APP}


def draft(**overrides):
    data = {"id": 7, "tag_name": "unreal-plugin-v0.3.0", "draft": True, "prerelease": False,
            "target_commitish": SHA, "author": APP}
    data.update(overrides)
    return data


def pages(*releases):
    return json.dumps(list(releases)) + "\n"


def descriptor(version_name="0.3.0", version=300):
    return f'{{\n\t"FileVersion": 3,\n\t"Version": {version},\n\t"VersionName": "{version_name}"\n}}\n'


SOURCES = {"Source/ScenarioCore/Private/A.cpp": b"// a\n", "Resources/Lanes.json": b"{}\n"}


def tracked(sources=SOURCES):
    """What tracked_files returns for a commit holding these files (and files BuildPlugin leaves out)."""
    files = {path: release.blob_id(data) for path, data in sources.items()}
    files.update({"Scenario.uplugin": "0" * 40, "Tests/Fixtures/x.json": "1" * 40, "Config/FilterPlugin.ini": "2" * 40})
    return files


MODULES = [{"Name": "ScenarioCore", "Type": "Editor"}, {"Name": "ScenarioGameplay", "Type": "Runtime",
                                                       "PlatformAllowList": ["Win64", "Mac"]}]


def package(root, version_name="0.3.0", version=300, platform="Mac", engine="5.8", sources=SOURCES,
            binary=b"binary", modules=MODULES, built=("ScenarioCore", "ScenarioGameplay")):
    """A BuildPlugin package: the copied sources, a library per built module, and the descriptor
    BuildPlugin writes, with EngineVersion."""
    root = pathlib.Path(root)
    for path, data in sources.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(data)
    (root / f"Binaries/{platform}").mkdir(parents=True)
    for module in built:
        (root / f"Binaries/{platform}" / release.MODULE_FILES[platform].format(module)).write_bytes(binary)
    (root / "Intermediate/Build").mkdir(parents=True)
    (root / "Intermediate/Build/obj.o").write_bytes(b"object")
    (root / "Scenario.uplugin").write_text(json.dumps({
        "FileVersion": 3, "Version": version, "VersionName": version_name, "EngineVersion": f"{engine}.0",
        "Modules": modules}, indent="\t") + "\n", encoding="utf-8")
    return root


class FindDraftTests(unittest.TestCase):
    def find(self, *releases):
        return release.find_draft(REPO, lambda args: pages(*releases))

    def test_no_draft(self):
        self.assertEqual(self.find(), {"found": "false"})
        self.assertEqual(self.find(draft(draft=False)), {"found": "false"})
        self.assertEqual(self.find(draft(tag_name="v0.3.0")), {"found": "false"})

    def test_one_draft(self):
        found = self.find(draft(target_commitish=SHA.upper()))
        self.assertEqual(found, {"found": "true", "tag_name": "unreal-plugin-v0.3.0", "sha": SHA, "release_id": "7"})

    def test_reads_every_page(self):
        found = release.find_draft(REPO, lambda args: pages() + pages(draft()))
        self.assertEqual(found["tag_name"], "unreal-plugin-v0.3.0")

    def test_refuses_unsafe_drafts(self):
        for bad in (
            [draft(), draft(id=8, tag_name="unreal-plugin-v0.3.1")],
            [draft(author={"login": "someone"})],
            [draft(target_commitish="main")],
            [draft(tag_name="unreal-plugin-v0.3")],
            [draft(prerelease=True)],
            [draft(id=0)],
        ):
            with self.subTest(bad=bad), self.assertRaises(release.ReleaseError):
                self.find(*bad)

    def test_refuses_a_bad_repo(self):
        with self.assertRaises(release.ReleaseError):
            release.find_draft("not a repo", lambda args: pages())


class VersionTests(unittest.TestCase):
    def test_version_number(self):
        self.assertEqual(release.version_number("0.3.0"), 300)
        self.assertEqual(release.version_number("1.2.3"), 10203)
        for bad in ("0.3", "v0.3.0", "0.100.0", "0.3.100", "", None):
            with self.subTest(bad=bad), self.assertRaises(release.ReleaseError):
                release.version_number(bad)

    def manifest(self, tmp, version="0.3.0"):
        path = pathlib.Path(tmp, "manifest.json")
        path.write_text(json.dumps({".": version}), encoding="utf-8")
        return path

    def test_sync_version_keeps_the_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "Scenario.uplugin")
            layout = '\t"PlatformAllowList": [ "Win64", "Mac" ]\n}\n'
            path.write_text(descriptor("0.2.1", 3)[:-2] + ",\n" + layout, encoding="utf-8")
            self.assertTrue(release.sync_version(path, self.manifest(tmp)))
            self.assertEqual(path.read_text(encoding="utf-8"), descriptor("0.3.0", 300)[:-2] + ",\n" + layout)
            self.assertFalse(release.sync_version(path, self.manifest(tmp)))

    def test_sync_version_needs_both_fields_and_a_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "Scenario.uplugin")
            for text, version in (('{"VersionName": "0.2.1"}\n', "0.3.0"), ('{"Version": 3}\n', "0.3.0"),
                                  (descriptor("0.2.1", 3), "0.3")):
                path.write_text(text, encoding="utf-8")
                with self.subTest(text=text, version=version), self.assertRaises(release.ReleaseError):
                    release.sync_version(path, self.manifest(tmp, version))


class FilesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dist = pathlib.Path(self.tmp.name, "dist")
        self.dist.mkdir()

    def build(self, name="Scenario-0.3.0-UE5.8-Mac.zip", **kwargs):
        """Packs a zip; its engine and platform come from its name unless given."""
        match = re.fullmatch(r"Scenario-[^-]+-UE(\d+\.\d+)-(Mac|Win64)\.zip", name)
        if match:
            kwargs = dict(dict(engine=match.group(1), platform=match.group(2)), **kwargs)
        root = package(pathlib.Path(tempfile.mkdtemp(dir=self.tmp.name), "pkg"), **kwargs)
        release.pack(root, self.dist / name)
        return self.dist / name

    def full_set(self, leave_out=None):
        return [self.build(name) for name in release.zip_names("0.3.0") if name != leave_out]

    def sums(self, *zips):
        lines = [f"{hashlib.sha256(z.read_bytes()).hexdigest()}  {z.name}" for z in zips]
        (self.dist / release.SUMS).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_pack_leaves_out_intermediate(self):
        with zipfile.ZipFile(self.build()) as archive:
            self.assertEqual(archive.namelist(), [
                "Plugins/Scenario/Binaries/Mac/libUnrealEditor-ScenarioCore.dylib",
                "Plugins/Scenario/Binaries/Mac/libUnrealEditor-ScenarioGameplay.dylib",
                "Plugins/Scenario/Resources/Lanes.json",
                "Plugins/Scenario/Scenario.uplugin",
                "Plugins/Scenario/Source/ScenarioCore/Private/A.cpp",
            ])

    def test_pack_needs_a_package(self):
        with self.assertRaises(release.ReleaseError):
            release.pack(self.tmp.name, self.dist / "x.zip")

    def test_good_files(self):
        self.sums(*self.full_set())
        self.assertEqual(release.check_files(self.dist, "0.3.0"), sorted(release.zip_names("0.3.0")))
        self.assertEqual(release.zip_names("0.3.0"), [
            "Scenario-0.3.0-UE5.6-Win64.zip", "Scenario-0.3.0-UE5.7-Win64.zip", "Scenario-0.3.0-UE5.8-Win64.zip",
            "Scenario-0.3.0-UE5.9-Win64.zip", "Scenario-0.3.0-UE5.8-Mac.zip", "Scenario-0.3.0-UE5.9-Mac.zip"])

    def test_bad_files(self):
        cases = {
            "wrong hash": lambda zips: (self.sums(*zips), zips[0].write_bytes(zips[0].read_bytes() + b"x")),
            "unlisted zip": lambda zips: self.sums(*zips[1:]),
            "no sums": lambda zips: None,
            "extra file": lambda zips: (self.sums(*zips), (self.dist / "notes.txt").write_text("x")),
        }
        for label, spoil in cases.items():
            with self.subTest(label):
                for path in self.dist.iterdir():
                    path.unlink()
                spoil(self.full_set())
                with self.assertRaises(release.ReleaseError):
                    release.check_files(self.dist, "0.3.0")

    def test_bad_zips(self):
        cases = {
            "old version": dict(version_name="0.2.1", version=3),
            "unsynced Version": dict(version=3),
            "wrong name": dict(name="Scenario-0.3.0-Mac.zip"),
            "no binaries for the platform": dict(name="Scenario-0.3.0-UE5.8-Win64.zip", platform="Mac"),
            "built with another engine": dict(name="Scenario-0.3.0-UE5.7-Win64.zip", engine="5.8"),
            "a module without its library": dict(built=("ScenarioCore",)),
            "no modules": dict(modules=[]),
        }
        for label, kwargs in cases.items():
            with self.subTest(label):
                zip_path = self.build(**kwargs)
                with self.assertRaises(release.ReleaseError):
                    release.check_zip(zip_path, "0.3.0")

    def test_sources_of_the_release_commit(self):
        self.sums(*self.full_set())
        self.assertEqual(len(release.check_files(self.dist, "0.3.0", tracked())), len(release.RELEASE_ZIPS))
        changed = dict(SOURCES, **{"Source/ScenarioCore/Private/A.cpp": b"// older\n"})
        cases = {
            "a changed file": changed,
            "Windows line endings": dict(SOURCES, **{"Source/ScenarioCore/Private/A.cpp": b"// a\r\n"}),
            "a missing file": {"Resources/Lanes.json": b"{}\n"},
            "a file the commit lacks": dict(SOURCES, **{"Source/ScenarioCore/Private/Old.cpp": b"// gone\n"}),
        }
        for label, sources in cases.items():
            with self.subTest(label):
                zip_path = self.build(sources=sources)
                with self.assertRaises(release.ReleaseError):
                    release.check_zip(zip_path, "0.3.0", tracked())

    def test_no_home_folder_in_the_files(self):
        for label, binary in {
            "macOS home": b"\x00/Users/user/src/Plugins/Scenario/Source/A.cpp\x00",
            "Windows profile": b"C:\\Users\\user\\AppData\\Local\\Build\\A.cpp",
            "Windows profile in UTF-16": "C:\\Users\\user\\A.cpp".encode("utf-16-le"),
            "Windows profile with slashes": b"/OUT:C:/Users/user/Build/A.dll",
        }.items():
            with self.subTest(label), self.assertRaises(release.ReleaseError) as caught:
                release.check_zip(self.build(binary=binary), "0.3.0")
            self.assertNotIn("Users", str(caught.exception))
        for label, binary in {
            "engine in /Users/Shared": b"/Users/Shared/Epic Games/UE_5.8/Engine/Source/Runtime/Core/Public/A.h",
            "build in C:\\Users\\Public": b"C:\\Users\\Public\\ScenarioBuild\\RB-1\\A.cpp",
            "build in C:/Users/Public": b"/OUT:C:/Users/Public/ScenarioBuild/RB-1/HostProject/A.dll",
            "a path split across debug file pages": b"C:\\Users\\Pub\xda\x05\x16lic\\ScenarioBuild\\A.cpp",
            "/tmp": b"/private/tmp/scenario-release.abc123/source/A.cpp",
        }.items():
            with self.subTest(label):
                self.assertEqual(release.check_zip(self.build(binary=binary), "0.3.0"), "Mac")

    def test_needs_every_zip(self):
        for missing in release.zip_names("0.3.0"):
            with self.subTest(missing):
                for path in self.dist.iterdir():
                    path.unlink()
                self.sums(*self.full_set(leave_out=missing))
                with self.assertRaisesRegex(release.ReleaseError, re.escape(missing)):
                    release.check_files(self.dist, "0.3.0")

    def test_takes_more_zips(self):
        zips = self.full_set() + [self.build("Scenario-0.3.0-UE5.7-Mac.zip")]
        self.sums(*zips)
        self.assertEqual(len(release.check_files(self.dist, "0.3.0", tracked())), len(release.RELEASE_ZIPS) + 1)

    def test_zip_names_command(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(release.main(["zip-names", "0.3.0"]), 0)
        self.assertEqual(out.getvalue().splitlines(), release.zip_names("0.3.0"))

    def test_check_zip_command(self):
        windows = self.build(name="Scenario-0.3.0-UE5.8-Win64.zip")
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(release.main(["check-zip", str(windows), "0.3.0"]), 0)
        self.assertEqual(out.getvalue(), f"Checked: {windows.name} (Win64)\n")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(release.main(["check-zip", str(windows), "0.3.1"]), 1)


class CheckDraftTests(unittest.TestCase):
    NAMES = sorted(release.zip_names("0.3.0"))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dist = pathlib.Path(self.tmp.name, "dist")
        self.dist.mkdir()
        assets, sums = [], []
        for number, name in enumerate(self.NAMES, start=1):
            engine, platform = re.fullmatch(r"Scenario-0\.3\.0-UE(\d+\.\d+)-(\w+)\.zip", name).groups()
            release.pack(package(pathlib.Path(self.tmp.name, name), engine=engine, platform=platform), self.dist / name)
            data = (self.dist / name).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            sums.append(f"{digest}  {name}\n")
            assets.append({"id": number, "name": name, "size": len(data), "updated_at": "t", "digest": "sha256:" + digest})
        (self.dist / release.SUMS).write_text("".join(sums), encoding="utf-8")
        assets.append({"id": 9, "name": release.SUMS, "size": (self.dist / release.SUMS).stat().st_size,
                       "updated_at": "t", "digest": None})
        self.state = {"draft": True, "tag_name": "unreal-plugin-v0.3.0", "target_commitish": SHA, "assets": assets}
        self.states = []
        self.calls = []
        self.uplugin = descriptor()

    def run_gh(self, args):
        self.calls.append(args)
        if args[0] == "api" and args[1].endswith("releases?per_page=100"):
            return pages(draft())
        if args[0] == "api" and args[1] == f"repos/{REPO}/releases/7":
            return json.dumps(self.states.pop(0) if self.states else self.state)
        if args[:2] == ["release", "download"]:
            self.assertEqual(args[2], "unreal-plugin-v0.3.0")
            target = pathlib.Path(args[args.index("--dir") + 1])
            for path in self.dist.iterdir():
                (target / path.name).write_bytes(path.read_bytes())
            return ""
        if args[:3] == ["api", "--method", "PATCH"]:
            self.state = dict(self.state, draft=False)
            return ""
        raise AssertionError(args)

    def run_git(self, args):
        if args[0] == "fetch":
            self.assertEqual(args[-1], SHA)
            return ""
        if args[0] == "ls-tree":
            return "".join(f"100644 blob {blob}\t{release.ROOT_IN_ZIP}{path}\0" for path, blob in tracked().items())
        if args[0] == "show":
            self.assertEqual(args[1], f"{SHA}:{release.UPLUGIN}")
            return self.uplugin
        raise AssertionError(args)

    def check(self, out="out", tag="unreal-plugin-v0.3.0", publish=False):
        return release.check_draft(REPO, tag, pathlib.Path(self.tmp.name, out), self.run_gh, self.run_git, publish)

    def published(self):
        return [call for call in self.calls if call[:3] == ["api", "--method", "PATCH"]]

    def test_checks_then_publishes_the_same_release(self):
        self.assertEqual(self.check(), self.NAMES)
        self.assertEqual(self.published(), [])
        self.assertEqual(self.check("out2", publish=True), self.NAMES)
        self.assertEqual(self.published(), [["api", "--method", "PATCH", f"repos/{REPO}/releases/7", "-F", "draft=false", "--silent"]])

    def test_refuses_a_changed_release(self):
        replaced = dict(self.state, assets=[dict(self.state["assets"][0], id=30)] + self.state["assets"][1:])
        for label, states in {"during the download": [self.state, replaced], "before publishing": [self.state, self.state, replaced]}.items():
            with self.subTest(label):
                self.states = list(states)
                with self.assertRaises(release.ReleaseError):
                    self.check(f"out-{len(states)}", publish=True)
        self.assertEqual(self.published(), [])

    def test_reports_a_change_during_the_publish(self):
        replaced = dict(self.state, draft=False, assets=[dict(self.state["assets"][0], id=30)] + self.state["assets"][1:])
        self.states = [self.state, self.state, self.state, replaced]
        with self.assertRaisesRegex(release.ReleaseError, "is published, but"):
            self.check(publish=True)
        self.assertEqual(len(self.published()), 1)

    def test_refuses_a_file_unlike_the_draft(self):
        self.state["assets"][0]["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(release.ReleaseError):
            self.check(publish=True)
        self.assertEqual(self.published(), [])

    def test_refuses_an_unsynced_commit_or_a_bad_tag(self):
        self.uplugin = descriptor(version=3)
        with self.assertRaises(release.ReleaseError):
            self.check()
        self.uplugin = descriptor()
        for tag in ("unreal-plugin-v0.3.1", "v0.3.0", "unreal-plugin-v0.3.0; rm -rf /"):
            with self.subTest(tag=tag), self.assertRaises(release.ReleaseError):
                self.check(f"out-{len(tag)}", tag)


if __name__ == "__main__":
    unittest.main()
