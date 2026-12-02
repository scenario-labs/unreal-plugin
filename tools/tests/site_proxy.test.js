"use strict";
// Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
//
// unreal.scenario.com: the Vercel project in tools/site_proxy/ that holds the
// domain, forwards every path to GitHub Pages, redirects /download/latest to
// the latest release's zip for the visitor's system (and
// /download/latest/UE5.7-Win64 to that zip) and counts that download in
// PostHog. A local server stands in for GitHub Pages (download/latest.json)
// and for PostHog.
// The middleware is TypeScript, run through Node's type stripping. Adapted
// from scenario-labs/unity-plugin (MIT).
//
//   node --test "tools/tests/*.test.js"

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

const ROOT = path.resolve(__dirname, "..", "..");
const PROXY = path.join(ROOT, "tools", "site_proxy");
const PAGES = fs.readFileSync(path.join(ROOT, ".github", "workflows", "pages.yml"), "utf8");
const RELEASES = "https://github.com/scenario-labs/unreal-plugin/releases";

// ------------------------------------------------------------------ the site

test("the site publishes to unreal.scenario.com through the Vercel proxy", () => {
  const routing = JSON.parse(fs.readFileSync(path.join(PROXY, "vercel.json"), "utf8"));
  assert.deepEqual(routing.rewrites, [
    { source: "/page.js", destination: "https://unreal.scenario.com/_vercel/insights/script.js" },
    { source: "/(.*)", destination: "https://scenario-labs.github.io/unreal-plugin/$1" },
  ]);
  // Vercel serves any other file in that folder instead of forwarding its path.
  assert.deepEqual(fs.readdirSync(PROXY).filter((n) => n !== ".DS_Store").sort(), ["middleware.ts", "vercel.json"]);
});

test("pages.yml publishes after release runs and passes the latest release to the build", () => {
  assert.match(PAGES, /^ {2}workflow_run:\n {4}workflows: \[release-please\]\n {4}types: \[completed\]\n {4}branches: \[main\]$/m);
  assert.match(PAGES, /gh api "repos\/\$GITHUB_REPOSITORY\/releases\/latest"/);
  assert.match(PAGES, /tools\/build_site\.py --output "\$RUNNER_TEMP\/site" --release "\$RUNNER_TEMP\/release\.json"/);
  // The github-pages environment deploys from main only: never from the release event's tag.
  assert.doesNotMatch(PAGES, /^ {2}release:/m);
});

// ------------------------------------------------------------ the middleware

const FILE = path.join(PROXY, "middleware.ts");
const skip = process.features.typescript ? false : "needs Node's TypeScript type stripping (Node 22.18 or later)";
const BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Firefox/140.0";
const WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36";
const LINUX = "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0";
const IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1";
const ZIP = (v, engine = "5.8", platform = "Mac") => `Scenario-${v}-UE${engine}-${platform}.zip`;
// What 0.3.0 ships: Windows zips for three engine versions, a macOS zip for one.
const ZIPS = (v) => [ZIP(v, "5.6", "Win64"), ZIP(v, "5.7", "Win64"), ZIP(v, "5.8", "Win64"), ZIP(v)];
const DOWNLOADS = "https://unreal.scenario.com/#downloads";

let proxy;
let server;
let base;
let received = [];
let posthogStatus = 200;
// download/latest.json per stand-in origin: { status, body }.
const latest = new Map();
const latestReads = new Map();
let origins = 0;

test.before(async () => {
  if (skip) return;
  proxy = await import(pathToFileURL(FILE).href);
  server = http.createServer((request, response) => {
    const url = request.url || "";
    const prefix = url.replace(/\/download\/latest\.json$/, "");
    if (request.method === "GET" && latest.has(prefix)) {
      latestReads.set(prefix, (latestReads.get(prefix) || 0) + 1);
      const file = latest.get(prefix);
      response.writeHead(file.status, { "content-type": "application/json" }).end(JSON.stringify(file.body));
      return;
    }
    let text = "";
    request.on("data", (chunk) => (text += chunk));
    request.on("end", () => {
      received.push({ path: url, body: JSON.parse(text) });
      response.writeHead(posthogStatus).end();
    });
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  base = `http://127.0.0.1:${server.address().port}`;
  process.env.POSTHOG_HOST = base;
  process.env.POSTHOG_PROJECT_TOKEN = "phc_test";
});

test.after(() => {
  if (!server) return;
  server.closeAllConnections();
  server.close();
});

test.beforeEach(() => {
  received = [];
  posthogStatus = 200;
});

// latest.json as build_site.py writes it; the middleware reads only the names.
function body(version, tag, names) {
  return { version, tag, assets: names.map((name) => ({ name, engine: "ignored", platform: "ignored", url: "https://example.com/ignored" })) };
}

// A new stand-in origin whose latest.json names `version` and its zips.
function publish(version, { status = 200, tag = `unreal-plugin-v${version}`, assets = ZIPS(version) } = {}) {
  const prefix = `/pages-${++origins}`;
  latest.set(prefix, { status, body: version ? body(version, tag, assets) : { version: "", tag: "", assets: [] } });
  process.env.SITE_ORIGIN = `${base}${prefix}`;
  return prefix;
}

// One request through the middleware, from a Mac browser unless `headers` says otherwise; resolves once its count is sent.
async function visit(pathname, headers = {}, method = "GET") {
  const pending = [];
  const request = new Request(`https://unreal.scenario.com${pathname}`, { method, headers: { "user-agent": BROWSER, ...headers } });
  const result = proxy.default(request, { waitUntil: (p) => pending.push(p) });
  const response = result ? await result : undefined;
  await Promise.all(pending);
  return { response, counted: pending.length };
}

test("runs only for the download folder, and reads the Pages address vercel.json forwards to", { skip }, () => {
  assert.deepEqual(proxy.config, { matcher: "/download/:path*", runtime: "nodejs" });
  const routing = JSON.parse(fs.readFileSync(path.join(PROXY, "vercel.json"), "utf8"));
  assert.equal(routing.rewrites.at(-1).destination, `${proxy.ORIGIN}/$1`);
  assert.equal(proxy.RELEASES, RELEASES);
});

test("/download/latest redirects to the release's zip on GitHub and counts it", { skip }, async () => {
  publish("0.3.0");
  const { response, counted } = await visit("/download/latest", { "user-agent": BROWSER, "x-vercel-ip-country": "FR" });
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), `${RELEASES}/download/unreal-plugin-v0.3.0/${ZIP("0.3.0")}`);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(counted, 1);
  assert.equal(received.length, 1);
  assert.equal(received[0].path, "/i/v0/e/");
  const { api_key, event, distinct_id, properties } = received[0].body;
  assert.equal(api_key, "phc_test");
  assert.equal(event, "extension_downloaded");
  assert.match(distinct_id, /^[0-9a-f-]{36}$/);
  assert.deepEqual(properties, {
    plugin: "unreal", client: "browser", country: "FR", $process_person_profile: false, $geoip_disable: true,
    extension_version: "0.3.0", platform: "Mac", engine: "5.8",
  });
});

test("picks the zip for the visitor's system and the newest Unreal version", { skip }, async () => {
  publish("0.3.0", { assets: [ZIP("0.3.0", "5.6", "Win64"), ZIP("0.3.0", "5.10", "Win64"), ZIP("0.3.0", "5.9", "Win64"), ZIP("0.3.0")] });
  const tag = `${RELEASES}/download/unreal-plugin-v0.3.0`;
  assert.equal((await visit("/download/latest", { "user-agent": WINDOWS })).response.headers.get("location"), `${tag}/${ZIP("0.3.0", "5.10", "Win64")}`);
  assert.equal((await visit("/download/latest", { "user-agent": BROWSER })).response.headers.get("location"), `${tag}/${ZIP("0.3.0")}`);
  assert.deepEqual(received.map((r) => [r.body.properties.platform, r.body.properties.engine]), [["Win64", "5.10"], ["Mac", "5.8"]]);
});

test("sends other systems, and a system without a zip, to the site's list of downloads, uncounted", { skip }, async () => {
  publish("0.3.0");
  for (const agent of [LINUX, IPHONE, "curl/8.7.1", ""]) {
    const { response, counted } = await visit("/download/latest", { "user-agent": agent });
    assert.equal(response.headers.get("location"), DOWNLOADS, agent);
    assert.equal(counted, 0, agent);
  }
  publish("0.3.0", { assets: [ZIP("0.3.0", "5.8", "Win64")] });
  assert.equal((await visit("/download/latest", { "user-agent": BROWSER })).response.headers.get("location"), DOWNLOADS);
  assert.equal(received.length, 0);
});

test("/download/latest/UE5.7-Win64 redirects to that zip, in any case, and counts it", { skip }, async () => {
  publish("0.3.0");
  const tag = `${RELEASES}/download/unreal-plugin-v0.3.0`;
  for (const p of ["/download/latest/UE5.7-Win64", "/download/latest/ue5.7-win64/", "/download/latest/UE5.8-Mac"]) {
    const { response, counted } = await visit(p, { "user-agent": LINUX });
    assert.equal(response.status, 302, p);
    assert.equal(counted, 1, p);
  }
  assert.equal((await visit("/download/latest/UE5.7-Win64")).response.headers.get("location"), `${tag}/${ZIP("0.3.0", "5.7", "Win64")}`);
  assert.equal((await visit("/download/latest/ue5.7-win64/")).response.headers.get("location"), `${tag}/${ZIP("0.3.0", "5.7", "Win64")}`);
  assert.deepEqual(received.at(-1).body.properties.platform, "Win64");
  assert.deepEqual(received.at(-1).body.properties.engine, "5.7");
});

test("a zip the release does not have goes to the releases page, uncounted", { skip }, async () => {
  publish("0.3.0");
  for (const p of ["/download/latest/UE5.6-Mac", "/download/latest/UE5.9-Win64"]) {
    const { response, counted } = await visit(p, { "user-agent": BROWSER });
    assert.equal(response.headers.get("location"), RELEASES, p);
    assert.equal(counted, 0, p);
  }
  // Other names under download/latest/ are Pages' files.
  for (const p of ["/download/latest/index.html", "/download/latest/UE5.8-Linux", "/download/latest/UE5.8-Win64/index.html"]) {
    assert.deepEqual(await visit(p), { response: undefined, counted: 0 }, p);
  }
});

test("accepts the tags from before release-please, and the address with a trailing slash", { skip }, async () => {
  publish("0.2.1", { tag: "v0.2.1" });
  for (const p of ["/download/latest", "/download/latest/"]) {
    const { response } = await visit(p);
    assert.equal(response.headers.get("location"), `${RELEASES}/download/v0.2.1/${ZIP("0.2.1")}`, p);
  }
  assert.equal(received.length, 2);
});

test("uses a new anonymous identifier for every request", { skip }, async () => {
  publish("0.3.0");
  await visit("/download/latest", { "user-agent": BROWSER });
  await visit("/download/latest", { "user-agent": BROWSER });
  assert.notEqual(received[0].body.distinct_id, received[1].body.distinct_id);
});

test("reads latest.json on every request, so a new release takes over at once", { skip }, async () => {
  const prefix = publish("0.3.0");
  await visit("/download/latest");
  latest.set(prefix, { status: 200, body: body("0.4.0", "unreal-plugin-v0.4.0", ZIPS("0.4.0")) });
  const { response } = await visit("/download/latest");
  assert.equal(response.headers.get("location"), `${RELEASES}/download/unreal-plugin-v0.4.0/${ZIP("0.4.0")}`);
  assert.equal(latestReads.get(prefix), 2);
  assert.deepEqual(received.map((r) => r.body.properties.extension_version), ["0.3.0", "0.4.0"]);
});

test("sends people to the releases page, uncounted, without a readable latest.json naming a zip", { skip }, async () => {
  const cases = [
    () => publish(""),
    () => publish("0.3.0", { status: 404 }),
    () => publish("0.3.0", { status: 500 }),
    // The tag, the zips and the version must agree, and only release zips are served.
    () => publish("0.3.0", { tag: "unreal-plugin-v0.2.1" }),
    () => publish("0.3.0", { assets: [ZIP("0.2.1")] }),
    () => publish("0.3.0", { assets: [] }),
    () => publish("0.3.0", { assets: ["Scenario-0.3.0-UE5.8-Linux.zip"] }),
    () => publish("0.3.0", { assets: ["../../evil.zip"] }),
    () => publish("0.3.0", { tag: "v0.3.0/../../x" }),
    () => latest.set(publish("0.3.0"), { status: 200, body: { version: "0.3.0", tag: "unreal-plugin-v0.3.0", asset: ZIP("0.3.0") } }),
  ];
  for (const [i, setUp] of cases.entries()) {
    setUp();
    const { response, counted } = await visit("/download/latest", { "user-agent": BROWSER });
    assert.equal(response.status, 302, `case ${i}`);
    assert.equal(response.headers.get("location"), RELEASES, `case ${i}`);
    assert.equal(counted, 0, `case ${i}`);
  }
  // Pages cannot be reached at all.
  process.env.SITE_ORIGIN = "http://127.0.0.1:1";
  assert.equal((await visit("/download/latest")).response.headers.get("location"), RELEASES);
  assert.equal(received.length, 0);
});

test("sorts clients into crawlers, scripts, browsers and the rest, and keeps only two-letter countries", { skip }, async () => {
  publish("0.3.0");
  const agents = [
    ["Mozilla/5.0 (compatible; Googlebot/2.1)", "bot"],
    ["lychee/0.18", "bot"],
    ["curl/8.7.1", "tool"],
    ["", "tool"],
    [BROWSER, "browser"],
    ["UnrealEngine-CL-0 (Mac)", "other"],
  ];
  // An explicit zip, so every client is redirected to one and counted.
  for (const [agent] of agents) await visit("/download/latest/UE5.8-Mac", { "user-agent": agent, "x-vercel-ip-country": "not a code" });
  assert.deepEqual(received.map((r) => r.body.properties.client), agents.map(([, client]) => client));
  assert.ok(received.every((r) => !("country" in r.body.properties)));
});

test("redirects HEAD requests and resumed downloads without counting them, and leaves other paths to Pages", { skip }, async () => {
  publish("0.3.0");
  const head = await visit("/download/latest", {}, "HEAD");
  assert.equal(head.response.status, 302);
  assert.equal(head.counted, 0);
  assert.equal((await visit("/download/latest", { range: "bytes=1000-" })).counted, 0);
  assert.equal((await visit("/download/latest", { range: "bytes=0-" })).counted, 1);
  for (const p of ["/download/", "/download/latest.json", `/download/${ZIP("0.3.0")}`, "/"]) {
    assert.deepEqual(await visit(p), { response: undefined, counted: 0 }, p);
  }
  assert.equal((await visit("/download/latest", {}, "POST")).response, undefined);
  assert.equal(received.length, 1);
});

test("counts nothing without a PostHog token, and still redirects", { skip }, async () => {
  publish("0.3.0");
  delete process.env.POSTHOG_PROJECT_TOKEN;
  try {
    const { response, counted } = await visit("/download/latest");
    assert.equal(response.headers.get("location"), `${RELEASES}/download/unreal-plugin-v0.3.0/${ZIP("0.3.0")}`);
    assert.equal(counted, 0);
  } finally {
    process.env.POSTHOG_PROJECT_TOKEN = "phc_test";
  }
  assert.equal(received.length, 0);
});

test("a failed send is logged and changes nothing", { skip }, async (t) => {
  publish("0.3.0");
  const warn = t.mock.method(console, "warn", () => {});
  posthogStatus = 500;
  const { response } = await visit("/download/latest");
  assert.equal(response.status, 302);
  assert.deepEqual(warn.mock.calls.map((c) => c.arguments[0]), ["Download count not recorded: HTTP 500"]);
});
