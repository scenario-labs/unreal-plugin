// Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
//
// The Scenario side of the panel, with no page or app code in it: the panel's
// own sign-in (OAuth device code), the Scenario API calls it makes, and the
// rules for credits, asset kinds and file names. app.js hands it the app's
// services (requests, storage); the tests in tools/tests hand it fakes.
(function (root, factory) {
  const scenario = factory();
  if (typeof module === 'object' && module.exports) {
    module.exports = scenario;
  } else {
    root.Scenario = scenario;
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const SESSION_KEY = 'session';
  const DEVICE_GRANT = 'urn:ietf:params:oauth:grant-type:device_code';
  // Renew the access token this long before it expires.
  const RENEW_MARGIN_MS = 60 * 1000;
  // The asset list filters by how an asset was made, not by kind (as the Unreal plugin's Library does).
  const KIND_TYPES = {
    image: 'txt2img,img2img,uploaded',
    '3d': 'uploaded-3d,img23d,txt23d,3d23d',
    video: 'img2video,txt2video,uploaded-video',
    audio: 'txt2audio,audio2audio,uploaded-audio',
  };
  // A card's media type, as Unreal Canvas names it, to the kind Scenario stores it as.
  const CARD_KINDS = { image: 'image', video: 'video', audio: 'audio', mesh: '3d' };
  const EXTENSIONS = {
    'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif',
    'video/mp4': 'mp4', 'video/quicktime': 'mov', 'video/webm': 'webm',
    'audio/mpeg': 'mp3', 'audio/wav': 'wav', 'audio/x-wav': 'wav', 'audio/ogg': 'ogg', 'audio/flac': 'flac',
    'model/gltf-binary': 'glb', 'model/gltf+json': 'gltf', 'model/obj': 'obj', 'model/vnd.usdz+zip': 'usdz',
    'application/octet-stream': 'bin',
  };
  const CONTENT_TYPES = {
    png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif',
    mp4: 'video/mp4', mov: 'video/quicktime', webm: 'video/webm',
    mp3: 'audio/mpeg', wav: 'audio/wav', ogg: 'audio/ogg', flac: 'audio/flac',
    glb: 'model/gltf-binary', gltf: 'model/gltf+json', obj: 'model/obj', fbx: 'application/octet-stream',
    usdz: 'model/vnd.usdz+zip',
  };

  /** A failure the panel shows as it is: `code` says which kind (SignedOut, Scenario, Network, Pending). */
  class ScenarioError extends Error {
    constructor(message, code, status) {
      super(message);
      this.name = 'ScenarioError';
      this.code = code || 'Scenario';
      this.status = status;
    }
  }

  function sleep(ms, signal) {
    return new Promise((resolve, reject) => {
      if (signal && signal.aborted) {
        reject(new ScenarioError('Stopped.', 'Cancelled'));
        return;
      }
      const timer = setTimeout(resolve, ms);
      if (signal) {
        signal.addEventListener('abort', () => {
          clearTimeout(timer);
          reject(new ScenarioError('Stopped.', 'Cancelled'));
        }, { once: true });
      }
    });
  }

  /** The JSON payload of a JWT, or null. Read only to show who is signed in: the API checks the token. */
  function jwtClaims(token) {
    try {
      const part = String(token).split('.')[1];
      const base64 = part.replace(/-/g, '+').replace(/_/g, '/');
      const padded = base64 + '='.repeat((4 - (base64.length % 4)) % 4);
      const text = typeof atob === 'function'
        ? decodeURIComponent(Array.from(atob(padded), (c) => '%' + c.charCodeAt(0).toString(16).padStart(2, '0')).join(''))
        : Buffer.from(padded, 'base64').toString('utf8');
      return JSON.parse(text);
    } catch (error) {
      return null;
    }
  }

  function formBody(fields) {
    return Object.keys(fields)
      .filter((key) => fields[key] !== undefined && fields[key] !== null)
      .map((key) => encodeURIComponent(key) + '=' + encodeURIComponent(fields[key]))
      .join('&');
  }

  /**
   * The panel's sign-in: the OAuth device code flow against Scenario's sign-in
   * server, as a public client (no secret). The session lives in the
   * extension's storage, the one place a panel can keep anything.
   *
   * @param {object} options
   * @param {object} options.config issuer, clientId, scopes
   * @param {(url: string, fields: object) => Promise<{status: number, json: any}>} options.postForm
   * @param {{get: Function, set: Function, remove: Function}} options.storage
   * @param {() => number} [options.now]
   */
  function createAuth({ config, postForm, storage, now = () => Date.now(), wait = sleep }) {
    let renewing = null;

    async function load() {
      const saved = await storage.get(SESSION_KEY);
      return saved && saved.refreshToken ? saved : null;
    }

    async function save(tokens, previous) {
      const session = {
        accessToken: tokens.access_token,
        // Clerk rotates refresh tokens: keep the new one, or the old one when none came back.
        refreshToken: tokens.refresh_token || (previous && previous.refreshToken),
        expiresAt: now() + Math.max(0, Number(tokens.expires_in) || 0) * 1000,
        email: (jwtClaims(tokens.id_token) || {}).email || (previous && previous.email) || '',
      };
      await storage.set(SESSION_KEY, session);
      return session;
    }

    /** Starts a sign-in: the code to show and the page where the user enters it. */
    async function start() {
      const reply = await postForm(config.issuer + '/oauth/device_authorization', {
        client_id: config.clientId,
        scope: config.scopes,
      });
      const body = reply.json || {};
      if (reply.status !== 200 || !body.device_code) {
        throw new ScenarioError(body.error_description || 'Scenario did not start the sign-in (HTTP ' + reply.status + ').', 'Scenario', reply.status);
      }
      return {
        deviceCode: body.device_code,
        userCode: body.user_code,
        verificationUri: body.verification_uri,
        verificationUriComplete: body.verification_uri_complete || body.verification_uri,
        intervalMs: Math.max(1, Number(body.interval) || 5) * 1000,
        expiresAt: now() + (Number(body.expires_in) || 600) * 1000,
      };
    }

    /** Waits until the user approved the code in their browser, then keeps the session. */
    async function finish(flow, signal) {
      let interval = flow.intervalMs;
      while (now() < flow.expiresAt) {
        await wait(interval, signal);
        const reply = await postForm(config.issuer + '/oauth/token', {
          grant_type: DEVICE_GRANT,
          device_code: flow.deviceCode,
          client_id: config.clientId,
        });
        const body = reply.json || {};
        if (reply.status === 200 && body.access_token) {
          return save(body, null);
        }
        if (body.error === 'authorization_pending') {
          continue;
        }
        if (body.error === 'slow_down') {
          interval += 5000;
          continue;
        }
        if (body.error === 'access_denied') {
          throw new ScenarioError('The sign-in was declined in the browser.', 'Declined');
        }
        if (body.error === 'expired_token') {
          break;
        }
        throw new ScenarioError(body.error_description || 'Scenario refused the sign-in (HTTP ' + reply.status + ').', 'Scenario', reply.status);
      }
      throw new ScenarioError('The code expired before it was entered. Start again.', 'Expired');
    }

    async function renew(session) {
      const reply = await postForm(config.issuer + '/oauth/token', {
        grant_type: 'refresh_token',
        refresh_token: session.refreshToken,
        client_id: config.clientId,
      });
      const body = reply.json || {};
      if (reply.status === 200 && body.access_token) {
        return save(body, session);
      }
      if (reply.status === 400 || reply.status === 401) {
        // The refresh token was revoked or expired: the user signs in again.
        await storage.remove(SESSION_KEY);
        throw new ScenarioError('Your Scenario sign-in has ended. Sign in again.', 'SignedOut', reply.status);
      }
      throw new ScenarioError('Scenario could not renew the sign-in (HTTP ' + reply.status + ').', 'Network', reply.status);
    }

    /** A valid access token, renewed first when it is about to expire. Throws SignedOut without a session. */
    async function accessToken({ force = false } = {}) {
      const session = await load();
      if (!session) {
        throw new ScenarioError('Sign in to Scenario first.', 'SignedOut');
      }
      if (!force && session.accessToken && session.expiresAt - RENEW_MARGIN_MS > now()) {
        return session.accessToken;
      }
      // One renewal at a time: a rotated refresh token works once.
      if (!renewing) {
        renewing = renew(session).finally(() => { renewing = null; });
      }
      return (await renewing).accessToken;
    }

    async function signOut() {
      const session = await load();
      await storage.remove(SESSION_KEY);
      if (session && session.refreshToken) {
        try {
          await postForm(config.issuer + '/oauth/token/revoke', {
            token: session.refreshToken,
            token_type_hint: 'refresh_token',
            client_id: config.clientId,
          });
        } catch (error) {
          // Signed out here either way; the token ends on its own.
        }
      }
    }

    return { start, finish, accessToken, signOut, session: load };
  }

  /** Credits left this period, the way Scenario's billing counts them (plan, then one-shot packs). */
  function remainingCredits(limits) {
    const plan = Number(limits && limits.limits && limits.limits.creativeUnits) || 0;
    const used = Number(limits && limits.values && limits.values.creativeUnits) || 0;
    const packs = ((limits && limits.oneShotCreativeUnits) || []).reduce((sum, pack) => sum + (Number(pack.remaining) || 0), 0);
    const total = plan + packs + Math.max(0, used - plan);
    return Math.max(0, total - Math.min(used, total));
  }

  function formatCredits(value) {
    const rounded = Math.round(value * 100) / 100;
    return rounded.toLocaleString('en-US', { maximumFractionDigits: 2 });
  }

  /** image, video, 3d or audio, from the asset's kind or its MIME type. */
  function assetKind(asset) {
    const kind = String((asset && asset.kind) || '').toLowerCase();
    if (kind.startsWith('image')) return 'image';
    if (kind === 'video' || kind === '3d' || kind === 'audio') return kind;
    const mime = String((asset && asset.mimeType) || '').toLowerCase();
    if (mime.startsWith('image/')) return 'image';
    if (mime.startsWith('video/')) return 'video';
    if (mime.startsWith('audio/')) return 'audio';
    if (mime.startsWith('model/')) return '3d';
    return kind || 'file';
  }

  function thumbnailUrl(asset) {
    if (!asset) return '';
    if (asset.thumbnail && typeof asset.thumbnail === 'object' && asset.thumbnail.url) return asset.thumbnail.url;
    if (typeof asset.thumbnail === 'string' && asset.thumbnail) return asset.thumbnail;
    return assetKind(asset) === 'image' ? asset.url || '' : '';
  }

  const KIND_NAMES = { image: 'image', video: 'video', '3d': '3D model', audio: 'sound' };

  /** What to call an asset: its name, else the start of its prompt, else its kind. */
  function assetTitle(asset) {
    const metadata = (asset && asset.metadata) || {};
    const prompt = typeof metadata.prompt === 'string' && !metadata.prompt.startsWith('asset_') ? metadata.prompt : '';
    return (asset && asset.name) || prompt.slice(0, 80) || 'Scenario ' + (KIND_NAMES[assetKind(asset)] || 'asset');
  }

  function fileNameFor(asset, contentType) {
    const base = assetTitle(asset).replace(/[^A-Za-z0-9 _.-]+/g, ' ').trim().replace(/\s+/g, '-').slice(0, 60) || 'scenario-asset';
    const extension = EXTENSIONS[String(contentType || asset.mimeType || '').split(';')[0].toLowerCase()];
    if (!extension || /\.[A-Za-z0-9]{2,5}$/.test(base)) return base;
    return base + '.' + extension;
  }

  function contentTypeFor(name, fallback) {
    const match = /\.([A-Za-z0-9]+)$/.exec(String(name || ''));
    return (match && CONTENT_TYPES[match[1].toLowerCase()]) || fallback || 'application/octet-stream';
  }

  /**
   * The Scenario API, as the signed-in user. Every call carries the team and
   * project the panel uses, as an OAuth token needs; without them the API uses
   * the user's current team and its default project.
   *
   * @param {object} options
   * @param {object} options.config api (base URL)
   * @param {object} options.auth what createAuth returns
   * @param {(url: string, init: object) => Promise<{status: number, json: any}>} options.request the panel's own fetch
   * @param {(url: string, init: object) => Promise<{status: number}>} options.put a PUT of bytes to a presigned upload URL
   * @param {() => {teamId?: string, projectId?: string}} options.workspace
   */
  function createApi({ config, auth, request, put, workspace = () => ({}), wait = sleep }) {
    function url(path, query) {
      const scope = workspace() || {};
      const params = new URLSearchParams();
      Object.entries(Object.assign({}, query || {}, { teamId: scope.teamId, projectId: scope.projectId }))
        .forEach(([key, value]) => {
          if (value !== undefined && value !== null && value !== '') params.set(key, String(value));
        });
      const text = params.toString();
      return config.api + path + (text ? '?' + text : '');
    }

    async function call(method, path, { query, body, scoped = true } = {}) {
      const target = scoped ? url(path, query) : config.api + path;
      let token = await auth.accessToken();
      const init = () => ({
        method,
        headers: Object.assign({ Authorization: 'Bearer ' + token }, body ? { 'Content-Type': 'application/json' } : {}),
        body: body ? JSON.stringify(body) : undefined,
      });
      let reply = await request(target, init());
      if (reply.status === 401) {
        // The token may have ended early (revoked, clock skew): renew once and send again.
        token = await auth.accessToken({ force: true });
        reply = await request(target, init());
      }
      if (reply.status < 200 || reply.status >= 300) {
        const json = reply.json || {};
        const message = json.reason || json.message || json.error || 'Scenario answered HTTP ' + reply.status + '.';
        throw new ScenarioError(typeof message === 'string' ? message : JSON.stringify(message), reply.status === 401 ? 'SignedOut' : 'Scenario', reply.status);
      }
      return reply.json;
    }

    async function teams() {
      const json = await call('GET', '/teams', { scoped: false });
      return (json && json.teams) || [];
    }

    async function credits(teamId) {
      const json = await call('GET', '/teams/' + encodeURIComponent(teamId) + '/limits', { scoped: false });
      return { remaining: remainingCredits(json), plan: json && json.plan, periodEnd: json && json.period && json.period.end };
    }

    // The library shows pictures, videos, 3D models and sounds: not the JSON and text assets a job also keeps.
    function media(rows, kind) {
      return rows.filter((row) => {
        const rowKind = assetKind(row);
        return kind ? rowKind === kind : Object.prototype.hasOwnProperty.call(KIND_TYPES, rowKind);
      });
    }

    async function assets({ kind, pageToken, pageSize = 30 } = {}) {
      const query = { pageSize, paginationToken: pageToken, sortBy: 'createdAt', sortDirection: 'desc', types: KIND_TYPES[kind] };
      const json = await call('GET', '/assets', { query });
      return { assets: media((json && json.assets) || [], kind), next: (json && json.nextPaginationToken) || '' };
    }

    async function search({ query, kind, offset = 0, limit = 30 } = {}) {
      const body = { limit, offset };
      if (query) body.query = query;
      if (kind) body.filter = 'kind = ' + JSON.stringify(kind);
      else if (!query) body.filter = 'kind EXISTS';
      if (!query) body.sortBy = ['createdAt:desc'];
      const json = await call('POST', '/search/assets', { body });
      const hits = (json && json.hits) || [];
      return { assets: media(hits, kind), next: hits.length === limit ? offset + limit : 0 };
    }

    async function asset(id) {
      const json = await call('GET', '/assets/' + encodeURIComponent(id));
      if (!json || !json.asset) throw new ScenarioError('Scenario has no asset ' + id + '.', 'Scenario', 404);
      return json.asset;
    }

    /** Puts a file in the Scenario library; resolves with the new asset id. */
    async function upload({ name, data, contentType, kind }) {
      const bytes = data.byteLength !== undefined ? data.byteLength : data.size;
      const started = await call('POST', '/uploads', {
        body: { fileName: name, contentType, kind, fileSize: bytes, parts: 1 },
      });
      const ticket = (started && started.upload) || {};
      if (ticket.entityId) return ticket.entityId;
      const part = (ticket.parts || []).find((p) => Number(p.number) === 1) || (ticket.parts || [])[0];
      if (!ticket.id || !part || !part.url) throw new ScenarioError('Scenario did not return where to upload the file.');
      const sent = await put(part.url, { body: data, contentType });
      if (sent.status < 200 || sent.status >= 300) {
        throw new ScenarioError('The upload was refused (HTTP ' + sent.status + ').', 'Network', sent.status);
      }
      try {
        await call('POST', '/uploads/' + encodeURIComponent(ticket.id) + '/action', { body: { action: 'complete' } });
      } catch (error) {
        // A complete read before the upload is visible is refused harmlessly; the status read below decides.
        if (error.status !== 400 && error.status !== 404) throw error;
      }
      for (let attempt = 0; attempt < 60; attempt += 1) {
        const json = await call('GET', '/uploads/' + encodeURIComponent(ticket.id));
        const state = (json && json.upload) || {};
        if (state.entityId) return state.entityId;
        if (state.status === 'failed') {
          throw new ScenarioError('Scenario could not import the file: ' + (state.errorMessage || 'no reason given') + '.');
        }
        await wait(attempt < 10 ? 1000 : 3000);
      }
      throw new ScenarioError('Scenario is still processing the upload. It will appear in your library.', 'Pending');
    }

    return { call, teams, credits, assets, search, asset, upload };
  }

  return {
    ScenarioError,
    createAuth,
    createApi,
    remainingCredits,
    formatCredits,
    assetKind,
    assetTitle,
    thumbnailUrl,
    fileNameFor,
    contentTypeFor,
    jwtClaims,
    formBody,
    CARD_KINDS,
    KIND_TYPES,
  };
});
