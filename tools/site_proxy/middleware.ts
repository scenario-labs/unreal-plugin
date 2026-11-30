// Counts plugin downloads on unreal.scenario.com (adapted from
// scenario-labs/unity-plugin, MIT). Every other path goes through vercel.json
// to GitHub Pages unchanged.
//
// /download/latest answers itself with a redirect to the latest release's
// macOS zip on GitHub, so a page can link one address that never changes.
// GitHub serves the zip, not this site, so the redirect is what is counted. It
// reads download/latest.json from Pages on every request: a remembered
// version could outlive the release it names. Without a readable latest.json
// naming a zip, it sends people to the releases page and counts nothing.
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
type Latest = { version: string; tag: string; asset: string };

// Crawlers, link checkers and previews, matched before browsers because many
// announce themselves as "Mozilla/5.0 (compatible; ...bot...)".
const BOT = /bot|crawl|spider|slurp|facebookexternalhit|preview|lychee|linkcheck|headless|lighthouse/i;
// Scripts and command-line tools; an empty User-Agent counts as one too.
const TOOL = /^(curl|wget|python|go-http-client|node|undici|axios|okhttp|java|libwww|httpie|aiohttp)|powershell/i;
// Release tags: v0.2.1 before release-please, unreal-plugin-v0.3.0 after.
const TAG = /^(?:unreal-plugin-)?v(\d+\.\d+\.\d+)$/;
// The zip tools/build.sh packages for one engine version, as the releases name it.
const ASSET = /^Scenario-(\d+\.\d+\.\d+)-UE\d+\.\d+-Mac\.zip$/;
const LATEST = new Set(["/download/latest", "/download/latest/"]);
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

/** The event's fields for a download that starts here, or undefined when it does not count. */
function describe(request: Request, version: string): Properties | undefined {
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
  return properties;
}

/** One read of download/latest.json: the release it names, or null when it names none or cannot be read. */
async function readLatest(origin: string): Promise<Latest | null> {
  try {
    const response = await fetch(`${origin}/download/latest.json`, { signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!response.ok) return null;
    const { version, tag, asset } = (await response.json()) as Record<string, unknown>;
    if (typeof version !== "string" || typeof tag !== "string" || typeof asset !== "string") return null;
    // The tag, the zip and the version must agree, so the redirect only ever names a file of that release.
    if (TAG.exec(tag)?.[1] !== version || ASSET.exec(asset)?.[1] !== version) return null;
    return { version, tag, asset };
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

/** /download/latest: a redirect to the latest zip, counted, or to the releases page. */
async function redirectToLatest(request: Request, context: RequestContext): Promise<Response> {
  const latest = await readLatest(env("SITE_ORIGIN") || ORIGIN);
  const location = latest ? `${RELEASES}/download/${latest.tag}/${latest.asset}` : RELEASES;
  const token = env("POSTHOG_PROJECT_TOKEN");
  const properties = latest && token ? describe(request, latest.version) : undefined;
  if (token && properties) context.waitUntil(send(token, properties));
  return new Response(null, { status: 302, headers: { location, "cache-control": "no-store" } });
}

export default function middleware(request: Request, context: RequestContext): Promise<Response> | undefined {
  const path = new URL(request.url).pathname;
  if (LATEST.has(path) && (request.method === "GET" || request.method === "HEAD")) return redirectToLatest(request, context);
  return undefined;
}
