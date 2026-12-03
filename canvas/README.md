# Scenario for Unreal Canvas

`scenario.canvas/` is a Scenario extension for Unreal Canvas, the canvas Epic
ships with Unreal Engine 5.9. It needs Unreal Canvas 0.24.0 or later. It
lives here until it gets a repository of its own; see
[ARCHITECTURE.md](ARCHITECTURE.md) for what it does and why it is built this
way.

What it adds:

- **Scenario models in the Model menu.** Fourteen models, under
  *Extension: Scenario* in the toolshelf and in every generator card:
  - images, with reference pictures: GPT Image 2.5 Flare and Sunburst,
    Gemini 3.1, Seedream 5.0 Pro, Scenario Skybox GPT;
  - video, with start and end frames: P-Video 2 Pro, Gemini Omni 1.1 Flash,
    Seedance 2.5;
  - 3D: Meshy 7.1 and Tripo P2 from text, Hunyuan 3D 3.1 Pro and Tripo 3.1
    from a picture;
  - audio: ElevenLabs Sound Effects 2 and Music 2.5.

  They run on the user's Scenario account. Unreal Canvas makes the calls,
  keeps the sign-in in the system's credential store and asks before a run
  spends.
- **A Scenario sign-in**: a *Scenario account* row in *Settings ▸ Model
  providers*, with *Sign in*. There is no API key to paste.
- **The Scenario panel** (left rail, and a button in the top bar):
  - the Scenario library, searchable by text and kind; *Add to canvas*
    brings assets in as cards;
  - *Send to Scenario* on a card's right-click menu, on a selection and in
    the Viewer;
  - the credits left, with a link to Scenario's plans;
  - the team and project the panel works in.
- **Tools for agents**: `search-library`, `add-to-canvas`,
  `send-to-scenario` and `credits`. They run in the panel, so the in-app
  assistant, Claude Code, Codex and MCP clients can reach the Scenario
  library. None of them spends credits.

## Try it

Unreal Canvas runs a draft (an extension in its drafts folder) without asking,
and loads it again on each save:

```sh
python3 tools/canvas.py build --out /tmp/canvas --bridge <draft>/panel/unrealcanvas-bridge.js
```

Copy `/tmp/canvas/scenario.canvas` into the drafts folder,
`%APPDATA%\com.epicgames.unrealcanvas\extensions-dev\` on Windows. Then:

1. Restart Unreal Canvas, since a sign-in loads when the app starts.
2. In *Settings ▸ Model providers*, press *Sign in* on *Scenario account*.
3. Open the Scenario panel from the left rail and sign in there too: a panel
   cannot use the app's sign-in.

`--bridge` is the app's `unrealcanvas-bridge.js`, which every page of an
extension loads. Unreal Canvas puts a copy in each new draft: *Settings ▸
Extensions ▸ Create your own extension*, then the folder button on the
draft's row. This repository does not ship that file.

`--zip` also writes `scenario.canvas-<version>.zip`. Anyone can install it
with *Settings ▸ Extensions ▸ Install ▾ ▸ From a package file or code*.

To try it against another Scenario environment, pass `--env FILE.json`. The
file holds `{"api", "issuer", "clientId", "app", "hosts": [...]}`, or the
matching flags. Keep such files outside the repository.

## Check it

```sh
python3 tools/canvas.py check      # the rules Unreal Canvas loads an extension by
python3 tools/canvas.py models     # after changing schemas/services: rewrites panel/models.json
node --test "tools/tests/*.test.js"                     # the panel's sign-in, API calls and rules
python3 -m unittest tools/tests/test_canvas.py          # the checks and the build
```

CI runs the last two in its `tools` and `site` jobs.

## Layout

| Path | What |
| --- | --- |
| `scenario.canvas/extension.json` | The manifest: capabilities with their reasons, outbound hosts, panel, commands, menus, agent tools |
| `scenario.canvas/schemas/auth/account.json` | The Scenario sign-in (OAuth authorization code with PKCE, public client, port 38919) |
| `scenario.canvas/schemas/providers/scenario.json` | The provider the models list under |
| `scenario.canvas/schemas/media/upload.json` | How a card's input reaches Scenario: an upload, whose asset id goes in the request |
| `scenario.canvas/schemas/media-out/*.json` | How a result becomes a file: the job's asset id, looked up on the API, then its signed URL downloaded |
| `scenario.canvas/schemas/services/*.json` | One file per model: `POST /generate/custom/{model}`, then the job polled until it ends |
| `scenario.canvas/panel/` | The panel: `index.html`, `app.js` (page, commands, tools), `scenario.js` (sign-in and API, no page code), `config.js` (production endpoints), `models.json` (generated) |
| `scenario.canvas/skills/`, `help/` | A skill and a help page the assistant can look up |
