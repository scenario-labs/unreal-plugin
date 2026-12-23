# Scenario for Unreal Engine: user guide

Scenario for Unreal Engine adds a Studio tab and a quick composer to the Unreal Editor that run Scenario's image, 3D, material, sky, audio and video models on your level. The Generate button shows the price before you click, and each result lands in the level as a native Unreal asset, in one undo step. You need Unreal Engine 5.6, 5.7, 5.8 or 5.9 on Windows, or 5.8 or 5.9 on macOS, and a Scenario account on a plan with API access.

<p class="cta"><a class="button" href="#install">Install</a> <a class="button-quiet" href="USER_GUIDE.md">Open the handbook</a> <a class="button-quiet" href="https://github.com/scenario-labs/unreal-plugin">Source on GitHub</a></p>

<figure class="shot">
<video src="media/outpost/hero.mp4" poster="media/outpost/hero.webp" autoplay muted loop playsinline preload="metadata" width="1600" height="1066" aria-label="A Mars outpost at dusk: a shuttle lifts off the landing pad as the camera pushes in"></video>
<figcaption>Outpost Seven, the level of <a href="#the-example-outpost-seven-in-eleven-steps">the example</a>: its concept painting set in motion with Kling V4 (<a href="#7-video-on-a-media-plate">step 7</a>). The 30 s film of the level is in <a href="#10-film-the-level">step 10</a>.</figcaption>
</figure>

## How it works

You give the Studio a sentence, the viewport or something from your level. It asks Scenario for the price, sends the request once when you click, and lands the result in the level.

<div class="flow" role="group" aria-label="How the Studio works: from your level, through Scenario models priced on the button, back into Unreal">
<div>
<h4>From your level</h4>
<ul>
<li>A prompt</li>
<li>The viewport, captured without gizmos</li>
<li>An image or a mesh from the Content Browser</li>
<li>The selected actors, as one GLB</li>
<li>A file from disk</li>
</ul>
</div>
<div class="arr" aria-hidden="true"></div>
<div class="mid">
<h4>Scenario models</h4>
<div class="acts"><span>Image</span><span>3D</span><span>Material</span><span>Sky</span><span>Audio</span><span>Video</span><span>Restyle</span><span>Workflows</span></div>
<div class="pbtn">Generate · 300 CU</div>
<span class="pnote">Priced on the button before you click.</span>
</div>
<div class="arr" aria-hidden="true"></div>
<div class="out">
<h4>Back in Unreal</h4>
<ul>
<li>A static or skeletal mesh at real size</li>
<li>A material on the selected actor</li>
<li>A sky sphere or an HDRI Backdrop</li>
<li>A Sound Wave in an Ambient Sound</li>
<li>An MP4 on a Media Plate</li>
<li>A texture, on an actor or a plane</li>
</ul>
</div>
<div class="foot"><span><b>Undo</b>Each placement is one Ctrl+Z.</span><span><b>Record</b>Each imported asset keeps its model, prompt, settings, price and job id.</span><span><b>Agents</b>Claude Code, Codex, Cursor or Claude Desktop do the same through the plugin's Scenario MCP server.</span></div>
</div>

### Four words

<dl class="terms">
<dt>The Studio</dt>
<dd>The Scenario tab, opened with the <b>Scenario</b> button in the level editor toolbar (Alt+Shift+S). Its pages: Create, Library, Jobs, Workflows, Agent and Settings.</dd>
<dt>A lane</dt>
<dd>What you make on the Create page: Image, 3D, Material, Sky, Audio, Video or Restyle. Each lane has recommended models and sets where its results land.</dd>
<dt>CU</dt>
<dd>Creative Units, Scenario's credits. Checking the price is free; the CU on the button are what the request costs, charged to your Scenario team.</dd>
<dt>Scenario MCP</dt>
<dd>How an AI agent uses Scenario's tools. The plugin runs a local Scenario MCP server inside the editor, so an agent can generate and place results in your level (<a href="#11-hand-it-to-an-agent">step 11</a>).</dd>
</dl>

### Where each lane lands

| Lane | What you get | Where it lands |
|---|---|---|
| Image | A texture, with a material for display | On the selected actor, or a plane in front of the camera |
| 3D | A static or skeletal mesh with PBR materials, at real size | At the viewport pivot, resting on the ground |
| Material | Tileable PBR maps in a material instance | On the selected actor's material slot |
| Sky | A 360 panorama, or HDR lighting | A sky sphere around the level, or an HDRI Backdrop |
| Audio | A Sound Wave | An Ambient Sound in front of the camera |
| Video | An MP4 with a File Media Source | A Media Plate in front of the camera |
| Restyle | An image made from the viewport | Like Image |

<div class="part"><span>The example</span><em>One level, from grey blocks to a game and a film</em></div>

## The example: Outpost Seven in eleven steps

The steps below follow one level, Outpost Seven: the grey blocks of Epic's Third Person template turned into a Mars outpost at dusk, then a game and a film. Each step is one lane or one kit tool, with its prompt and the price the Generate button showed at the settings named. Every picture is a real run in Unreal 5.8 with the plugin; the blocks and the mannequin are Epic's template.

<div class="steps">
<a href="#1-restyle-the-viewport"><img src="media/outpost/concept.webp" alt="" width="240" height="180" loading="lazy"><b>1</b>Restyle the viewport<span>Restyle</span></a>
<a href="#2-put-a-sky-around-the-level"><img src="media/outpost/sky-level.webp" alt="" width="240" height="180" loading="lazy"><b>2</b>Put a sky around the level<span>Sky</span></a>
<a href="#3-materials-on-the-floor-and-walls"><img src="media/outpost/level-materials.webp" alt="" width="240" height="180" loading="lazy"><b>3</b>Materials on the floor and walls<span>Material</span></a>
<a href="#4-a-3d-model-from-a-prompt"><img src="media/outpost/habitat.webp" alt="" width="240" height="180" loading="lazy"><b>4</b>A 3D model from a prompt<span>3D</span></a>
<a href="#5-a-3d-model-from-a-picture"><img src="media/outpost/rover.webp" alt="" width="240" height="180" loading="lazy"><b>5</b>A 3D model from a picture<span>Image, 3D</span></a>
<a href="#6-props-around-the-level"><img src="media/outpost/props.webp" alt="" width="240" height="180" loading="lazy"><b>6</b>Props around the level<span>3D</span></a>
<a href="#7-video-on-a-media-plate"><img src="media/outpost/radar.webp" alt="" width="240" height="180" loading="lazy"><b>7</b>Video on a Media Plate<span>Video</span></a>
<a href="#8-sound-and-music"><img src="media/outpost/panel-audio.webp" alt="" width="240" height="180" loading="lazy"><b>8</b>Sound and music<span>Audio</span></a>
<a href="#9-turn-the-level-into-a-game"><img src="media/outpost/game.webp" alt="" width="240" height="180" loading="lazy"><b>9</b>Turn the level into a game<span>Kit</span></a>
<a href="#10-film-the-level"><img src="media/outpost/film.webp" alt="" width="240" height="180" loading="lazy"><b>10</b>Film the level<span>Kit</span></a>
<a href="#11-hand-it-to-an-agent"><img src="media/outpost/panel-agent.webp" alt="" width="240" height="180" loading="lazy"><b>11</b>Hand it to an agent<span>Scenario MCP</span></a>
</div>

## 1. Restyle the viewport

The **Restyle** lane captures the level viewport, without gizmos, and sends it as the reference image: a quick way from a blockout to a concept.

<div class="pair">
<figure><a href="media/outpost/panel-restyle.webp"><img src="media/outpost/panel-restyle.webp" alt="The Restyle lane: GPT Image 2.5 Flare, the prompt, the captured viewport as reference image and Generate at 13.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/blockout.webp"><img src="media/outpost/blockout.webp" alt="The Third Person template level: a grey platform with ramps, walls and green pillars" width="958" height="860" loading="lazy"></a><figcaption>The level viewport; the capture leaves out the editor's icons.</figcaption></figure>
</div>

> Turn this blockout into a Mars research outpost at dusk: the round platform becomes a landing pad, the ramps become rust-red rock, the walls become canyon cliffs, the green blocks become white habitat modules and fuel tanks, dusty air, a small blue sun low on the horizon, painted concept art

<figure class="shot"><a href="media/outpost/concept.webp"><img src="media/outpost/concept.webp" alt="A painted Mars outpost at dusk: a landing pad on the platform, rock ramps, white tanks and habitat modules, a small blue sun" width="1200" height="1085" loading="lazy"></a><figcaption>GPT Image 2.5 Flare, 13.75 CU, ready in about 40 seconds. The next steps build this picture in the level.</figcaption></figure>

## 2. Put a sky around the level

The **Sky** lane makes 360 skies (2:1 panoramas) and HDR lighting. **Import and place** puts a panorama on a sky sphere around the level, 1 km away.

<div class="pair">
<figure><a href="media/outpost/panel-sky.webp"><img src="media/outpost/panel-sky.webp" alt="The Sky lane: 360 sky, Scenario Skybox GPT, the prompt, 3840 by 1920, High, Generate at 45.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/sky-level.webp"><img src="media/outpost/sky-level.webp" alt="The grey template level under a dusk sky with red canyon cliffs" width="958" height="860" loading="lazy"></a><figcaption>Scenario Skybox GPT at 3840 × 1920, quality High: 45.75 CU.</figcaption></figure>
</div>

> Mars at dusk seen from a canyon floor: layered rust-red cliffs and mesas all around the horizon, a small blue sun setting low between two mesas, butterscotch sky turning pale blue around the sun, thin dust haze, no buildings

## 3. Materials on the floor and walls

The **Material** lane makes tileable PBR maps and wires them into a material instance. Select an actor, then **Import and place** sets the material on its slot.

<div class="pair">
<figure><a href="media/outpost/panel-material.webp"><img src="media/outpost/panel-material.webp" alt="The Material lane: PATINA Material, the regolith prompt, 2048 by 2048, five maps, Generate at 62.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/level-materials.webp"><img src="media/outpost/level-materials.webp" alt="The level with red regolith on the floor, sandstone on the walls and ramps, and painted hull panels on the pillars" width="1280" height="720" loading="lazy"></a><figcaption>Regolith on the floor, sandstone on the walls and ramps, hull panels on the green blocks.</figcaption></figure>
</div>

> Red Martian regolith ground: fine rust-colored dust with small scattered dark basalt pebbles and soft wind ripples

PATINA Material at 2048 × 2048 with base color, normal, roughness, metallic and height maps: 62.75 CU. Two more at 1024 × 1024, 16.75 CU each: "layered rust-red Martian sandstone rock face" for the walls and ramps, and "off-white painted metal hull panels of a Mars base" for the green blocks. Those blocks are scaled many times, so the materials are world-aligned to keep the texture from stretching, as the kit's `dress_template` does.

## 4. A 3D model from a prompt

The **3D** lane has three modes: from text, from an image, and from a mesh of the level. **Change** on the model card opens the model picker (Ctrl+M): every Scenario model, filtered by type, with the lane's recommended models first. **Unreal-ready**, on by default, asks for real-world scale and a pivot at the base.

<div class="pair">
<figure><a href="media/outpost/panel-3d.webp"><img src="media/outpost/panel-3d.webp" alt="The 3D lane with Claude Opus 5.5 3D: the habitat prompt, Effort High, Unreal-ready on, a 250,000 triangle budget, Generate at 300 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/panel-picker.webp"><img src="media/outpost/panel-picker.webp" alt="The model picker filtered to 3D, searched for Opus: Scenario Opus Rigging and Claude Opus 5.5 3D, with its description and price" width="900" height="622" loading="lazy"></a><figcaption>The picker, searched for "Opus".</figcaption></figure>
</div>

> A Mars surface habitat module: a white cylindrical pressurized hab lying on four landing struts, a round airlock door with a short ramp, dust-streaked panels with orange accent stripes, a small antenna on the roof.

<figure class="shot"><a href="media/outpost/habitat.webp"><img src="media/outpost/habitat.webp" alt="The habitat in the level: a white cylinder on four struts with orange stripes, portholes, a round airlock door and a ramp" width="1280" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D at Effort High, 300 CU: 7.15 m long, in 17 parts with their own materials, placed whole.</figcaption></figure>

### Which model

The same prompt with the lane's three recommended models, beside Claude Opus 5.5 3D, each rendered in the habitat's place at the same length.

<div class="grid">
<figure><a href="media/outpost/hab-rodin.webp"><img src="media/outpost/hab-rodin.webp" alt="Rodin Gen-2.5's habitat: a cylinder open at one end on three legs" width="960" height="720" loading="lazy"></a><figcaption>Rodin Gen-2.5, 60 CU</figcaption></figure>
<figure><a href="media/outpost/hab-meshy.webp"><img src="media/outpost/hab-meshy.webp" alt="Meshy 7.1's habitat: a white cylinder marked HAB-01 with an airlock, a ramp and four struts" width="960" height="720" loading="lazy"></a><figcaption>Meshy 7.1, 120 CU</figcaption></figure>
<figure><a href="media/outpost/hab-tripo.webp"><img src="media/outpost/hab-tripo.webp" alt="Tripo P2's habitat: a round pod on short legs" width="960" height="720" loading="lazy"></a><figcaption>Tripo P2, 240 CU</figcaption></figure>
<figure><a href="media/outpost/hab-opus.webp"><img src="media/outpost/hab-opus.webp" alt="Claude Opus 5.5 3D's habitat: a white cylinder with stripes, portholes, an airlock and a ramp" width="960" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D, 300 CU</figcaption></figure>
</div>

Meshy's became the outpost's second module.

## 5. A 3D model from a picture

The **Image** lane makes concept art, textures and decals. On a result, **...** then **Send to** starts the next request from it: make 3D, make a material, animate, edit, upscale or remove the background.

<div class="pair">
<figure><a href="media/outpost/panel-result-menu.webp"><img src="media/outpost/panel-result-menu.webp" alt="A result's menu: Import only, Send to, Reuse settings, Details, Hide from list" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/rover-concept.webp"><img src="media/outpost/rover-concept.webp" alt="A six-wheeled rover with dusty white panels, orange stripes, folded solar wings and a camera mast, on a grey background" width="1200" height="800" loading="lazy"></a><figcaption>GPT Image 2.5 Flare, 12.75 CU, on a plain background for 3D.</figcaption></figure>
</div>

> A six-wheeled Mars exploration rover: white body panels dusted rust-orange, orange accent stripes, folded solar wings, a camera mast, rocker-bogie suspension, three-quarter view, plain light grey background

From the picture, with three image-to-3D models:

<div class="grid grid-3">
<figure><a href="media/outpost/rover-tripo.webp"><img src="media/outpost/rover-tripo.webp" alt="Tripo 3.1's rover, seen from the side" width="960" height="720" loading="lazy"></a><figcaption>Tripo 3.1, 45 CU</figcaption></figure>
<figure><a href="media/outpost/rover-hunyuan.webp"><img src="media/outpost/rover-hunyuan.webp" alt="Hunyuan 3D 3.1 Pro's rover, seen from the front" width="960" height="720" loading="lazy"></a><figcaption>Hunyuan 3D 3.1 Pro, 120 CU</figcaption></figure>
<figure><a href="media/outpost/rover-opus.webp"><img src="media/outpost/rover-opus.webp" alt="Claude Opus 5.5 3D's rover, seen from the side" width="960" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D, 400 CU</figcaption></figure>
</div>

<figure class="shot"><a href="media/outpost/rover.webp"><img src="media/outpost/rover.webp" alt="The rover by the landing pad: six wheels on rocker-bogie arms, a camera mast, dusty panels, solar arrays behind" width="1280" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D's rover, in 15 parts, with the solar arrays of step 6 behind it.</figcaption></figure>

## 6. Props around the level

Meshy 7.1 from text, 120 CU each: a solar panel array, a communications mast, a stack of supply crates and an oxygen canister. Each mesh lands with simple collision, Nanite on and its PBR material; **Unreal-ready** keeps them at real size.

<figure class="shot"><a href="media/outpost/props.webp"><img src="media/outpost/props.webp" alt="The outpost from a corner: the communications mast with its dish in front, the landing pad, solar arrays, the rover and the second module" width="1280" height="720" loading="lazy"></a><figcaption>The mast, two solar arrays, crates, the rover and the second module around the landing pad.</figcaption></figure>

## 7. Video on a Media Plate

The **Video** lane makes clips as MP4 with a File Media Source and shows them on a Media Plate. A start frame turns a picture into a shot.

<div class="pair">
<figure><a href="media/outpost/panel-video.webp"><img src="media/outpost/panel-video.webp" alt="The Video lane: P-Video 2 Pro, the radar prompt, a start and an end frame, 5 seconds, 768p, Generate at 35 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><video src="media/outpost/radar.mp4" poster="media/outpost/radar.webp" autoplay muted loop playsinline preload="none" width="960" height="548" aria-label="A green radar sweep on a dark screen"></video><figcaption>P-Video 2 Pro, 5 s at 768p, 35 CU: a radar screen on a Media Plate by the habitat.</figcaption></figure>
</div>

> A glowing green radar sweep on a dark control-room screen: a rotating beam, blips appearing and fading, a faint range grid, flat screen view, seamless loop

The clip at the top of the page is the concept from step 1, widened with GPT Image 2.5 Flare (14.75 CU) and set in motion by Kling V4 from it as the start frame: 10 s at 1080p, 470 CU.

## 8. Sound and music

The **Audio** lane makes sound effects and music as Sound Waves, placed as an Ambient Sound.

<div class="pair">
<figure><a href="media/outpost/panel-audio.webp"><img src="media/outpost/panel-audio.webp" alt="The Audio lane: Sonilo V1.1 SFX, the wind prompt, 20 seconds, Generate at 8 CU" width="580" height="905" loading="lazy"></a></figure>
<div class="sounds">
<p><strong>Wind</strong>: Sonilo V1.1 SFX, 20 s, 8 CU. "Thin Martian wind over rocks, a soft hiss of blowing dust and a low distant rumble, steady ambience, seamless loop."</p>
<audio controls preload="none" src="media/outpost/wind.m4a"></audio>
<p><strong>Score</strong>: ElevenLabs Music v2.5, 30 CU. "Slow ambient synth score for a lonely outpost on Mars at dusk: wide warm pads, a distant pulsing bass, soft metallic chimes."</p>
<audio controls preload="none" src="media/outpost/music.m4a"></audio>
<p><strong>Pickup</strong>: Sonilo V1.1 SFX, 2 s, 1 CU. "Short bright electronic pickup chime, two rising notes with a soft shimmer."</p>
<audio controls preload="none" src="media/outpost/chime.m4a"></audio>
</div>
</div>

## 9. Turn the level into a game

The kit turns Scenario results into something to play or watch. Agents call it through the Scenario MCP server ([step 11](#11-hand-it-to-an-agent)); scripts call the same actions. `make_game` spread seven glowing oxygen canisters (the prop from step 6) over free floor, put the goal at the habitat's airlock, and added a timer, the score, the pickup chime and a HUD. The game actors also work in a packaged build.

```json
{"title": "Last Light at Outpost Seven",
 "pickups": {"mesh": "<the oxygen canister>", "count": 7, "sound": "<the pickup chime>", "name": "oxygen canisters"},
 "goal": {"at_m": [-3.0, 9.0]},
 "music": "<the score>",
 "objective": "Bring the oxygen canisters back to the habitat airlock before sunset"}
```

<figure class="shot"><a href="media/outpost/game.webp"><img src="media/outpost/game.webp" alt="Play in the editor: the HUD reads Last Light at Outpost Seven, 0 of 7 oxygen canisters, a 3:16 timer, over the mannequin on the landing pad" width="956" height="515" loading="lazy"></a><figcaption><code>play_level</code> starts Play in the editor.</figcaption></figure>

## 10. Film the level

`make_film` built a Level Sequence of five shots around the habitat (aerial, orbit, walk, orbit, aerial) with cuts, fades and the score; `render_film` rendered it with Movie Render Queue at 1080p, high quality. With ffmpeg installed, `render_film` also encodes the MP4 with its music; without it, it leaves the image sequence.

<figure class="shot">
<video src="media/outpost/film.mp4" poster="media/outpost/film.webp" controls playsinline preload="none" width="1920" height="1080" aria-label="Outpost Seven, a 30 second film of the level"></video>
<figcaption>Outpost Seven, 30 s, rendered in Unreal with Movie Render Queue. The cameras come from <code>make_film</code>, the score from ElevenLabs Music v2.5.</figcaption>
</figure>

## 11. Hand it to an agent

The **Agent** page connects Claude Code, Codex, Cursor or Claude Desktop to the plugin's local Scenario MCP server in one click. An agent can read the level, price and run models, and land the results; it spends Creative Units only with a price quote it asked for first, and every spend shows a notification. Changing the project, which the kit needs, is a permission you turn on.

<p><a href="media/outpost/panel-agent.webp"><img src="media/outpost/panel-agent.webp" alt="The Agent page: the server switch, Set up buttons for Claude Code, Codex, Cursor and Claude Desktop, permissions and activity" width="340" height="530" loading="lazy"></a></p>

Setup, permissions and the tools: [Scenario MCP guide](MCP_GUIDE.md).

<div class="part"><span>Reference</span><em>Install, the Studio, prices, jobs, files</em></div>

## Install

<!-- install-steps -->

### Update

Close Unreal Engine, replace `<Project>/Plugins/Scenario` with the zip of the new version for your Unreal version, and open the project. Your sign-in, jobs and settings stay.

### Sign in

Click the **Scenario** button and **Sign in with Scenario**: your browser opens on scenario.com, and nothing is typed into Unreal. **Sign in with a code** is for computers whose browser cannot reach the editor; **Use an API key instead** for shared accounts. You sign in once per computer, and the sign-in is kept in the macOS Keychain or the Windows Credential Manager. Then choose the **Team** and **Project** to generate in. More: [Sign in](USER_GUIDE.md#1-sign-in).

## The Studio, top to bottom

| Page | What it does |
|---|---|
| **Create** | Pick a lane and a model, fill the form, check the price, generate. The newest results appear below the form. |
| **Library** | Your Scenario project's assets, made in Unreal or anywhere else, to import for free; and the assets this Unreal project imported. |
| **Jobs** | Every request, its state and its price. Survives restarts. |
| **Workflows** | Your team's workflows and Scenario's featured ones, filled in Create. |
| **Agent** | The local Scenario MCP server: setup for each agent, permissions and the activity log. |
| **Settings** | Account, project, usage this month, where results go, how they import, spending. |

The header shows the project, the Creative Units spent today from this editor, and the agent server's state. The **quick composer** at the bottom of the viewport (Alt+Shift+Space) runs any lane without opening the Studio. More: [The Studio](USER_GUIDE.md#2-the-studio), [Keyboard shortcuts](USER_GUIDE.md#keyboard-shortcuts).

## Prices

- Checking the price is free: the plugin runs the request as a dry run while you edit, and the button shows the exact Creative Units.
- **Generate** sends the request once, at that price. A price older than two minutes is checked again, and the request goes only if the price has not changed.
- **Confirm above CU** in Settings asks before a generation that costs more than the amount you set.
- An agent spends only with a price quote it asked for, and every spend shows a notification; **Approve agent spend** makes each one wait for you.

## Jobs

Every request is written to the project's job list before it is sent, so nothing is lost when the editor closes: running jobs resume and stopped downloads continue on the next start. The plugin never sends a paid request twice by itself; when the connection dropped while sending, the job reads **Not confirmed** until you **Check** it. More: [Jobs and recovery](USER_GUIDE.md#6-jobs-and-recovery).

<div class="grid grid-2">
<figure><a href="media/outpost/panel-jobs.webp"><img src="media/outpost/panel-jobs.webp" alt="The Jobs page: each request with its model, prompt, state and price, and Show or Import and place" width="580" height="905" loading="lazy"></a><figcaption>Jobs</figcaption></figure>
<figure><a href="media/outpost/panel-library.webp"><img src="media/outpost/panel-library.webp" alt="The Library page: the project's images, 3D models and videos as thumbnails" width="580" height="905" loading="lazy"></a><figcaption>Library</figcaption></figure>
</div>

## Files and privacy

- Results go to `/Game/Scenario/<Kind>/<date>/` by default: Images, Meshes, Materials, Audio, Video, Environments, Renders. Imported packages are saved right after import; the level is not saved for you.
- Each imported asset keeps its model, prompt, settings, price and job id in editor-only metadata, stripped when the game is cooked: right-click it, **Scenario > Show generation**.
- Prompts and the files you choose as inputs go to Scenario. Only the kit's three gameplay actors ship in a packaged game, and they send nothing. More: [Privacy](PRIVACY.md).

## Troubleshooting

- **macOS says the plugin's libraries cannot be opened:** the zips are not signed yet. Run `xattr -dr com.apple.quarantine "<Project>/Plugins/Scenario"` in Terminal and open the project again.
- **"Modules are missing or built with a different engine version":** the zip is for another Unreal version; **Help > About Unreal Editor** shows yours.
- **No Scenario button:** enable **Edit > Plugins > Scenario** and restart; the Studio is also in **Window > Scenario Studio**.

More: [Troubleshooting](TROUBLESHOOTING.md).

## Known limits

- Downloads exist for Windows with Unreal 5.6, 5.7, 5.8 and 5.9, and for macOS with Unreal 5.8 and 5.9. On macOS with Unreal 5.6 or 5.7, the installer builds the plugin on your Mac. There is no Linux version.
- Restyle captures the active level viewport only.
- Kit worlds are flat ground with props; there is no landscape sculpting.

## The handbook

The full manual, page by page: [Open the handbook](USER_GUIDE.md), then the [quick start](QUICK_START.md), the [Scenario MCP guide](MCP_GUIDE.md) and [troubleshooting](TROUBLESHOOTING.md).
