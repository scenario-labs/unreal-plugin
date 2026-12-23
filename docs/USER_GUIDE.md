# Scenario for Unreal Engine: handbook

Version 0.3.2 <!-- x-release-please-version -->

Scenario for Unreal Engine brings every Scenario model into the Unreal Editor: images, video, 3D, materials, audio and skies. Each request is priced before you send it, and each result lands as a native Unreal asset, placed in your level in one undo step. Agents such as Claude Code, Codex or Cursor drive the same features through the plugin's local Scenario MCP server.

New here? [Download and install](https://unreal.scenario.com/#install) the plugin, then the [quick start](QUICK_START.md) takes two minutes.

The examples in this handbook come from one level, Outpost Seven: the Third Person template's grey blocks turned into a Mars outpost, a game and a film, every result made in the Studio. The [user guide](SHOWCASE.md#the-example-outpost-seven-in-eleven-steps) follows it step by step.

## 1. Sign in

Open the Studio with the **Scenario** button in the level editor toolbar (Alt+Shift+S), or **Window > Scenario Studio**.

| Option | When to use it |
|---|---|
| **Sign in with Scenario** | The usual way. Your browser opens on scenario.com; nothing is typed into Unreal. **Copy link** helps when your default browser uses another profile. |
| **Sign in with a code** | When the browser cannot reach this editor (remote desktop, locked-down machines). Enter the code shown in Unreal on the page that opens. |
| **Use an API key instead** | Shared accounts. **Check and save** tests the key with a free call. An API key belongs to one Scenario project. |

You sign in once per computer: every Unreal project and every open editor uses the same sign-in. It is kept in the macOS Keychain or the Windows Credential Manager, never in project files. **Settings** shows the account and has **Sign out**.

After signing in, choose the **Team** and **Project** to generate in, then **Use this project**. Unreal remembers the choice per Unreal project. **Settings** and the footer of **Jobs** show the Creative Units the project used this month, across all members and tools.

## 2. The Studio

The pages, in the order of the left rail:

| Page | What it does |
|---|---|
| **Create** | Pick a lane and a model, fill the form, check the price, generate. The newest results appear below the form. |
| **Library** | **On Scenario**: your Scenario project's assets, to import. **In this project**: the assets this Unreal project imported from Scenario. |
| **Jobs** | Every request, its state and its cost. Survives restarts. |
| **Workflows** | Run your team's ready workflows and Scenario's featured ones. |
| **Agent** | The local Scenario MCP server: setup for each agent, permissions and the activity log. |
| **Settings** | Account, team and project, usage this month, output, import and spending preferences, diagnostics. |

The header shows the project (click it to switch), a pill such as **12 CU today** with the Creative Units spent today from this editor (charged, or quoted until Scenario reports the charge; hidden while nothing was spent), a dot for the agent server that opens **Agent**, and the account menu.

The toolbar button's arrow menu has your account (it opens Settings), one entry per lane, your recent jobs, and **More**: **Quick Composer**, **Agent** and **Settings** (Editor Preferences).

### Keyboard shortcuts

On macOS, Ctrl is Cmd.

| Shortcut | Action |
|---|---|
| Alt+Shift+S | Open the Studio |
| Alt+Shift+Space | Show or hide the quick composer |
| Ctrl+Enter | Generate (sends the priced request) |
| Ctrl+M | Open the model picker |
| Ctrl+I | Import and place the newest result |

## 3. Create

<p><img src="media/outpost/panel-3d.webp" alt="The Create page on the 3D lane: Claude Opus 5.5 3D, the habitat prompt, Effort High, Unreal-ready on, a 250,000 triangle budget, the newest results and Generate at 300 CU" width="340"></p>

The Create page as Outpost Seven's habitat was made: the 3D lane, Claude Opus 5.5 3D, the prompt, Unreal-ready on, and the price on **Generate**.

1. **Lane.** Image, 3D, Material, Sky, Audio, Video or Restyle, and **Workflow** for workflows (see Workflows). Each lane has picks: recommended models that work well in Unreal.
2. **Model.** **Change** lists the lane's recommended models and **Browse all models...**, which opens the model picker (Ctrl+M) with every Scenario model and your team's trained models. In the picker, filter by type and category, search, pin favorites to the top of the list, and turn on **Show older models** when you need one that Scenario has replaced.
   <p><img src="media/outpost/panel-picker.webp" alt="The model picker filtered to 3D and searched for Opus: Scenario Opus Rigging and Claude Opus 5.5 3D with its description and price" width="560"></p>

   A trained model (a LoRA or a composition) runs on its base model: the picker and the model card say so ("LoRA via FLUX.1 Dev"). Settings show its **LoRA weight**, starting at its own, and its **Trigger words**, added before your prompt unless you turn them off. A trained model whose type no base model takes is dimmed in the picker, with the reason.
3. **Prompt and settings.** The form is built from the model's own settings. Optional inputs are marked **Optional**. Settings that change the price say **Changes the price**. **N more settings** shows the rest. **Examples** fills the prompt with a starter prompt for the lane.
4. **References.** Models that take images, meshes, audio or video show an **Inputs** section. Drop assets or files on an input, or click it:
   - **Capture the viewport** renders the active level viewport, without gizmos.
   - **Selected actors** exports the selected actors to one GLB.
   - **Use the Content Browser selection** uses the selected assets. Assets that came from Scenario are reused without an upload.
   - **Choose a file...** uploads a file from disk to your Scenario project.
5. **Price.** The **Generate** button shows the price of the current settings. The plugin checks it for free while you edit. If the price is older than two minutes, the next click checks it again and sends only if it has not changed.
6. **Generate.** The request goes to Scenario once. The job card follows it to the end.

**Improve prompt** (Prompt Spark, next to the prompt) writes three better prompts for the chosen model. Once the prompt has three words, the plugin checks its price for free and the button shows it; a click runs it. **Use** on a proposal replaces your prompt.

**Unreal-ready** (3D lane) adds constraints to the prompt: real-world scale, pivot at the base, clean topology, a single object.

The folder button above **Generate** shows where results go; click it to choose another Content Browser folder. **Use the default folder** goes back to the project setting.

## 4. Lanes

| Lane | Modes | What you get | Where it lands |
|---|---|---|---|
| Image | | Texture, plus a material for display | On the selected actor's material, or a plane in front of the camera |
| Video | | MP4 with a File Media Source | A Media Plate in front of the camera (needs the Media Plate plugin) |
| 3D | Text, Image, Mesh | Static or skeletal mesh with PBR materials, imported through Interchange | At the viewport pivot, or at the original actor's pivot for an edit |
| Material | | Tileable PBR maps wired into a material instance | On the selected actor's material slot |
| Audio | | Sound Wave | An Ambient Sound in front of the camera |
| Sky | 360 sky, HDRI lighting | 360 sky (2:1 panorama) | A sky sphere, or an HDRI Backdrop for `.hdr` results (needs the HDRI Backdrop plugin) |
| Restyle | | Restyled image of the active viewport | Like Image |

### In Outpost Seven

Each lane once, on the same level; the full story with every prompt is in the [user guide](SHOWCASE.md#the-example-outpost-seven-in-eleven-steps).

| Lane | Result | Model, settings and price |
|---|---|---|
| Restyle | <img src="media/outpost/concept.webp" alt="The template's grey blocks restyled into a painted Mars outpost at dusk" width="240"> | GPT Image 2.5 Flare, the viewport captured as the reference: 13.75 CU |
| Sky | <img src="media/outpost/sky-level.webp" alt="The template level under a dusk sky with red canyon cliffs" width="240"> | Scenario Skybox GPT, 3840 × 1920, High: 45.75 CU, on a sky sphere |
| Material | <img src="media/outpost/level-materials.webp" alt="Regolith on the floor, sandstone on the walls and ramps, hull panels on the pillars" width="240"> | PATINA Material, 2048 × 2048, five maps: 62.75 CU, on the selected floor |
| 3D, from text | <img src="media/outpost/habitat.webp" alt="A white habitat on struts with orange stripes, portholes, an airlock and a ramp" width="240"> | Claude Opus 5.5 3D, Effort High, Unreal-ready: 300 CU, 7.15 m long, in 17 parts |
| Image | <img src="media/outpost/rover-concept.webp" alt="A six-wheeled rover concept on a grey background" width="240"> | GPT Image 2.5 Flare: 12.75 CU, a plain background for 3D |
| 3D, from an image | <img src="media/outpost/rover.webp" alt="The rover by the landing pad" width="240"> | Claude Opus 5.5 3D from the rover picture: 400 CU |
| Video | <img src="media/outpost/radar.webp" alt="A green radar sweep on a dark screen" width="240"> | P-Video 2 Pro, 5 s at 768p: 35 CU, on a Media Plate |
| Audio | [wind](media/outpost/wind.m4a), [score](media/outpost/music.m4a), [pickup](media/outpost/chime.m4a) | Sonilo V1.1 SFX, 20 s: 8 CU; ElevenLabs Music v2.5: 30 CU; Sonilo, 2 s: 1 CU |

### Which model

The same habitat prompt with the 3D lane's three recommended models and Claude Opus 5.5 3D, each rendered in the same place at the same length. More in the [user guide](SHOWCASE.md#which-model).

| Rodin Gen-2.5, 60 CU | Meshy 7.1, 120 CU | Tripo P2, 240 CU | Claude Opus 5.5 3D, 300 CU |
|---|---|---|---|
| <img src="media/outpost/hab-rodin.webp" alt="Rodin's habitat: a cylinder open at one end" width="170"> | <img src="media/outpost/hab-meshy.webp" alt="Meshy's habitat: a cylinder marked HAB-01 with an airlock and a ramp" width="170"> | <img src="media/outpost/hab-tripo.webp" alt="Tripo's habitat: a round pod on short legs" width="170"> | <img src="media/outpost/hab-opus.webp" alt="Claude Opus 5.5 3D's habitat with stripes, portholes, an airlock and a ramp" width="170"> |

Notes:

- Texture roles are set on import: sRGB is off for normal, roughness, metallic and height maps.
- Some material models return a map named smoothness. PATINA's holds roughness values, so the import uses it as roughness. For a model whose map is real smoothness, turn **Invert smoothness** on in Project Settings: the import then keeps the smoothness texture and adds an inverted copy (roughness = 1 - smoothness, name ending in `_R`) that the material instance uses.
- The PBR parent material matches the project's renderer: `M_Scenario_PBR` (legacy graph) when Substrate is off, `M_Scenario_PBR_Substrate` (a Substrate slab) when it is on. The import notice and the result's checks name the one used.
- Meshes are imported with the plugin's own settings, whatever the last import dialog said: 1 unit = 1 cm, simple collision, Nanite per Project Settings, no generated lightmap UVs (Lumen does not use them), materials and textures imported. A mesh with a translucent material slot is left without Nanite. The result's checks give one line per rule.
- Videos need Unreal's Media Plate plugin and `.hdr` skies its HDRI Backdrop plugin to be placed. Without it the asset is imported but not placed: enable the plugin in **Edit > Plugins**, restart, then use **Place again** in the job's **...** menu.

### Next steps on a result

**Send to**, in a finished job's **...** menu or in the Library, starts a new request from its result. Nothing is sent until you press **Generate**.

<p><img src="media/outpost/panel-result-menu.webp" alt="A result's menu in the Studio: Import only, Send to, Reuse settings, Details, Hide from list" width="300"></p>

- Images: **Edit the image**, **Make 3D**, **Make a material**, **Animate**, **Upscale**, **Remove background**.
- 3D: **Edit the mesh**, **Rig**, **Retexture**, **Remesh**.
- Video: **Upscale**.

## 5. Quick composer

A bar at the bottom of the level viewport for fast requests without the Studio: lane (Image, 3D, Material, Sky, Audio, Video, Restyle), model, prompt, and the priced **Generate** button. **Open in Studio** opens the full form in the Studio. Show or hide it with Alt+Shift+Space or the toolbar menu.

## 6. Jobs and recovery

<p><img src="media/outpost/panel-jobs.webp" alt="The Jobs page during Outpost Seven: each request with its model, prompt, state and price, and Show or Import and place" width="340"></p>

Every request is written to the project's job list (`Saved/Scenario/`) before it is sent, so nothing is lost when the editor closes. On the next start, running jobs resume and partial downloads continue where they stopped.

**Jobs** lists every request, newest first under day headers. The chips **All**, **Running**, **Ready** and **Needs attention** filter the list (**Needs attention** shows while a job failed, was blocked, is not confirmed or stopped downloading), and the type menu keeps one kind of result. The footer shows the Creative Units the project used this month, across all members and tools. Each job has its main action on the row and the others in its **...** menu.

| State | Meaning | What you can do |
|---|---|---|
| Sending, Queued, Generating | On its way or running on Scenario | **Cancel** (Scenario decides whether Creative Units are refunded) |
| Downloading | Files are being fetched | Wait; a stopped download resumes |
| Download stopped | The download stopped before the end | **Resume download** |
| Ready | Downloaded, not imported | **Import and place**, or **Import only** (Content Browser only) |
| Imported | In the project | **Show**, **Place again**, **Send to**, **Delete imported assets** |
| Failed | Scenario or the plugin reported an error | Read the message; **Details** shows ids and errors, **Copy** copies them for support |
| Blocked | Scenario's moderation refused it | Change the prompt or the reference |
| Not confirmed | The connection dropped while sending: Scenario may or may not have received it | **Check**, then **Mark as not sent** only if it is not there |

The plugin never sends a paid request twice by itself. While a request is not confirmed, an identical request is blocked: this prevents paying twice for one result. **Check** (or **Check now** at the top of Jobs) looks for it in Scenario's recent jobs and links it when there is exactly one match. **Mark as not sent** is your call, after you have checked.

**Resume download** on a stopped download, or **Download again** in the menu, fetches a fresh link and resumes partial files. **Reuse settings** fills the Create form with the job's model and settings.

Results made elsewhere, or lost locally, come back through **Library > On Scenario**: find the asset and click **Import**. It becomes a recovered job in Jobs, downloads and imports with its provenance, free.

## 7. Imported assets

- **Folders.** `/Game/Scenario/<Kind>/<date>/` by default: Images, Meshes, Materials, Audio, Video, Environments, Renders. Change the root and the date folders in Project Settings.
- **Undo.** Each placement is one undo step. Imported asset files are new files and stay when you undo a placement.
- **Models in parts.** A 3D result in parts (Claude Opus 5.5 3D keeps moving parts apart) lands whole: one actor per part, all attached to the first, so moving it moves the model.
- **Saving.** Imported asset packages are saved right after import (a project setting). The level is not saved for you.
- **Provenance.** Each imported asset keeps its Scenario asset id, job id, model, prompt, settings, price, date and workspace in editor-only metadata. It is committed with the asset and stripped when the game is cooked. Right-click the asset, **Scenario > Show generation** to read it. A project setting leaves the prompt out.
- **Find them.** The Content Browser filter **Scenario > Generated by Scenario** shows every asset the plugin imported. Actors the plugin placed carry the tag `Scenario`.
- **Remove them.** **Delete imported assets** in a job's menu deletes what that job imported, after Unreal checks that nothing references it.

### Import checks

After a 3D import, the plugin checks the mesh: size in centimeters, triangle count, bones and morph targets, material slots. Agents receive these checks with the result, so they can fix a mesh far larger than expected before placing more.

## 8. Context menus

| Where | Entry | Does |
|---|---|---|
| Content Browser folder | **Generate into this folder** | Opens Create with the folder as the destination |
| Asset | **Scenario > Next** | The same next steps as **Send to** on a job |
| Asset | **Scenario > Use as reference** | Adds the asset to the current Create form |
| Asset | **Scenario > Show generation** | Model, prompt, cost and date of an asset made with Scenario |
| Actor | **Scenario > Generate material for this** | Opens the Material lane; **Import and place** applies the result to the actor |
| Actor | **Scenario > Retexture or edit (3D)** | Exports the selection to GLB and opens the 3D lane on **Mesh** with it |
| Actor | **Scenario > Restyle this view** | Captures the viewport and opens the Restyle lane with it |

None of them sends anything to Scenario until you press **Generate**.

## 9. Workflows

**Workflows** lists your team's ready workflows (**Your team**) and Scenario's featured ones (**Featured**). Pick one to open it in Create, fill its inputs, check the price on the button, run it. Every step runs on Scenario; the outputs appear in Jobs like any generation. Build workflows on [scenario.com](https://app.scenario.com).

## 10. Library

<p><img src="media/outpost/panel-library.webp" alt="The Library page: Outpost Seven's images, 3D models and videos in the Scenario project, ready to import" width="340"></p>

- **On Scenario**: search your Scenario project's assets, made in Unreal or anywhere else, and filter them by type or **Not imported yet**. **Import** downloads an asset into Unreal with its provenance, free; the **...** menu also has **Import and place** and **Copy asset id**. **Send to > Use as reference in Create** adds it to the Create form without uploading it again.
- **In this project**: every asset in this Unreal project that was generated with Scenario, with **Show**, **Reuse settings** and **Send to**.

## 11. Agents

<p><img src="media/outpost/panel-agent.webp" alt="The Agent page: the local Scenario MCP server on, Set up for Claude Code, Codex, Cursor and Claude Desktop, permissions and activity" width="340"></p>

The plugin runs a local Scenario MCP server inside the editor, on `http://127.0.0.1:9877/mcp`. Agents use it to read the level, price and run Scenario models, and land results. The **Agent** page has the server's on and off switch, a **Set up** button for Claude Code, Codex, Cursor and Claude Desktop, the permission switches and an activity log.

By default an agent can read your level and spend Creative Units with a price quote it requested first, and every agent spend shows a notification. It cannot change your project or run Python until you allow it; until then its changes become proposals you approve or decline.

### One prompt to a world, a game or a film

With **Change this project** on (Agent page, **Permissions**), an agent can lay its Scenario results out for you. Ask it, for example, "make me a walkable misty mountain shrine at golden hour", "turn it into a game where I collect lanterns before sunset", or "make a 20-second film of it with music". The agent generates the assets (you see each price first in its notifications), then uses the kit tools:

- **Walkable world**: a new level under `/Game/Scenario/Worlds` with light for the time of day, the Scenario sky and ground, a landmark, props laid out with a clear path, ambient sound and the project's third-person game mode. Press **Play** to walk it.
- **Game**: pickups to collect, a goal, a timer, music and a HUD, on a kit world or on a copy of an Epic template level dressed with Scenario materials, meshes, sky and music. The game actors (Scenario Pickup, Goal and Game Rules) also work in a packaged build.
- **Film**: a Level Sequence with camera moves, cuts, fades and Scenario music, rendered with Movie Render Queue to `Saved/Scenario/Films`, and encoded to MP4 when ffmpeg is installed.

The kit saves the levels it creates and never saves your other levels. Films need the Sequencer Scripting and Movie Render Queue plugins.

In Outpost Seven, `make_game` turned the dressed level into "Last Light at Outpost Seven": seven oxygen canisters to collect, the habitat's airlock as the goal, a timer, the Scenario score and a HUD. `make_film` and `render_film` made [its 30 s film](SHOWCASE.md).

| The game | The film |
|---|---|
| <img src="media/outpost/game.webp" alt="Play in the editor: the HUD reads Last Light at Outpost Seven, 0 of 7 oxygen canisters, and a timer" width="300"> | [<img src="media/outpost/film.webp" alt="A frame of the film: the habitat under the canyon at dusk" width="300">](SHOWCASE.md) |

Setup, tools and examples: [Scenario MCP guide](MCP_GUIDE.md). Python, Blueprints and the command line use the same features: see [Scripts and the command line](MCP_GUIDE.md#9-scripts-and-the-command-line).

## 12. Settings

<p><img src="media/outpost/panel-settings.webp" alt="The Settings page: the account, the project's usage this month, output and import options" width="340"></p>

The Studio's **Settings** page edits the most used ones under **Output**, **Import**, **Spending** and **Viewport and privacy**; **All settings** there opens Project Settings.

**Project Settings > Plugins > Scenario** (shared with the team, saved in `Config/DefaultEditor.ini`):

| Setting | Default | Effect |
|---|---|---|
| Output root | `/Game/Scenario` | Content folder for everything Scenario imports. Shared parent materials go in its `_Shared` folder |
| Date folders | On | A folder per day under each kind folder |
| Omit prompt from assets | Off | Keeps the prompt out of the provenance stored in imported assets |
| Mesh collision | Mesh shape | Collision for imported static meshes. Mesh shape lets the player walk through gates, arches and doors; Simple box is cheaper but closes them |
| Nanite | On | Builds imported static meshes as Nanite when every material slot is opaque or masked |
| Invert smoothness | Off | When on, material results with a smoothness map get an inverted roughness copy; off uses the map as roughness (PATINA labels roughness maps as smoothness) |
| Max texture size | 0 (source size) | Largest size for imported textures; panoramas keep their size |
| Save imported assets | On | Saves new asset packages right after import |
| Allowed models, Blocked models | Empty | Limit the models this project can use |

**Editor Preferences > Plugins > Scenario** (yours only):

| Setting | Default | Effect |
|---|---|---|
| Confirm above CU | 0 (never asks) | Asks before a generation that costs more than this |
| Auto import | Off | Imports results as soon as they are downloaded |
| Show composer | Off | Shows the quick composer in the level viewport |
| Agent server | On | Starts the local Scenario MCP server with the editor |
| Agent port | 9877 | First port tried; the next nine are tried when it is taken |
| Agent token | On | Agents must send the bearer token |
| Allow agent changes | Off | Agents may import, place and save; off, their changes become proposals |
| Allow agent Python | Off | Agents may run Unreal Python (needs the setting above) |
| Approve agent spend | Off | Each paid agent call waits for your approval in the editor |
| Telemetry | Off | Anonymous usage statistics; nothing is sent yet, even when on |

## 13. Privacy

Prompts and the files you choose as inputs go to Scenario. Only the three gameplay actors ship in a packaged game, and they send nothing. Details: [Privacy](PRIVACY.md).

## 14. Limits

- Downloads exist for Windows with Unreal 5.6, 5.7, 5.8 and 5.9, and for macOS with Unreal 5.8 and 5.9. On macOS with Unreal 5.6 or 5.7, the installer builds the plugin on your Mac; that combination is not tested yet. There is no Linux version.
- The Restyle lane captures the active level viewport only. Films made by the kit use cameras and Movie Render Queue.
- Audio from the Studio is placed as an Ambient Sound; the kit's films put it in a Level Sequence.
- Kit worlds are flat ground with props; there is no landscape sculpting.
- Prompt Spark proposals and uploaded references are kept for the editor session only.

Problems: [Troubleshooting](TROUBLESHOOTING.md).
