# Scenario for Unreal Canvas: design

This page covers what an Unreal Canvas extension can do (Unreal Canvas 0.24.0,
the version that ships with Unreal Engine 5.9), the shape of Scenario's
extension, and what is left to settle with Epic.

## What an extension can do

An extension is a folder with an `extension.json`. Most of it is data the app
reads. An installed extension runs nothing until the user allows it on its row
in *Settings ▸ Extensions*. That row lists, in plain words, every service the
extension asks for and why. A draft (the developer's own copy, in the drafts
folder) runs at once and reloads on each save.

| It can add | Where it shows | Scenario uses it for |
| --- | --- | --- |
| Models (`schemas/services`) and the provider, uploads and downloads they use | The Model menu of the toolshelf and of every generator card, under *Extension: \<name\>* | 14 Scenario models |
| A sign-in (`schemas/auth`, OAuth authorization code with PKCE, public client) | A row in *Settings ▸ Model providers* with *Sign in* | The Scenario account; no API key |
| Panels: sandboxed HTML pages | A button on a rail, the bottom dock, floating or full window | The Scenario panel |
| Commands in menus | Top bar, *Insert*, the empty canvas's and a card's right-click menus, the Viewer's toolbar | *Open Scenario*, *Send to Scenario*, *Add from Scenario library* |
| Tools for agents (Python, or answered by a panel) | Every agent: the in-app assistant, Claude Code or Codex through the app, MCP clients | Library search, add to canvas, send to Scenario, credits |
| Skills and help pages | The Toolbox, and the assistant's `search_help` | How to pick a Scenario model and use the library |
| Settings | A page of the extension's own in Settings | Not needed yet |
| Media tools, viewers, overlays, external editors | The Viewer and a card's *Edit ▸ Send to* | Later (see below) |
| Card types (code that runs in the app), file types, value types, run observers, import routes | Graphs, the Library, the Inspector | Later |
| Python workers with their own packages | A model that runs on the user's computer | Not for Scenario, whose models run in the cloud |
| Scripts, graphs, workspaces | The Toolbox; the *Insert* menu | Later: starter canvases ("asset pack", "turnaround") |

A panel is limited, and those limits drive the design:

- **Network.**
  - It reaches only the hosts the manifest lists, up to 8.
  - Its own `fetch` may send an `Authorization` header but is subject to CORS. The Scenario API answers a page with no origin.
  - Requests through the app (`unrealcanvas.net`) bypass CORS but refuse `Authorization` and `Cookie`.
  - Images must be package files, `blob:` or `data:` URLs.
- **Storage.**
  - It keeps state only in `unrealcanvas.storage`: 64 KB per value, 1 MB in all, plain JSON in the app's data folder.
  - There is no keychain access.
- **Model sign-in.** It cannot use the app's sign-in: the app keeps that one for the extension's models.
- **Spending.**
  - The app asks the user before a panel starts a run that spends.
  - A panel answering an agent's tool call can never start a spending run.
- **Browser.** It opens the browser only right after a click, and only on declared hosts.

How an extension reaches users:

- **Folder, package or share code**: copied by the user from a folder, a `.zip` or a team share code.
- **Git repository**: `extension.json` at the root, tags `v<version>`. *Install from a git repository* takes the newest tag, and *Check for updates* finds newer ones.
- **Catalog**: a team folder or an `https://` index. An `https://` catalog is built from release tags by a catalog repository. Epic's own catalog can mark a version `installByDefault`, which installs it at first start, but only for versions that run no code. Ours runs none: models, a sign-in, panels, commands, skills and help.
- **Included**: an `UnrealCanvasPlugins/<id>/` folder inside any enabled Unreal Engine plugin. Unreal Canvas loads it without asking for Allow. The Scenario plugin for Unreal can carry the extension this way.

## The Scenario extension

```
canvas/scenario.canvas/
  extension.json            manifest: capabilities, hosts, panel, commands, menus, agent tools
  schemas/auth/             the Scenario sign-in (the app's OAuth, kept in the OS keystore)
  schemas/providers/        "Scenario"
  schemas/media/            upload of a card's input to Scenario (/uploads, then the asset id)
  schemas/media-out/        download of a result (asset id -> /assets/{id} -> signed URL)
  schemas/services/         one model each: POST /generate/custom/{model}, then GET /jobs/{id}
  panel/                    the Scenario panel (sign-in, library, send, credits, models, tools)
  skills/, help/            for agents and the assistant
```

### Two sign-ins, one account

1. **Models** use the app's sign-in (`schemas/auth/account.json`).
   - It is OAuth with PKCE as a public client: no secret ships in the package.
   - The redirect is `http://127.0.0.1:38919/callback`. The Unreal plugin's client already allows that address in production; the development client allows it too.
   - Unreal Canvas keeps the tokens in the system's credential store, renews them, and sends them as `Authorization: Bearer`.
   - The Scenario API takes these tokens as it takes the Unreal plugin's. Without a team or project, it bills the user's current team and its default project.
2. **The panel** signs in on its own, with the OAuth device code flow.
   - It has no way to borrow the app's session, so it keeps its own in the extension's storage.
   - It is the same account and the same client. It needs one more click in the browser, and Clerk remembers the browser session.

When Epic lets a panel make requests with its extension's own sign-in, the
panel drops its device flow. That is the first question for Epic below.

### Models

The models are static JSON that the app runs. The transport is the one
Epic's built-in Scenario routes use, so it is proven against our API.

1. *Submit*: `POST /v1/generate/custom/{modelId}`, one output per request. The app fans the card's count out into requests.
2. *Poll*: `GET /v1/jobs/{jobId}` until `job.status` is `success`, or `failed`/`failure`/`canceled`. Progress comes from `job.progress`.
3. *Result*: `job.metadata.assetIds.0`, looked up on `/v1/assets/{id}` for its signed URL, then downloaded with no credential.
4. *Inputs*: reference pictures, start and end frames, and the source picture of image-to-3D. They are uploaded first through `/v1/uploads`, and their asset ids go in the request.

The 14 models come from the Unreal plugin's lanes, with the settings that
matter most per model. `tools/canvas.py` checks every rule the app applies to
an extension's schemas; the app's own `get_extension_status` reported 14
routes, 1 provider, 1 sign-in, 1 upload and 4 downloads loaded, none refused.

Epic's catalog reader for Scenario (*Browse models…*) belongs to Epic's
built-in Scenario provider. An extension may only bring a user-browsed
OpenAPI reader, which Scenario does not publish per model. Our curated list
is the extension's catalog for now.

### The panel

- **Library**:
  - the assets of the team and project picked in the ⋯ menu, newest first;
  - search (`/search/assets`) and kind filters;
  - thumbnails downloaded through the app.
- **Add to canvas**: downloads the files and imports them into the app's library, which places them on the canvas as cards in one undo step.
- **Send to Scenario**:
  - available from a card's right-click menu, a selection, the Viewer's toolbar, or the panel;
  - reads the card's result (`unrealcanvas.canvas.file`) and uploads it.
- **Credits**: computed from `/v1/teams/{id}/limits`, the way billing counts them. Pressing the number opens Scenario's plans page.
- **Agent tools**: `search-library`, `add-to-canvas`, `send-to-scenario` and `credits` answer from the panel, even hidden. None of them spends.

`scenario.js` holds the sign-in, the API calls and the rules, with the app's
services injected, so Node tests them without a browser.

### Distribution

| Step | How |
| --- | --- |
| Now | This folder; `tools/canvas.py build --zip` makes a package anyone installs from a file |
| With the UE plugin | Copy the package to `Plugins/Scenario/UnrealCanvasPlugins/scenario.canvas/`: every editor with the Scenario plugin gets it, with no Allow step |
| Own repository | Move this folder to the root of a `scenario-labs` repository, tag `v0.1.0`; users install it from git, and updates follow tags |
| First launch | Epic lists it in its catalog with `installByDefault`, or bundles it, as Duncan described: picking Scenario as a provider installs it |

## Open questions for Epic

1. Can a panel make requests with its own extension's sign-in? For example, `unrealcanvas.net.fetch({ auth: "<profile id>" })`. That would remove the panel's device-code sign-in and its token in plain JSON.
2. How does the first-launch provider choice install an extension: Epic's catalog with `installByDefault`, or bundling? What do they need from us: a repository and a tag?
3. May we ship `unrealcanvas-bridge.js` in our MIT repository? It has no license header, so this repository does not include it (`tools/canvas.py build --bridge` copies it in).
4. Could Epic's built-in Scenario provider offer our sign-in next to the API key? Its 40 routes and its catalog reader would then work without a key.
5. Who reviews an extension for Epic's catalog, and what do they need?

## Later

- An extension catalog of every Scenario model, once Epic lets an extension's provider use its own reader, or Scenario serves an OpenAPI document per model.
- Scenario workflows as cards (a card type that runs a workflow and shows its steps).
- Scenario's edit models (background removal, upscale, relight) as media tools in the Viewer.
- A *Getting started* workspace with Scenario starter prompts.
- Free credits for Unreal users, tied to Epic's sign-in (a business decision first).
