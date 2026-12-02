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


ZIPS_030 = ("SHA256SUMS", "Scenario-0.3.0-UE5.8-Mac.zip", "Scenario-0.3.0-UE5.6-Win64.zip",
            "Scenario-0.3.0-UE5.8-Win64.zip", "Scenario-0.3.0-UE5.7-Win64.zip")


def url(tag, name):
    return f"{RELEASES}/download/{tag}/{name}"


class LatestDownloadsTest(unittest.TestCase):
    def test_every_zip_of_the_release_windows_first_newest_engine_first(self):
        tag = "unreal-plugin-v0.3.0"
        found = build_site.latest_downloads(release(tag, *ZIPS_030))
        self.assertEqual(found, {"version": "0.3.0", "tag": tag, "assets": [
            {"name": "Scenario-0.3.0-UE5.8-Win64.zip", "engine": "5.8", "platform": "Win64", "url": url(tag, "Scenario-0.3.0-UE5.8-Win64.zip")},
            {"name": "Scenario-0.3.0-UE5.7-Win64.zip", "engine": "5.7", "platform": "Win64", "url": url(tag, "Scenario-0.3.0-UE5.7-Win64.zip")},
            {"name": "Scenario-0.3.0-UE5.6-Win64.zip", "engine": "5.6", "platform": "Win64", "url": url(tag, "Scenario-0.3.0-UE5.6-Win64.zip")},
            {"name": "Scenario-0.3.0-UE5.8-Mac.zip", "engine": "5.8", "platform": "Mac", "url": url(tag, "Scenario-0.3.0-UE5.8-Mac.zip")},
        ]})

    def test_tags_from_before_release_please(self):
        found = build_site.latest_downloads(release("v0.2.1", "Scenario-0.2.1-UE5.8-Mac.zip"))
        self.assertEqual([z["url"] for z in found["assets"]], [url("v0.2.1", "Scenario-0.2.1-UE5.8-Mac.zip")])

    def test_engines_sort_as_numbers(self):
        found = build_site.latest_downloads(release(
            "unreal-plugin-v0.4.0", "Scenario-0.4.0-UE5.9-Mac.zip", "Scenario-0.4.0-UE5.10-Mac.zip", "Scenario-0.4.0-UE5.8-Mac.zip"))
        self.assertEqual([z["engine"] for z in found["assets"]], ["5.10", "5.9", "5.8"])

    def test_only_zips_of_that_version(self):
        found = build_site.latest_downloads(release(
            "unreal-plugin-v0.3.0", "Scenario-0.2.1-UE5.8-Mac.zip", "Scenario-0.3.0-UE5.8-Win64.zip",
            "Scenario-0.3.0-UE5.8-Linux.zip", "Scenario-0.3.0-UE5.8-Mac.zip.part"))
        self.assertEqual([z["name"] for z in found["assets"]], ["Scenario-0.3.0-UE5.8-Win64.zip"])

    def test_no_zip_of_that_version(self):
        for candidate in (
            release("unreal-plugin-v0.3.0"),
            release("unreal-plugin-v0.3.0", "Scenario-0.2.1-UE5.8-Mac.zip"),
            release("unreal-plugin-v0.3.0", "Scenario-0.3.0-UE5.8-Mac.zip.part"),
            {**release("unreal-plugin-v0.3.0"), "assets": [{"name": "Scenario-0.3.0-UE5.8-Mac.zip", "state": "starter"}]},
        ):
            self.assertIsNone(build_site.latest_downloads(candidate), candidate)

    def test_only_a_published_stable_release_with_a_plugin_tag(self):
        zip_name = "Scenario-0.3.0-UE5.8-Win64.zip"
        for candidate in (
            {},
            release("unreal-plugin-v0.3.0", zip_name, draft=True),
            release("unreal-plugin-v0.3.0", zip_name, prerelease=True),
            release("unity-plugin-v0.3.0", zip_name),
            release("unreal-plugin-v0.3.0-rc.1", zip_name),
            release(None, zip_name),
        ):
            self.assertIsNone(build_site.latest_downloads(candidate), candidate)


class WriteDownloadTest(unittest.TestCase):
    def test_a_release_with_its_zips(self):
        tag = "unreal-plugin-v0.3.0"
        latest = build_site.latest_downloads(release(tag, *ZIPS_030))
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            build_site.write_download(out, latest)
            self.assertEqual(json.loads((out / "download/latest.json").read_text()), latest)
            # Where the middleware does not run: a list of the zips, with no redirect, since it cannot tell the system.
            page = (out / "download/latest/index.html").read_text()
            self.assertNotIn("http-equiv", page)
            for name in ZIPS_030[1:]:
                self.assertIn(f'<code>{name}</code>', page)
            self.assertIn(f'<a href="{url(tag, "Scenario-0.3.0-UE5.7-Win64.zip")}">Windows, Unreal 5.7</a>', page)
            self.assertIn('macOS, Unreal 5.6: no zip, <a href="../../#installer">use the installer</a>', page)
            # And the address of each zip, as the index page links it.
            for zip_ in latest["assets"]:
                redirect = (out / "download/latest" / f"UE{zip_['engine']}-{zip_['platform']}" / "index.html").read_text()
                self.assertIn(f'content="0; url={zip_["url"]}"', redirect)
            self.assertEqual(sorted(p.name for p in (out / "download/latest").iterdir()),
                             ["UE5.6-Win64", "UE5.7-Win64", "UE5.8-Mac", "UE5.8-Win64", "index.html"])

    def test_no_release_sends_people_to_the_releases_page(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            build_site.write_download(out, None)
            self.assertEqual(json.loads((out / "download/latest.json").read_text()), {"version": "", "tag": "", "assets": []})
            self.assertIn(f'content="0; url={RELEASES}"', (out / "download/latest/index.html").read_text())


class InstallTest(unittest.TestCase):
    def test_the_zips_first_and_the_installer_for_the_rest(self):
        section = build_site.install_html(build_site.latest_downloads(release("unreal-plugin-v0.3.0", *ZIPS_030)), RELEASES)
        self.assertIn("<strong>Windows with Unreal 5.6, 5.7 or 5.8, and macOS with Unreal 5.8:</strong> the release zip", section)
        self.assertIn('<a href="download/latest/UE5.6-Win64">Windows, Unreal 5.6</a>', section)
        self.assertIn('macOS, Unreal 5.7: no zip, <a href="#installer">use the installer</a>', section)
        self.assertIn('<p id="installer"><strong>macOS with Unreal 5.6 or 5.7:</strong> the installer', section)

    def test_every_zip_leaves_the_installer_for_other_versions(self):
        names = [f"Scenario-0.3.0-UE{e}-{p}.zip" for e in build_site.SUPPORTED for p in ("Win64", "Mac")]
        section = build_site.install_html(build_site.latest_downloads(release("unreal-plugin-v0.3.0", *names)), RELEASES)
        self.assertNotIn("no zip", section)
        self.assertIn("<strong>Other Unreal versions, or from source:</strong> the installer", section)

    def test_without_a_release_only_the_installer(self):
        section = build_site.install_html(None, RELEASES)
        self.assertNotIn('id="downloads"', section)
        self.assertIn("<strong>Windows with Unreal 5.6, 5.7 or 5.8, and macOS with Unreal 5.6, 5.7 or 5.8:</strong> the installer", section)


@unittest.skipUnless(importlib.util.find_spec("markdown"), "needs the markdown package (the site job's uv run)")
class BuildTest(unittest.TestCase):
    def test_the_download_button_links_download_latest_with_the_release_version(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder) / "site"
            build_site.build(out, build_site.ROOT / "docs", release("v9.8.7", "Scenario-9.8.7-UE5.8-Mac.zip", "Scenario-9.8.7-UE5.8-Win64.zip"))
            index = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('<a class="button" href="download/latest">Download 9.8.7</a>', index)
            self.assertIn('<dt>Zips</dt><dd><a href="#downloads">Windows with Unreal 5.8, and macOS with Unreal 5.8</a></dd>', index)
            self.assertIn('<a href="download/latest/UE5.8-Win64">Windows, Unreal 5.8</a>', index)
            self.assertEqual(json.loads((out / "download/latest.json").read_text())["version"], "9.8.7")


if __name__ == "__main__":
    unittest.main()
