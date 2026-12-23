# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Tests of tools/build_site.py: the download/latest files the site serves."""
import importlib.util
import json
import pathlib
import re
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
            self.assertIn('macOS, Unreal 5.6: no zip yet, <a href="../../#install">see Install</a>', page)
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
    def test_the_zip_steps_then_the_installer_for_the_rest(self):
        zips = (*ZIPS_030, "Scenario-0.3.0-UE5.9-Win64.zip")
        section = build_site.install_html(build_site.latest_downloads(release("unreal-plugin-v0.3.0", *zips)), RELEASES)
        self.assertIn('from <a href="#downloads">the list above</a>', section)
        self.assertIn("<code>&lt;Project&gt;/Plugins/Scenario/Scenario.uplugin</code>", section)
        self.assertIn('<p id="installer"><strong>macOS with Unreal 5.6, 5.7 or 5.9:</strong> no zip yet.', section)
        self.assertIn("it needs Xcode.", section)
        self.assertNotIn("Visual Studio", section)

    def test_every_zip_needs_no_installer(self):
        names = [f"Scenario-0.3.0-UE{e}-{p}.zip" for e in build_site.SUPPORTED for p in ("Win64", "Mac")]
        section = build_site.install_html(build_site.latest_downloads(release("unreal-plugin-v0.3.0", *names)), RELEASES)
        self.assertNotIn('id="installer"', section)

    def test_without_a_release_the_releases_page(self):
        section = build_site.install_html(None, RELEASES)
        self.assertIn(f'from the <a href="{RELEASES}">releases</a>', section)
        self.assertIn("it needs Visual Studio on Windows and Xcode on macOS.", section)


class PanelTest(unittest.TestCase):
    def test_a_button_per_zip_by_system(self):
        panel = build_site.panel_html(build_site.latest_downloads(release("unreal-plugin-v0.3.0", *ZIPS_030)), RELEASES)
        self.assertIn('<section class="panel" id="downloads"', panel)
        self.assertIn('<p class="eyebrow" id="download">Download 0.3.0</p>', panel)
        windows = [f'<a class="button" href="download/latest/UE{e}-Win64" aria-label="Download for Windows, Unreal {e}">Unreal {e}</a>'
                   for e in ("5.8", "5.7", "5.6")]
        self.assertIn(f'<dt>Windows</dt><dd>{" ".join(windows)} <a class="panel-more" href="#installer">Unreal 5.9: no zip yet</a></dd>', panel)
        self.assertIn('<dt>macOS</dt><dd><a class="button" href="download/latest/UE5.8-Mac" aria-label="Download for macOS, Unreal 5.8">Unreal 5.8</a> '
                      '<a class="panel-more" href="#installer">Unreal 5.6, 5.7 and 5.9: no zip yet</a></dd>', panel)

    def test_without_a_release_the_releases_page(self):
        panel = build_site.panel_html(None, RELEASES)
        self.assertIn(f'<a class="button" href="{RELEASES}">Releases on GitHub</a>', panel)
        self.assertNotIn("download/latest", panel)


@unittest.skipUnless(importlib.util.find_spec("markdown"), "needs the markdown package (the site job's uv run)")
class BuildTest(unittest.TestCase):
    def test_the_panel_links_each_zip_of_the_release(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder) / "site"
            build_site.build(out, build_site.ROOT / "docs", release("v9.8.7", "Scenario-9.8.7-UE5.8-Mac.zip", "Scenario-9.8.7-UE5.8-Win64.zip"))
            index = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('<p class="eyebrow" id="download">Download 9.8.7</p>', index)
            self.assertIn('href="download/latest/UE5.8-Win64" aria-label="Download for Windows, Unreal 5.8">Unreal 5.8</a>', index)
            # The page's introduction and the downloads, how it works, the example's steps, then the
            # reference with the install steps under its Install heading.
            order = [index.index(text) for text in ('<p class="lead">Scenario for Unreal Engine adds', 'id="downloads"',
                                                    '<h2 id="how-it-works">', '<h2 id="1-restyle-the-viewport">',
                                                    '<h2 id="install">Install</h2>', '<li>Close Unreal Engine.</li>',
                                                    '<h2 id="the-handbook">')]
            self.assertNotIn(build_site.INSTALL_MARKER, index)
            self.assertEqual(order, sorted(order))
            self.assertEqual(json.loads((out / "download/latest.json").read_text())["version"], "9.8.7")

    def test_link_previews_come_first_with_the_card(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder) / "site"
            build_site.build(out, build_site.ROOT / "docs")
            for page in ("index.html", "handbook.html"):
                text = (out / page).read_text(encoding="utf-8")
                tag = '<meta property="og:image" content="https://unreal.scenario.com/images/og.jpg">'
                self.assertIn(tag, text)
                # Before the inline style and within the first 16 KB, which Slack reads.
                self.assertLess(text.index(tag), text.index("<style>"))
                self.assertLess(len(text[:text.index('name="twitter:card"')].encode("utf-8")), 16 * 1024)
            self.assertIn('<meta property="og:url" content="https://unreal.scenario.com/handbook.html">',
                          (out / "handbook.html").read_text(encoding="utf-8"))
            self.assertTrue((out / "images" / "og.jpg").is_file())

    def test_the_handbook_has_its_own_page_and_old_links_reach_it(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder) / "site"
            build_site.build(out, build_site.ROOT / "docs")
            index = (out / "index.html").read_text(encoding="utf-8")
            handbook = (out / "handbook.html").read_text(encoding="utf-8")
            self.assertIn('<h2 id="1-sign-in">', handbook)
            self.assertNotIn('id="downloads"', handbook)
            # unreal.scenario.com/#1-sign-in, from before the showcase, goes on to the handbook; #install stays.
            moved = json.loads(re.search(r"var moved = (\[.*?\])", index).group(1))
            self.assertIn("1-sign-in", moved)
            self.assertNotIn("install", moved)
            self.assertIn('location.replace("handbook.html#"', index)
            # Links between the pages follow the move, and the media are local.
            self.assertIn('href="handbook.html"', index)
            self.assertIn('src="media/outpost/film.mp4"', index)
            self.assertTrue((out / "media" / "outpost" / "film.mp4").is_file())


if __name__ == "__main__":
    unittest.main()
