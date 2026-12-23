#!/usr/bin/env python3
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Build the docs site: the showcase, the handbook and its companion pages, one HTML page each.

Usage: uv run --no-project --with markdown==3.10.3 python tools/build_site.py --output DIR [--docs DIR] [--release FILE]

Pages (Markdown in docs/, or in --docs for a trial build):
  SHOWCASE.md         -> index.html            (one level built step by step, with the downloads and install steps)
  USER_GUIDE.md       -> handbook.html
  QUICK_START.md      -> quick-start.html
  MCP_GUIDE.md        -> agents.html
  CANVAS.md           -> canvas.html           (Scenario in Unreal Canvas, shown on the Signal Pass scene)
  TROUBLESHOOTING.md  -> troubleshooting.html

Every page shares docs/site/template.html, with docs/site/site.css and the
page script docs/site/handbook.js (the in-page finder) inlined. Links between these Markdown files
become links between the pages; links to other repository files point at
GitHub; images stay local (docs/images/ is copied to images/, and the
showcase's films, pictures and sounds in docs/media/, Git LFS files, to
media/). The version and description come from Plugins/Scenario/Scenario.uplugin.
Links to a handbook section on the home page (unreal.scenario.com/#sign-in,
from before the showcase) go on to handbook.html.

The download panel at the top of the home page has one button per zip of the
latest release, each linking download/latest/UE<x.y>-<Win64|Mac>. With
--release (GitHub's answer for the latest release, as
`gh api repos/OWNER/REPO/releases/latest` prints it), download/latest.json
names that release's zips, which the Vercel middleware of unreal.scenario.com
(tools/site_proxy/) redirects to and counts: download/latest/UE<x.y>-<Win64|Mac>
one zip, and download/latest the zip for the visitor's system. Where the middleware does not run
(the GitHub Pages address), download/latest/index.html lists the zips and each
download/latest/UE<x.y>-<Win64|Mac>/index.html redirects to its zip. Without a
release that has a zip, download/latest sends people to the releases page.
"""
import argparse
import html
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/scenario-labs/unreal-plugin"
# The link previews (Open Graph, X) need absolute addresses.
SITE_URL = "https://unreal.scenario.com/"
# The 1200 x 630 card, rendered with scenario-labs/components' `components og`
# (title "Scenario for Unreal Engine", the Outpost Seven concept as the picture).
OG_IMAGE = "images/og.jpg"
OG_ALT = "Scenario for Unreal Engine: a Mars outpost at dusk, made with Scenario in Unreal"
SITE = ROOT / "docs/site"
UPLUGIN = ROOT / "Plugins/Scenario/Scenario.uplugin"
SUPPORTED = ("5.6", "5.7", "5.8", "5.9")
# The systems release zips are built for, as their names spell them, and as people call them.
PLATFORMS = {"Win64": "Windows", "Mac": "macOS"}
# (Markdown file, page, label in the site navigation)
PAGES = [
    ("SHOWCASE.md", "index.html", "Overview"),
    ("USER_GUIDE.md", "handbook.html", "Handbook"),
    ("QUICK_START.md", "quick-start.html", "Quick start"),
    ("MCP_GUIDE.md", "agents.html", "Scenario MCP"),
    ("CANVAS.md", "canvas.html", "Unreal Canvas"),
    ("TROUBLESHOOTING.md", "troubleshooting.html", "Troubleshooting"),
]
LINK_RE = re.compile(r"(!?)\]\((?!https?://|#|mailto:)([^)\s]+)\)")
# Release tags (v0.2.1 before release-please, unreal-plugin-v0.3.0 after) and
# the zips the releases carry, one per engine version and system. The
# middleware in tools/site_proxy/middleware.ts checks latest.json against the
# same forms.
TAG_RE = re.compile(r"^(?:unreal-plugin-)?v(\d+\.\d+\.\d+)$")
ASSET_RE = re.compile(r"^Scenario-(\d+\.\d+\.\d+)-UE(\d+)\.(\d+)-(Win64|Mac)\.zip$")
REDIRECT_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url={url}">
  <title>Download Scenario for Unreal Engine</title>
</head>
<body>
  <p><a href="{url}">{label}</a></p>
</body>
</html>
"""
LIST_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Download Scenario for Unreal Engine {version}</title>
</head>
<body>
  <h1>Scenario for Unreal Engine {version}</h1>
  <p>The zip for your system and Unreal version:</p>
  <ul>
{items}
  </ul>
  <p><a href="../../#install">How to install</a> &middot; <a href="{releases}">All releases</a></p>
</body>
</html>
"""
# The install steps, in place of the <!-- install-steps --> line under the home page's Install heading.
INSTALL_MARKER = "<!-- install-steps -->"
INSTALL = """<ol>
  <li>Close Unreal Engine.</li>
  <li>{download}</li>
  <li>Unzip it into your project, so that <code>Scenario.uplugin</code> sits at <code>&lt;Project&gt;/Plugins/Scenario/Scenario.uplugin</code>. Create the <code>Plugins</code> folder if the project has none. To update, replace the <code>Scenario</code> folder.</li>
  <li>Open the project. If Unreal asks, enable Scenario in <strong>Edit &gt; Plugins</strong> and restart the editor.</li>
  <li>Click the <strong>Scenario</strong> button in the level editor toolbar and sign in.</li>
</ol>
<p class="note">The zips are not signed yet. If macOS says the plugin's libraries cannot be opened, open Terminal, run <code>xattr -dr com.apple.quarantine "&lt;Project&gt;/Plugins/Scenario"</code> with your project's folder, and open the project again.</p>
{other}"""
# For a system and Unreal version without a zip: the installer, described in the README.
INSTALLER = """<p id="installer"><strong>{systems}:</strong> no zip yet. The <a href="{repo}#install">installer</a> builds the plugin on your computer for your project; it needs {tools}.</p>
"""
# The compiler each system's installer needs.
TOOLCHAINS = {"Win64": "Visual Studio", "Mac": "Xcode"}


def inline(name: str, element: str) -> str:
    """A file of docs/site/ placed inside its own <style> or <script> element."""
    text = (SITE / name).read_text(encoding="utf-8")
    if f"</{element}" in text.casefold():
        raise SystemExit(f"docs/site/{name} must not close its <{element}> element")
    return text


def plugin() -> dict:
    return json.loads(UPLUGIN.read_text(encoding="utf-8-sig"))


def rewrite_links(text: str, docs: pathlib.Path) -> str:
    """Page-to-page links become .html links, images stay local, other files point at GitHub."""
    pages = {source: page for source, page, _ in PAGES}

    def target(match: re.Match) -> str:
        bang, link = match.group(1), match.group(2)
        path, _, fragment = link.partition("#")
        suffix = f"#{fragment}" if fragment else ""
        name = pathlib.PurePosixPath(path).name
        if path and pathlib.PurePosixPath(path).parent in (pathlib.PurePosixPath("."), pathlib.PurePosixPath("")) and name in pages:
            return f"{bang}]({pages[name]}{suffix})"
        if not path:
            return match.group(0)
        if path.startswith(("images/", "media/")):
            return f"{bang}]({path}{suffix})"
        resolved = (docs / path).resolve()
        try:
            relative = resolved.relative_to(ROOT).as_posix()
        except ValueError:
            # A trial build from another folder: resolve against the real docs folder.
            relative = (ROOT / "docs" / path).resolve().relative_to(ROOT).as_posix()
        kind = "tree" if path.endswith("/") else "blob"
        return f"{bang}]({REPO}/{kind}/main/{relative}{suffix})"

    text = LINK_RE.sub(target, text)
    # Raw HTML links to a page, such as a button: <a href="USER_GUIDE.md">.
    return re.sub(r'href="([A-Z_]+\.md)(#[^"]*)?"',
                  lambda m: f'href="{pages[m.group(1)]}{m.group(2) or ""}"' if m.group(1) in pages else m.group(0), text)


def engine_order(engine: str) -> tuple[int, int]:
    """5.10 after 5.9."""
    major, minor = engine.split(".")
    return int(major), int(minor)


def latest_downloads(release: dict) -> dict | None:
    """The zips of a published release: its version, tag, and each zip's name, engine, platform and URL.

    Every zip must carry the tag's version. Windows comes first, then macOS,
    each with the newest engine first. None without a zip.
    """
    tag = release.get("tag_name")
    found = TAG_RE.match(tag) if isinstance(tag, str) else None
    if not found or release.get("draft") or release.get("prerelease"):
        return None
    version = found.group(1)
    zips = []
    for asset in release.get("assets") or []:
        name = asset.get("name") if isinstance(asset, dict) else None
        match = ASSET_RE.match(name) if isinstance(name, str) else None
        if match and match.group(1) == version and asset.get("state", "uploaded") == "uploaded":
            engine = f"{int(match.group(2))}.{int(match.group(3))}"
            zips.append({"name": name, "engine": engine, "platform": match.group(4),
                         "url": f"{REPO}/releases/download/{tag}/{name}"})
    if not zips:
        return None
    zips.sort(key=lambda z: (list(PLATFORMS).index(z["platform"]), tuple(-n for n in engine_order(z["engine"]))))
    return {"version": version, "tag": tag, "assets": zips}


def key(zip_: dict) -> str:
    """The zip's address under download/latest/, spelled as in its name: UE5.8-Win64."""
    return f"UE{zip_['engine']}-{zip_['platform']}"


def rows(latest: dict | None) -> list[tuple[str, str, dict | None]]:
    """(platform, engine, its zip or None) for each system and every supported engine, or newer one with a zip."""
    zips = {(z["platform"], z["engine"]): z for z in (latest or {}).get("assets", [])}
    engines = sorted({*SUPPORTED, *(engine for _, engine in zips)}, key=engine_order, reverse=True)
    return [(platform, engine, zips.get((platform, engine))) for platform in PLATFORMS for engine in engines]


def systems(pairs: list[tuple[str, str]]) -> str:
    """"Windows with Unreal 5.6, 5.7 or 5.8, and macOS with Unreal 5.8" for (platform, engine) pairs."""
    parts = []
    for platform, label in PLATFORMS.items():
        engines = sorted({engine for p, engine in pairs if p == platform}, key=engine_order)
        if engines:
            listed = engines[0] if len(engines) == 1 else f"{', '.join(engines[:-1])} or {engines[-1]}"
            parts.append(f"{label} with Unreal {listed}")
    return ", and ".join(parts)


def download_items(latest: dict | None, link, installer: str) -> str:
    """One list item per system and engine: a link to its zip, or to the installer without one."""
    items = []
    for platform, engine, zip_ in rows(latest):
        label = f"{PLATFORMS[platform]}, Unreal {engine}"
        if zip_:
            items.append(f'  <li><a href="{html.escape(link(zip_))}">{html.escape(label)}</a> <code>{html.escape(zip_["name"])}</code></li>')
        else:
            items.append(f'  <li>{html.escape(label)}: no zip yet, <a href="{installer}">see Install</a></li>')
    return "\n".join(items)


def lacking(latest: dict | None) -> list[tuple[str, str]]:
    """(platform, engine) for each supported Unreal version and system the release has no zip for."""
    return [(platform, engine) for platform, engine, zip_ in rows(latest) if not zip_ and engine in SUPPORTED]


def panel_html(latest: dict | None, releases: str) -> str:
    """The download panel: one button per zip of the latest release, by system, or the releases page without one."""
    head = '<section class="panel" id="downloads" aria-labelledby="download">\n'
    if not latest:
        return (f'{head}  <p class="eyebrow" id="download">Download</p>\n'
                f'  <p><a class="button" href="{html.escape(releases)}">Releases on GitHub</a></p>\n'
                f'</section>\n')
    lines = []
    lack = lacking(latest)
    for platform, label in PLATFORMS.items():
        # Relative links: counted by the middleware on unreal.scenario.com, static redirects on Pages.
        cells = [f'<a class="button" href="download/latest/{key(zip_)}" aria-label="Download for {label}, Unreal {engine}">Unreal {engine}</a>'
                 for p, engine, zip_ in rows(latest) if p == platform and zip_]
        missing = sorted((engine for p, engine in lack if p == platform), key=engine_order)
        if missing:
            listed = missing[0] if len(missing) == 1 else f"{', '.join(missing[:-1])} and {missing[-1]}"
            cells.append(f'<a class="panel-more" href="#installer">Unreal {listed}: no zip yet</a>')
        lines.append(f'    <dt>{label}</dt><dd>{" ".join(cells)}</dd>')
    body = "\n".join(lines)
    return (f'{head}  <p class="eyebrow" id="download">Download {html.escape(latest["version"])}</p>\n'
            f'  <dl>\n{body}\n  </dl>\n'
            f'  <p class="panel-note">Pick your system and Unreal version; the zip downloads at once. '
            f'Then <a href="#install">install it</a>. Earlier versions: <a href="{html.escape(releases)}">releases</a>.</p>\n'
            f'</section>\n')


def install_html(latest: dict | None, releases: str) -> str:
    """The home page's install steps: the steps for a zip, then the installer for what has none."""
    if latest:
        download = 'Download the zip for your system and Unreal version from <a href="#downloads">the list above</a>.'
    else:
        download = f'Download the zip for your system and Unreal version from the <a href="{html.escape(releases)}">releases</a>.'
    lack = lacking(latest)
    other = ""
    if lack:
        needed = [p for p in PLATFORMS if any(q == p for q, _ in lack)]
        # One system is already named at the start of the sentence.
        tools = TOOLCHAINS[needed[0]] if len(needed) == 1 else " and ".join(f"{TOOLCHAINS[p]} on {PLATFORMS[p]}" for p in needed)
        other = INSTALLER.format(systems=html.escape(systems(lack)), repo=REPO, tools=tools)
    return INSTALL.format(download=download, other=other)


def write_download(output: pathlib.Path, latest: dict | None) -> None:
    """download/latest.json for the middleware, and download/latest/ pages for the Pages address."""
    folder = output / "download"
    (folder / "latest").mkdir(parents=True, exist_ok=True)
    fields = {"version": "", "tag": "", "assets": []} if latest is None else latest
    (folder / "latest.json").write_text(json.dumps(fields, indent=2) + "\n", encoding="utf-8")
    releases = f"{REPO}/releases"
    if latest is None:
        page = REDIRECT_PAGE.format(url=html.escape(releases), label="Scenario for Unreal Engine releases")
        (folder / "latest" / "index.html").write_text(page, encoding="utf-8")
        return
    items = download_items(latest, lambda z: z["url"], "../../#install")
    page = LIST_PAGE.format(version=html.escape(latest["version"]), items=items, releases=html.escape(releases))
    (folder / "latest" / "index.html").write_text(page, encoding="utf-8")
    for zip_ in latest["assets"]:
        (folder / "latest" / key(zip_)).mkdir()
        label = f"Download {zip_['name']}"
        page = REDIRECT_PAGE.format(url=html.escape(zip_["url"]), label=html.escape(label))
        (folder / "latest" / key(zip_) / "index.html").write_text(page, encoding="utf-8")


def render(source: pathlib.Path, docs: pathlib.Path) -> tuple[str, str, list]:
    """Title (the first # heading), HTML body and the contents (each h2 with its h3s) of one Markdown page."""
    # Imported here, so the tests of the download files need no markdown package.
    import markdown

    text = source.read_text(encoding="utf-8")
    title_match = re.match(r"\A\s*# ([^\n]+)\n+", text)
    title = title_match.group(1).strip() if title_match else source.stem.replace("_", " ").title()
    body = text[title_match.end():] if title_match else text
    # The page shows the version in its header; a "Version x.y.z" line under the title repeats it.
    body = re.sub(r"\A(Version [^\n]*\n+)", "", body)
    md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2-3"}})
    content = md.convert(rewrite_links(body, docs))
    # A wide table scrolls inside its own box instead of widening the page.
    content = content.replace("<table>", '<div class="table-box"><table>').replace("</table>", "</table></div>")
    contents = [(t["id"], t["name"], [(c["id"], c["name"]) for c in t["children"]]) for t in md.toc_tokens]
    return title, content, contents


def contents_html(contents: list) -> str:
    """The left column's contents: one item per h2, its h3s in a nested list."""
    items = []
    for anchor, name, children in contents:
        sub = "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in children)
        items.append(f'<li><a href="#{anchor}">{name}</a>{f"<ul>{sub}</ul>" if sub else ""}</li>')
    return "\n".join(items)


def title_html(title: str) -> str:
    """'Scenario for Unreal Engine: user guide' -> the part after the colon in italics."""
    head, sep, tail = title.partition(": ")
    return f"{html.escape(head)}: <em>{html.escape(tail)}</em>" if sep else html.escape(title)


def share_tags(title: str, description: str, page: str) -> str:
    """Open Graph and X tags, as scenario-labs/components writes them. They stay before the inline
    style, at the top of <head>: Slack reads only a page's first 32 KB."""
    url = SITE_URL if page == "index.html" else SITE_URL + page
    tags = [("property", "og:type", "website"), ("property", "og:site_name", "Scenario"),
            ("property", "og:title", title), ("property", "og:description", description),
            ("property", "og:url", url), ("property", "og:image", SITE_URL + OG_IMAGE),
            ("property", "og:image:alt", OG_ALT), ("property", "og:image:width", "1200"),
            ("property", "og:image:height", "630"), ("name", "twitter:card", "summary_large_image")]
    return "".join(f'<meta {attr}="{key}" content="{html.escape(value)}">' for attr, key, value in tags)


def forward_script(ids: list[str], page: str) -> str:
    """Sends a link to one of these sections, which live on another page now, on to that page."""
    return ('<script>addEventListener("DOMContentLoaded", function () {\n'
            f'  var moved = {json.dumps(sorted(ids))}, id = decodeURIComponent(location.hash.slice(1));\n'
            f'  if (id && !document.getElementById(id) && moved.indexOf(id) >= 0) location.replace("{page}#" + encodeURIComponent(id));\n'
            '});</script>\n')


def build(output: pathlib.Path, docs: pathlib.Path, release: dict | None = None) -> None:
    if output.exists() and any(output.iterdir()):
        raise SystemExit(f"{output} is not empty")
    missing = [source for source, _, _ in PAGES if not (docs / source).is_file()]
    if missing:
        raise SystemExit(f"missing in {docs}: {', '.join(missing)}")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "docs/images", output / "images")
    if (docs / "images").is_dir() and docs.resolve() != (ROOT / "docs").resolve():
        shutil.copytree(docs / "images", output / "images", dirs_exist_ok=True)
    if (ROOT / "docs/media").is_dir():
        shutil.copytree(ROOT / "docs/media", output / "media")

    info = plugin()
    version = str(info["VersionName"])
    description = info["Description"]
    template = (SITE / "template.html").read_text(encoding="utf-8")
    style, script = inline("site.css", "style"), inline("handbook.js", "script")
    releases = f"{REPO}/releases"
    latest = latest_downloads(release or {})
    write_download(output, latest)
    rendered_pages = {source: render(docs / source, docs) for source, _, _ in PAGES}
    handbook = rendered_pages["USER_GUIDE.md"][1]
    home = rendered_pages["SHOWCASE.md"][1]
    moved = sorted(set(re.findall(r'id="([^"]+)"', handbook)) - set(re.findall(r'id="([^"]+)"', home)) - {"install", "downloads", "installer"})

    for source, page, label in PAGES:
        title, content, contents = rendered_pages[source]
        index = page == "index.html"
        current = ' aria-current="page"'
        nav = "\n".join(
            f'<li><a href="{p}"{current if p == page else ""}>{html.escape(name)}</a></li>'
            for _, p, name in PAGES
        )
        toc = list(contents)
        lead = ""
        if index:
            # The page's own introduction, up to its first section, opens it, then the downloads; the
            # install steps go under its Install heading.
            if INSTALL_MARKER not in content:
                raise SystemExit(f"{source} needs a {INSTALL_MARKER} line under its Install heading")
            intro, found, rest = content.partition("<h2")
            content = (found + rest).replace(INSTALL_MARKER, install_html(latest, releases))
            lead = intro.replace("<p>", '<p class="lead">', 1) + "\n" + panel_html(latest, releases) + forward_script(moved, "handbook.html")
        page_title = title if "Scenario" in title else f"{title} · Scenario for Unreal Engine"
        slots = {
            "page_title": html.escape(page_title),
            "share": share_tags(page_title, description, page),
            "title": title_html(title),
            "description": html.escape(description),
            "version": html.escape(version),
            "label": html.escape(label),
            "nav": nav,
            "toc": contents_html(toc),
            "lead": lead,
            "content": content,
            "source": f"{REPO}/blob/main/docs/{source}",
            "repo": REPO,
            "releases": releases,
            "style": style,
            "script": script,
        }
        rendered = re.sub(r"{{\s*(\w+)\s*}}", lambda m: slots[m.group(1)], template)
        (output / page).write_text(rendered, encoding="utf-8")
    (output / ".nojekyll").write_text("")
    print(f"site {version}: {len(PAGES)} pages in {output}; download/latest: {', '.join(z['name'] for z in latest['assets']) if latest else 'the releases page'}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--docs", type=pathlib.Path, default=ROOT / "docs",
                        help="folder holding the Markdown pages (default: docs/), for trial builds")
    parser.add_argument("--release", type=pathlib.Path,
                        help="GitHub's JSON for the latest release, which download/latest points at")
    args = parser.parse_args()
    release = json.loads(args.release.read_text(encoding="utf-8")) if args.release else None
    build(args.output.resolve(), args.docs.resolve(), release if isinstance(release, dict) else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
