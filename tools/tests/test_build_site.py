# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Tests of tools/build_site.py: the download/latest files the site serves."""
import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build_site  # noqa: E402

RELEASES = "https://github.com/scenario-labs/unreal-plugin/releases"


def release(tag, *names, **fields):
    return {"tag_name": tag, "draft": False, "prerelease": False,
            "assets": [{"name": n, "state": "uploaded"} for n in names], **fields}


class LatestDownloadTest(unittest.TestCase):
    def test_the_macos_zip_of_the_release(self):
        found = build_site.latest_download(release("unreal-plugin-v0.3.0", "SHA256SUMS", "Scenario-0.3.0-UE5.8-Mac.zip"))
        self.assertEqual(found, {
            "version": "0.3.0", "tag": "unreal-plugin-v0.3.0", "asset": "Scenario-0.3.0-UE5.8-Mac.zip",
            "url": f"{RELEASES}/download/unreal-plugin-v0.3.0/Scenario-0.3.0-UE5.8-Mac.zip",
        })

    def test_tags_from_before_release_please(self):
        found = build_site.latest_download(release("v0.2.1", "Scenario-0.2.1-UE5.8-Mac.zip"))
        self.assertEqual(found["url"], f"{RELEASES}/download/v0.2.1/Scenario-0.2.1-UE5.8-Mac.zip")

    def test_the_newest_engine_wins(self):
        found = build_site.latest_download(release(
            "unreal-plugin-v0.4.0", "Scenario-0.4.0-UE5.10-Mac.zip", "Scenario-0.4.0-UE5.9-Mac.zip", "Scenario-0.4.0-UE5.8-Mac.zip"))
        self.assertEqual(found["asset"], "Scenario-0.4.0-UE5.10-Mac.zip")

    def test_no_zip_of_that_version_on_macos(self):
        for candidate in (
            release("unreal-plugin-v0.3.0"),
            release("unreal-plugin-v0.3.0", "Scenario-0.2.1-UE5.8-Mac.zip"),
            release("unreal-plugin-v0.3.0", "Scenario-0.3.0-UE5.8-Win64.zip"),
            release("unreal-plugin-v0.3.0", "Scenario-0.3.0-UE5.8-Mac.zip.part"),
            {**release("unreal-plugin-v0.3.0"), "assets": [{"name": "Scenario-0.3.0-UE5.8-Mac.zip", "state": "starter"}]},
        ):
            self.assertIsNone(build_site.latest_download(candidate), candidate)

    def test_only_a_published_stable_release_with_a_plugin_tag(self):
        zip_name = "Scenario-0.3.0-UE5.8-Mac.zip"
        for candidate in (
            {},
            release("unreal-plugin-v0.3.0", zip_name, draft=True),
            release("unreal-plugin-v0.3.0", zip_name, prerelease=True),
            release("unity-plugin-v0.3.0", zip_name),
            release("unreal-plugin-v0.3.0-rc.1", zip_name),
            release(None, zip_name),
        ):
            self.assertIsNone(build_site.latest_download(candidate), candidate)


class WriteDownloadTest(unittest.TestCase):
    def test_a_release_with_its_zip(self):
        latest = build_site.latest_download(release("unreal-plugin-v0.3.0", "Scenario-0.3.0-UE5.8-Mac.zip"))
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            build_site.write_download(out, latest)
            # The fields the middleware checks against each other; it builds the URL itself.
            self.assertEqual(json.loads((out / "download/latest.json").read_text()),
                             {"version": "0.3.0", "tag": "unreal-plugin-v0.3.0", "asset": "Scenario-0.3.0-UE5.8-Mac.zip"})
            page = (out / "download/latest/index.html").read_text()
            self.assertIn(f'content="0; url={latest["url"]}"', page)
            self.assertIn(f'<a href="{latest["url"]}">Download Scenario for Unreal Engine 0.3.0</a>', page)

    def test_no_release_sends_people_to_the_releases_page(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            build_site.write_download(out, None)
            self.assertEqual(json.loads((out / "download/latest.json").read_text()), {"version": "", "tag": "", "asset": ""})
            self.assertIn(f'content="0; url={RELEASES}"', (out / "download/latest/index.html").read_text())


@unittest.skipUnless(importlib.util.find_spec("markdown"), "needs the markdown package (the site job's uv run)")
class BuildTest(unittest.TestCase):
    def test_the_download_button_links_download_latest_with_the_release_version(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder) / "site"
            build_site.build(out, build_site.ROOT / "docs", release("v9.8.7", "Scenario-9.8.7-UE5.8-Mac.zip"))
            index = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('<a class="button" href="download/latest">Download 9.8.7</a>', index)
            self.assertEqual(json.loads((out / "download/latest.json").read_text())["version"], "9.8.7")


if __name__ == "__main__":
    unittest.main()
