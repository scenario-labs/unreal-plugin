"use strict";
// Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
//
// The Scenario panel's own logic (canvas/scenario.canvas/panel/scenario.js):
// the device-code sign-in, token renewal, the API calls and the rules for
// credits and files. Run: node --test "tools/tests/*.test.js"

const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const S = require(path.join(__dirname, "..", "..", "canvas", "scenario.canvas", "panel", "scenario.js"));

const config = { api: "https://api.example.com/v1", issuer: "https://id.example.com", clientId: "client-test", scopes: "openid offline_access" };

function memoryStorage(initial = {}) {
  const values = new Map(Object.entries(initial));
  return {
    values,
    get: async (key) => values.get(key),
    set: async (key, value) => { values.set(key, value); },
    remove: async (key) => { values.delete(key); },
  };
}

function token(claims) {
  const part = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
  return part({ alg: "none" }) + "." + part(claims) + ".sig";
}

/** A sign-in server that answers each form post from a script of replies. */
function scriptedServer(replies) {
  const calls = [];
  return {
    calls,
    postForm: async (url, fields) => {
      calls.push({ url, fields });
      const next = replies.shift();
      if (!next) throw new Error("unexpected request to " + url);
      return next;
    },
  };
}

test("the device sign-in waits through pending and slow_down, then keeps the session", async () => {
  let clock = 1000;
  const waits = [];
  const server = scriptedServer([
    { status: 200, json: { device_code: "dev-1", user_code: "ABCD-EFGH", verification_uri: "https://id.example.com/device", verification_uri_complete: "https://id.example.com/device?user_code=ABCD-EFGH", interval: 5, expires_in: 600 } },
    { status: 400, json: { error: "authorization_pending" } },
    { status: 400, json: { error: "slow_down" } },
    { status: 200, json: { access_token: "access-1", refresh_token: "refresh-1", expires_in: 3600, id_token: token({ email: "artist@example.com" }) } },
  ]);
  const storage = memoryStorage();
  const auth = S.createAuth({ config, postForm: server.postForm, storage, now: () => clock, wait: async (ms) => { waits.push(ms); clock += ms; } });

  const flow = await auth.start();
  assert.equal(flow.userCode, "ABCD-EFGH");
  assert.equal(flow.verificationUriComplete, "https://id.example.com/device?user_code=ABCD-EFGH");
  assert.deepEqual(server.calls[0], { url: "https://id.example.com/oauth/device_authorization", fields: { client_id: "client-test", scope: "openid offline_access" } });

  const session = await auth.finish(flow);
  assert.deepEqual(waits, [5000, 5000, 10000]);
  assert.equal(server.calls[1].fields.grant_type, "urn:ietf:params:oauth:grant-type:device_code");
  assert.equal(server.calls[1].fields.device_code, "dev-1");
  assert.equal(session.email, "artist@example.com");
  assert.equal(storage.values.get("session").refreshToken, "refresh-1");
  assert.equal(await auth.accessToken(), "access-1");
});

test("a declined or expired code says so", async () => {
  let clock = 0;
  const declined = scriptedServer([{ status: 400, json: { error: "access_denied" } }]);
  const auth = S.createAuth({ config, postForm: declined.postForm, storage: memoryStorage(), now: () => clock, wait: async (ms) => { clock += ms; } });
  await assert.rejects(auth.finish({ deviceCode: "d", intervalMs: 5000, expiresAt: 60000 }), { code: "Declined" });

  const late = S.createAuth({ config, postForm: async () => ({ status: 400, json: { error: "authorization_pending" } }), storage: memoryStorage(), now: () => clock, wait: async (ms) => { clock += ms; } });
  clock = 0;
  await assert.rejects(late.finish({ deviceCode: "d", intervalMs: 5000, expiresAt: 12000 }), { code: "Expired" });
});

test("an access token about to expire is renewed once, keeping the rotated refresh token", async () => {
  const clock = 10 * 60 * 1000;
  const storage = memoryStorage({ session: { accessToken: "old", refreshToken: "refresh-1", expiresAt: clock + 30 * 1000, email: "artist@example.com" } });
  const server = scriptedServer([{ status: 200, json: { access_token: "new", refresh_token: "refresh-2", expires_in: 3600 } }]);
  const auth = S.createAuth({ config, postForm: server.postForm, storage, now: () => clock });

  const [a, b] = await Promise.all([auth.accessToken(), auth.accessToken()]);
  assert.equal(a, "new");
  assert.equal(b, "new");
  assert.equal(server.calls.length, 1, "two callers share one renewal");
  assert.deepEqual(server.calls[0].fields, { grant_type: "refresh_token", refresh_token: "refresh-1", client_id: "client-test" });
  const saved = storage.values.get("session");
  assert.equal(saved.refreshToken, "refresh-2");
  assert.equal(saved.email, "artist@example.com");
});

test("a refused renewal signs out", async () => {
  const storage = memoryStorage({ session: { accessToken: "old", refreshToken: "refresh-1", expiresAt: 0 } });
  const auth = S.createAuth({ config, postForm: async () => ({ status: 400, json: { error: "invalid_grant" } }), storage, now: () => 1000 });
  await assert.rejects(auth.accessToken(), { code: "SignedOut" });
  assert.equal(storage.values.has("session"), false);
  await assert.rejects(auth.accessToken(), { code: "SignedOut" });
});

test("signing out forgets the session and revokes the refresh token", async () => {
  const storage = memoryStorage({ session: { accessToken: "a", refreshToken: "refresh-1", expiresAt: 0 } });
  const server = scriptedServer([{ status: 200, json: {} }]);
  const auth = S.createAuth({ config, postForm: server.postForm, storage });
  await auth.signOut();
  assert.equal(storage.values.has("session"), false);
  assert.equal(server.calls[0].url, "https://id.example.com/oauth/token/revoke");
  assert.equal(server.calls[0].fields.token, "refresh-1");
});

function fakeAuth() {
  let forced = 0;
  return {
    get forced() { return forced; },
    accessToken: async ({ force } = {}) => { if (force) forced += 1; return force ? "fresh" : "stale"; },
  };
}

test("API calls carry the bearer token and the workspace, and retry once after a 401", async () => {
  const sent = [];
  const replies = [{ status: 401, json: {} }, { status: 200, json: { assets: [{ id: "asset_1", kind: "image" }, { id: "asset_meta", kind: "json" }], nextPaginationToken: "p2" } }];
  const auth = fakeAuth();
  const api = S.createApi({
    config, auth, put: async () => ({ status: 200 }),
    request: async (url, init) => { sent.push({ url, init }); return replies.shift(); },
    workspace: () => ({ teamId: "team-test", projectId: "project-test" }),
  });
  const page = await api.assets({ kind: "image", pageSize: 30 });
  assert.deepEqual(page, { assets: [{ id: "asset_1", kind: "image" }], next: "p2" }, "JSON assets a job keeps are no library items");
  assert.equal(sent.length, 2);
  assert.equal(sent[0].init.headers.Authorization, "Bearer stale");
  assert.equal(sent[1].init.headers.Authorization, "Bearer fresh");
  const url = new URL(sent[1].url);
  assert.equal(url.origin + url.pathname, "https://api.example.com/v1/assets");
  assert.equal(url.searchParams.get("types"), "txt2img,img2img,uploaded");
  assert.equal(url.searchParams.get("teamId"), "team-test");
  assert.equal(url.searchParams.get("projectId"), "project-test");
});

test("an API refusal comes back with Scenario's reason", async () => {
  const api = S.createApi({ config, auth: fakeAuth(), put: async () => ({}), request: async () => ({ status: 403, json: { reason: "You cannot access this team or project" } }) });
  await assert.rejects(api.teams(), { code: "Scenario", status: 403, message: "You cannot access this team or project" });
});

test("search sends the query, the kind filter and an offset", async () => {
  let body;
  const api = S.createApi({ config, auth: fakeAuth(), put: async () => ({}), request: async (url, init) => { body = JSON.parse(init.body); return { status: 200, json: { hits: [{ id: "a", kind: "image" }, { id: "b", kind: "image" }] } }; } });
  const page = await api.search({ query: "stone castle", kind: "image", offset: 30, limit: 2 });
  assert.deepEqual(body, { limit: 2, offset: 30, query: "stone castle", filter: 'kind = "image"' });
  assert.equal(page.next, 32);
  const empty = await api.search({ limit: 30 });
  assert.equal(empty.next, 0);
  assert.deepEqual(body, { limit: 30, offset: 0, filter: "kind EXISTS", sortBy: ["createdAt:desc"] });
});

test("an upload puts the bytes, completes it, and waits for the asset id", async () => {
  const calls = [];
  const replies = [
    { status: 200, json: { upload: { id: "upload-1", parts: [{ number: 1, url: "https://bucket.example.com/part-1" }] } } },
    { status: 200, json: {} },
    { status: 200, json: { upload: { status: "processing" } } },
    { status: 200, json: { upload: { status: "imported", entityId: "asset_new" } } },
  ];
  const puts = [];
  const api = S.createApi({
    config, auth: fakeAuth(),
    request: async (url, init) => { calls.push({ url, init }); return replies.shift(); },
    put: async (url, options) => { puts.push({ url, options }); return { status: 200 }; },
    wait: async () => {},
  });
  const data = new Uint8Array([1, 2, 3]).buffer;
  const id = await api.upload({ name: "castle.png", data, contentType: "image/png", kind: "image" });
  assert.equal(id, "asset_new");
  assert.deepEqual(JSON.parse(calls[0].init.body), { fileName: "castle.png", contentType: "image/png", kind: "image", fileSize: 3, parts: 1 });
  assert.equal(puts[0].url, "https://bucket.example.com/part-1");
  assert.equal(puts[0].options.contentType, "image/png");
  assert.match(calls[1].url, /\/uploads\/upload-1\/action/);
  assert.deepEqual(JSON.parse(calls[1].init.body), { action: "complete" });
});

test("a failed import is reported with its reason", async () => {
  const replies = [
    { status: 200, json: { upload: { id: "u", parts: [{ number: 1, url: "https://bucket.example.com/p" }] } } },
    { status: 200, json: {} },
    { status: 200, json: { upload: { status: "failed", errorMessage: "unsupported file" } } },
  ];
  const api = S.createApi({ config, auth: fakeAuth(), request: async () => replies.shift(), put: async () => ({ status: 200 }), wait: async () => {} });
  await assert.rejects(api.upload({ name: "a.bin", data: new ArrayBuffer(1), contentType: "application/octet-stream", kind: "3d" }), /unsupported file/);
});

test("credits left count the plan, one-shot packs and overage the way billing does", () => {
  assert.equal(S.remainingCredits({ limits: { creativeUnits: 1000 }, values: { creativeUnits: 250 }, oneShotCreativeUnits: [] }), 750);
  assert.equal(S.remainingCredits({ limits: { creativeUnits: 1000 }, values: { creativeUnits: 1200 }, oneShotCreativeUnits: [{ remaining: 300 }] }), 300);
  assert.equal(S.remainingCredits({ limits: { creativeUnits: 100 }, values: { creativeUnits: 500 }, oneShotCreativeUnits: [] }), 0);
  assert.equal(S.remainingCredits({}), 0);
  assert.equal(S.formatCredits(12345.678), "12,345.68");
});

test("assets get a kind, a title, a thumbnail and a file name", () => {
  const image = { id: "asset_a", kind: "image", url: "https://cdn.example.com/a", metadata: { prompt: "a stone castle on a hill, golden hour" } };
  assert.equal(S.assetKind(image), "image");
  assert.equal(S.assetTitle(image), "a stone castle on a hill, golden hour");
  assert.equal(S.thumbnailUrl(image), "https://cdn.example.com/a");
  assert.equal(S.fileNameFor(image, "image/png"), "a-stone-castle-on-a-hill-golden-hour.png");

  const mesh = { id: "asset_m", mimeType: "model/gltf-binary", name: "Crate", thumbnail: { url: "https://cdn.example.com/t" } };
  assert.equal(S.assetKind(mesh), "3d");
  assert.equal(S.thumbnailUrl(mesh), "https://cdn.example.com/t");
  assert.equal(S.fileNameFor(mesh), "Crate.glb");

  const sound = { id: "asset_s", kind: "audio", metadata: { prompt: "asset_prompttext" } };
  assert.equal(S.assetTitle(sound), "Scenario sound", "a prompt kept as an asset id is no title, and neither is the id");
  assert.equal(S.fileNameFor({ id: "asset_x", kind: "image" }, "image/png"), "Scenario-image.png");
  assert.equal(S.thumbnailUrl(sound), "");
  assert.equal(S.contentTypeFor("door.wav"), "audio/wav");
  assert.equal(S.contentTypeFor("scan.xyz", "application/x-test"), "application/x-test");
});

test("the form body encodes every field and leaves out empty ones", () => {
  assert.equal(S.formBody({ a: "x y", b: undefined, c: "1&2" }), "a=x%20y&c=1%262");
  assert.deepEqual(S.jwtClaims(token({ email: "e@example.com" })), { email: "e@example.com" });
  assert.equal(S.jwtClaims("not-a-token"), null);
});
