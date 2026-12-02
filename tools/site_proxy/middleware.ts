// Counts plugin downloads on unreal.scenario.com (adapted from
// scenario-labs/unity-plugin, MIT). Every other path goes through vercel.json
// to GitHub Pages unchanged.
//
// /download/latest answers itself with a redirect to one of the latest
// release's zips on GitHub, so a page can link one address that never changes:
// the Windows zip for the newest Unreal version to a Windows browser, the macOS
// one to a Mac, and the site's list of downloads to anything else.
// /download/latest/UE5.7-Win64 (any case) redirects to that one zip. GitHub
// serves the zip, not this site, so the redirect is what is counted. It reads
// download/latest.json from Pages on every request: a remembered version could
// outlive the release it names. Without a readable latest.json naming a zip,
// or for a zip the release does not have, it sends people to the releases page
// and counts nothing.
//
// The count is sent after the redirect is answered, and any failure only
// loses it. Nothing identifies the visitor: no IP address, no stable
// identifier, only the fields built below.

export const config = { matcher: "/download/:path*", runtime: "nodejs" };
// The GitHub Pages copy of the site: vercel.json forwards every request there.
export const ORIGIN = "https://scenario-labs.github.io/unreal-plugin";
export const RELEASES = "https://github.com/scenario-labs/unreal-plugin/releases";

interface RequestContext {
  waitUntil(promise: Promise<unknown>): void;
}

type Properties = Record<string, string | boolean>;
type Zip = { name: string; engine: string; platform: string };
type Latest = { version: string; tag: string; zips: Zip[] };

// Crawlers, link checkers and previews, matched before browsers because many
// announce themselves as "Mozilla/5.0 (compatible; ...bot...)".
const BOT = /bot|crawl|spider|slurp|facebookexternalhit|preview|lychee|linkcheck|headless|lighthouse/i;
// Scripts and command-line tools; an empty User-Agent counts as one too.
const TOOL = /^(curl|wget|python|go-http-client|node|undici|axios|okhttp|java|libwww|httpie|aiohttp)|powershell/i;
// Release tags: v0.2.1 before release-please, unreal-plugin-v0.3.0 after.
const TAG = /^(?:unreal-plugin-)?v(\d+\.\d+\.\d+)$/;
// A zip packaged for one engine version and system, as the releases name it.
const ASSET = /^Scenario-(\d+\.\d+\.\d+)-UE(\d+\.\d+)-(Win64|Mac)\.zip$/;
const LATEST = /^\/download\/latest\/?$/;
// One zip, named by its engine version and system as in its file name.
const CHOSEN = /^\/download\/latest\/UE(\d+\.\d+)-(Win64|Mac)\/?$/i;
const TIMEOUT_MS = 2000;

// Read through globalThis: Vercel type-checks this file without Node's types.
function env(name: string): string | undefined {
  return (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.[name];
}

/** Who made the request: a crawler, a script, a browser or something else. */
function classify(agent: string): string {
  if (BOT.test(agent)) return "bot";
  if (!agent || TOOL.test(agent)) return "tool";
  if (agent.startsWith("Mozilla/")) return "browser";
  return "other";
}

/** The zips' system for the visitor's: Win64, Mac, or undefined for a system without a zip (phones, Linux). */
function system(agent: string): string | undefined {
  // iPhones and iPads also say "like Mac OS X".
  if (/iPhone|iPad|iPod|Android/i.test(agent)) return undefined;
  if (/Windows NT|Win64|WOW64/i.test(agent)) return "Win64";
  if (/Macintosh|Mac OS X/i.test(agent)) return "Mac";
  return undefined;
}

/** 5.10 after 5.9. */
function engineOrder(engine: string): number {
  const [major, minor] = engine.split(".").map(Number);
  return major * 1000 + minor;
}

/** The event's fields for a download that starts here, or undefined when it does not count. */
function describe(request: Request, version: string, zip: Zip): Properties | undefined {
  if (request.method !== "GET") return undefined;
  // A resumed download already counted when it started.
  const range = request.headers.get("range");
  if (range && !range.startsWith("bytes=0-")) return undefined;
  // The PostHog project is shared with other Scenario plugins.
  const properties: Properties = { plugin: "unreal", client: classify(request.headers.get("user-agent") ?? "") };
  const country = request.headers.get("x-vercel-ip-country") ?? "";
  if (/^[A-Z]{2}$/.test(country)) properties.country = country;
  // Anonymous events: no person profile, and no location from the proxy's own address.
  properties.$process_person_profile = false;
  properties.$geoip_disable = true;
  properties.extension_version = version;
  properties.platform = zip.platform;
  properties.engine = zip.engine;
  return properties;
}

/** One read of download/latest.json: the release and the zips it names, or null when it names none or cannot be read. */
async function readLatest(origin: string): Promise<Latest | null> {
  try {
    const response = await fetch(`${origin}/download/latest.json`, { signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!response.ok) return null;
    const { version, tag, assets } = (await response.json()) as Record<string, unknown>;
    if (typeof version !== "string" || typeof tag !== "string" || !Array.isArray(assets)) return null;
    if (TAG.exec(tag)?.[1] !== version) return null;
    // Each zip's engine and system come from its name, which must carry the release's version,
    // so a redirect only ever names a file of that release.
    const zips: Zip[] = [];
    for (const asset of assets) {
      const name = (asset as { name?: unknown } | null)?.name;
      const match = typeof name === "string" ? ASSET.exec(name) : null;
      if (match && match[1] === version) zips.push({ name: match[0], engine: match[2], platform: match[3] });
    }
    return zips.length ? { version, tag, zips } : null;
  } catch {
    return null;
  }
}

async function send(token: string, properties: Properties): Promise<void> {
  const host = env("POSTHOG_HOST") || "https://us.i.posthog.com";
  try {
    const response = await fetch(`${host}/i/v0/e/`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ api_key: token, event: "extension_downloaded", distinct_id: crypto.randomUUID(), properties }),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!response.ok) console.warn(`Download count not recorded: HTTP ${response.status}`);
  } catch (error) {
    console.warn(`Download count not recorded: ${(error as Error).name}`);
  }
}

/** The zip for the visitor's system and the newest engine, or the one the path names. */
function pick(latest: Latest, request: Request, chosen: RegExpExecArray | null): Zip | undefined {
  if (chosen) {
    return latest.zips.find((zip) => zip.engine === chosen[1] && zip.platform.toLowerCase() === chosen[2].toLowerCase());
  }
  const platform = system(request.headers.get("user-agent") ?? "");
  const zips = latest.zips.filter((zip) => zip.platform === platform);
  return zips.sort((a, b) => engineOrder(b.engine) - engineOrder(a.engine))[0];
}

/** /download/latest and /download/latest/UEx.y-System: a redirect to a zip, counted, or to a page listing them. */
async function redirectToLatest(request: Request, context: RequestContext, chosen: RegExpExecArray | null): Promise<Response> {
  const latest = await readLatest(env("SITE_ORIGIN") || ORIGIN);
  const zip = latest ? pick(latest, request, chosen) : undefined;
  let location = RELEASES;
  if (latest && zip) location = `${RELEASES}/download/${latest.tag}/${zip.name}`;
  // No zip for this system: the site's list of every zip and of the installer.
  else if (latest && !chosen) location = new URL("/#downloads", request.url).href;
  const token = env("POSTHOG_PROJECT_TOKEN");
  const properties = latest && zip && token ? describe(request, latest.version, zip) : undefined;
  if (token && properties) context.waitUntil(send(token, properties));
  return new Response(null, { status: 302, headers: { location, "cache-control": "no-store" } });
}

export default function middleware(request: Request, context: RequestContext): Promise<Response> | undefined {
  if (request.method !== "GET" && request.method !== "HEAD") return undefined;
  const path = new URL(request.url).pathname;
  const chosen = CHOSEN.exec(path);
  if (chosen || LATEST.test(path)) return redirectToLatest(request, context, chosen);
  return undefined;
}
