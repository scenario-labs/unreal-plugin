# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Tests of tools/release/release.py, with fake gh answers."""
import base64
import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
import zipfile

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


def package(root, version_name="0.3.0", version=300, platform="Mac"):
    root = pathlib.Path(root)
    (root / f"Binaries/{platform}").mkdir(parents=True)
    (root / f"Binaries/{platform}/libScenarioCore.dylib").write_bytes(b"binary")
    (root / "Intermediate/Build").mkdir(parents=True)
    (root / "Intermediate/Build/obj.o").write_bytes(b"object")
    (root / "Scenario.uplugin").write_text(descriptor(version_name, version), encoding="utf-8")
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
        root = package(pathlib.Path(tempfile.mkdtemp(dir=self.tmp.name), "pkg"), **kwargs)
        release.pack(root, self.dist / name)
        return self.dist / name

    def sums(self, *zips):
        lines = [f"{hashlib.sha256(z.read_bytes()).hexdigest()}  {z.name}" for z in zips]
        (self.dist / release.SUMS).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_pack_leaves_out_intermediate(self):
        with zipfile.ZipFile(self.build()) as archive:
            self.assertEqual(archive.namelist(), [
                "Plugins/Scenario/Binaries/Mac/libScenarioCore.dylib",
                "Plugins/Scenario/Scenario.uplugin",
            ])

    def test_pack_needs_a_package(self):
        with self.assertRaises(release.ReleaseError):
            release.pack(self.tmp.name, self.dist / "x.zip")

    def test_good_files(self):
        self.sums(self.build())
        self.assertEqual(release.check_files(self.dist, "0.3.0"), ["Scenario-0.3.0-UE5.8-Mac.zip"])

    def test_bad_files(self):
        cases = {
            "wrong hash": lambda z: (self.sums(z), z.write_bytes(z.read_bytes() + b"x")),
            "unlisted zip": lambda z: self.sums(),
            "no sums": lambda z: None,
            "extra file": lambda z: (self.sums(z), (self.dist / "notes.txt").write_text("x")),
        }
        for label, spoil in cases.items():
            with self.subTest(label):
                for path in self.dist.iterdir():
                    path.unlink()
                spoil(self.build())
                with self.assertRaises(release.ReleaseError):
                    release.check_files(self.dist, "0.3.0")

    def test_bad_zips(self):
        cases = {
            "old version": dict(version_name="0.2.1", version=3),
            "unsynced Version": dict(version=3),
            "wrong name": dict(name="Scenario-0.3.0-Mac.zip"),
            "no binaries for the platform": dict(name="Scenario-0.3.0-UE5.8-Win64.zip"),
        }
        for label, kwargs in cases.items():
            with self.subTest(label):
                zip_path = self.build(**kwargs)
                with self.assertRaises(release.ReleaseError):
                    release.check_zip(zip_path, "0.3.0")

    def test_needs_a_mac_zip(self):
        self.sums(self.build(name="Scenario-0.3.0-UE5.8-Win64.zip", platform="Win64"))
        with self.assertRaises(release.ReleaseError):
            release.check_files(self.dist, "0.3.0")


class CheckDraftTests(unittest.TestCase):
    def fake(self, source, uplugin=descriptor()):
        def run(args):
            if args[0] == "api" and "releases" in args[1]:
                return pages(draft())
            if args[0] == "api" and "contents" in args[1]:
                self.assertIn(f"ref={SHA}", args[1])
                return base64.encodebytes(uplugin.encode()).decode()
            if args[:2] == ["release", "download"]:
                self.assertEqual(args[2], "unreal-plugin-v0.3.0")
                target = pathlib.Path(args[args.index("--dir") + 1])
                for path in pathlib.Path(source).iterdir():
                    (target / path.name).write_bytes(path.read_bytes())
                return ""
            raise AssertionError(args)
        return run

    def test_checks_the_draft_and_its_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            dist = pathlib.Path(tmp, "dist")
            dist.mkdir()
            name = "Scenario-0.3.0-UE5.8-Mac.zip"
            release.pack(package(pathlib.Path(tmp, "pkg")), dist / name)
            (dist / release.SUMS).write_text(
                f"{hashlib.sha256((dist / name).read_bytes()).hexdigest()}  {name}\n", encoding="utf-8")
            got = release.check_draft(REPO, "unreal-plugin-v0.3.0", pathlib.Path(tmp, "out"), self.fake(dist))
            self.assertEqual(got, [name])
            with self.assertRaises(release.ReleaseError):
                release.check_draft(REPO, "unreal-plugin-v0.3.0", pathlib.Path(tmp, "out2"),
                                    self.fake(dist, descriptor(version=3)))
            for tag in ("unreal-plugin-v0.3.1", "v0.3.0", "unreal-plugin-v0.3.0; rm -rf /"):
                with self.subTest(tag=tag), self.assertRaises(release.ReleaseError):
                    release.check_draft(REPO, tag, pathlib.Path(tmp, "out3"), self.fake(dist))


if __name__ == "__main__":
    unittest.main()
