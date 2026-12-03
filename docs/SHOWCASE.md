# Scenario for Unreal Engine: from a blockout to an outpost

Scenario for Unreal Engine brings every Scenario model into the Unreal Editor: images, video, 3D, materials, audio and skies. The Generate button shows the price before you click, and each result lands in your level as a native Unreal asset. This page follows one level, Outpost Seven, from the grey blocks of Epic's Third Person template to a Mars outpost you can walk, play and film. Every concept, model, material, sky, sound and clip in it was generated with Scenario from inside Unreal 5.8; the blocks and the mannequin are Epic's template.

<figure class="shot">
<video src="media/outpost/hero.mp4" poster="media/outpost/hero.webp" autoplay muted loop playsinline preload="metadata" width="1600" height="1066" aria-label="A Mars outpost at dusk: a shuttle lifts off the landing pad as the camera pushes in"></video>
<figcaption>The concept painting from step 1, widened with GPT Image 2.5 Flare and set in motion with Kling V4 (10 s, 1080p).</figcaption>
</figure>

## Outpost Seven

<figure class="shot">
<video src="media/outpost/film.mp4" poster="media/outpost/film.webp" controls playsinline preload="none" width="1920" height="1080" aria-label="Outpost Seven, a 30 second film of the level"></video>
<figcaption>Outpost Seven, 30 s. Rendered in Unreal with Movie Render Queue from the level built below. The cameras come from the kit's <code>make_film</code>, the score from ElevenLabs Music v2.5.</figcaption>
</figure>

Each step below gives its prompt, its model and the price the Generate button showed, in Creative Units (CU) at the settings named.

| Step | Lane | Model | CU |
|---|---|---|---|
| [1. A concept from the blockout](#1-a-concept-from-the-blockout) | Restyle | GPT Image 2.5 Flare | 13.75 |
| [2. A sky](#2-a-sky) | Sky | Scenario Skybox GPT | 45.75 |
| [3. Ground and walls](#3-ground-and-walls) | Material | PATINA Material | 62.75, then 16.75 each |
| [4. The habitat](#4-the-habitat) | 3D, from text | Claude Opus 5.5 3D | 300 |
| [5. A rover from a picture](#5-a-rover-from-a-picture) | Image, then 3D | GPT Image 2.5 Flare, Claude Opus 5.5 3D | 12.75, 400 |
| [6. Props](#6-props) | 3D, from text | Meshy 7.1 | 120 each |
| [7. A screen](#7-a-screen) | Video | P-Video 2 Pro | 35 |
| [8. Sound](#8-sound) | Audio | Sonilo V1.1, ElevenLabs Music v2.5 | 8, 30, 1 |
| [9. A game](#9-a-game) | Kit | `make_game` | free |
| [10. The film](#10-the-film) | Kit | `make_film`, `render_film` | free |

## 1. A concept from the blockout

The level starts as the Third Person template: grey blocks, ramps and green pillars. The **Restyle** lane captures the level viewport, without gizmos, and sends it as the reference image.

<div class="pair">
<figure><a href="media/outpost/panel-restyle.webp"><img src="media/outpost/panel-restyle.webp" alt="The Restyle lane: GPT Image 2.5 Flare, the prompt, the captured viewport as reference image and Generate at 13.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/blockout.webp"><img src="media/outpost/blockout.webp" alt="The Third Person template level: a grey platform with ramps, walls and green pillars" width="958" height="860" loading="lazy"></a><figcaption>The level viewport; the capture leaves out the editor's icons.</figcaption></figure>
</div>

> Turn this blockout into a Mars research outpost at dusk: the round platform becomes a landing pad, the ramps become rust-red rock, the walls become canyon cliffs, the green blocks become white habitat modules and fuel tanks, dusty air, a small blue sun low on the horizon, painted concept art

<figure class="shot"><a href="media/outpost/concept.webp"><img src="media/outpost/concept.webp" alt="A painted Mars outpost at dusk: a landing pad on the platform, rock ramps, white tanks and habitat modules, a small blue sun" width="1200" height="1085" loading="lazy"></a><figcaption>GPT Image 2.5 Flare, 13.75 CU, ready in about 40 seconds. The rest of the page builds this picture in the level.</figcaption></figure>

## 2. A sky

The **Sky** lane makes 360 skies (2:1 panoramas) and HDR lighting. Scenario Skybox GPT at 3840 × 1920, quality High: 45.75 CU. **Import and place** puts it on a sky sphere around the level.

<div class="pair">
<figure><a href="media/outpost/panel-sky.webp"><img src="media/outpost/panel-sky.webp" alt="The Sky lane: 360 sky, Scenario Skybox GPT, the prompt, 3840 by 1920, High, Generate at 45.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/sky-level.webp"><img src="media/outpost/sky-level.webp" alt="The grey template level under a dusk sky with red canyon cliffs" width="958" height="860" loading="lazy"></a><figcaption>The template's blocks under the new sky.</figcaption></figure>
</div>

> Mars at dusk seen from a canyon floor: layered rust-red cliffs and mesas all around the horizon, a small blue sun setting low between two mesas, butterscotch sky turning pale blue around the sun, thin dust haze, no buildings

## 3. Ground and walls

The **Material** lane makes tileable PBR maps and wires them into a material instance. With the floor selected, **Import and place** sets it on the floor's material slot. PATINA Material at 2048 × 2048 with base color, normal, roughness, metallic and height maps: 62.75 CU.

<div class="pair">
<figure><a href="media/outpost/panel-material.webp"><img src="media/outpost/panel-material.webp" alt="The Material lane: PATINA Material, the regolith prompt, 2048 by 2048, five maps, Generate at 62.75 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/level-materials.webp"><img src="media/outpost/level-materials.webp" alt="The level with red regolith on the floor, sandstone on the walls and ramps, and painted hull panels on the pillars" width="1280" height="720" loading="lazy"></a><figcaption>Regolith on the floor, sandstone on the walls and ramps, hull panels on the green blocks.</figcaption></figure>
</div>

> Red Martian regolith ground: fine rust-colored dust with small scattered dark basalt pebbles and soft wind ripples

Two more at 1024 × 1024, 16.75 CU each: "layered rust-red Martian sandstone rock face" for the walls and ramps, and "off-white painted metal hull panels of a Mars base" for the green blocks. Those blocks are scaled many times, so the materials are world-aligned to keep the texture from stretching, as the kit's `dress_template` does.

## 4. The habitat

The **3D** lane has three modes: from text, from an image, and from a mesh of the level. **Change** on the model card opens the model picker (Ctrl+M): every Scenario model, filtered by type, with the lane's recommended models first.

<div class="pair">
<figure><a href="media/outpost/panel-3d.webp"><img src="media/outpost/panel-3d.webp" alt="The 3D lane with Claude Opus 5.5 3D: the habitat prompt, Effort High, Unreal-ready on, a 250,000 triangle budget, Generate at 300 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/panel-picker.webp"><img src="media/outpost/panel-picker.webp" alt="The model picker filtered to 3D, searched for Opus: Scenario Opus Rigging and Claude Opus 5.5 3D, with its description and price" width="900" height="622" loading="lazy"></a><figcaption>The picker, searched for "Opus".</figcaption></figure>
</div>

> A Mars surface habitat module: a white cylindrical pressurized hab lying on four landing struts, a round airlock door with a short ramp, dust-streaked panels with orange accent stripes, a small antenna on the roof.

**Unreal-ready**, on by default, adds real-world scale and a pivot at the base to the prompt. Claude Opus 5.5 3D at Effort High: 300 CU. The habitat came back 7.15 m long, in 17 parts with their own materials: hull, accent stripes, lamps, beacon, pistons, ramp grip.

<figure class="shot"><a href="media/outpost/habitat.webp"><img src="media/outpost/habitat.webp" alt="The habitat in the level: a white cylinder on four struts with orange stripes, portholes, a round airlock door and a ramp" width="1280" height="720" loading="lazy"></a><figcaption>Placed on the regolith, north of the landing pad.</figcaption></figure>

### Which model

The same prompt with the lane's three recommended models, beside Claude Opus 5.5 3D, each rendered in the habitat's place and scaled to the same length.

<div class="grid">
<figure><a href="media/outpost/hab-rodin.webp"><img src="media/outpost/hab-rodin.webp" alt="Rodin Gen-2.5's habitat: a cylinder open at one end on three legs" width="960" height="720" loading="lazy"></a><figcaption>Rodin Gen-2.5, 60 CU</figcaption></figure>
<figure><a href="media/outpost/hab-meshy.webp"><img src="media/outpost/hab-meshy.webp" alt="Meshy 7.1's habitat: a white cylinder marked HAB-01 with an airlock, a ramp and four struts" width="960" height="720" loading="lazy"></a><figcaption>Meshy 7.1, 120 CU</figcaption></figure>
<figure><a href="media/outpost/hab-tripo.webp"><img src="media/outpost/hab-tripo.webp" alt="Tripo P2's habitat: a round pod on short legs" width="960" height="720" loading="lazy"></a><figcaption>Tripo P2, 240 CU</figcaption></figure>
<figure><a href="media/outpost/hab-opus.webp"><img src="media/outpost/hab-opus.webp" alt="Claude Opus 5.5 3D's habitat: a white cylinder with stripes, portholes, an airlock and a ramp" width="960" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D, 300 CU</figcaption></figure>
</div>

Meshy's became the outpost's second module.

## 5. A rover from a picture

The **Image** lane makes concept art, textures and decals. GPT Image 2.5 Flare: 12.75 CU. On a result, **...** then **Send to** starts the next request from it: make 3D, make a material, animate, edit, upscale or remove the background.

<div class="pair">
<figure><a href="media/outpost/panel-result-menu.webp"><img src="media/outpost/panel-result-menu.webp" alt="A result's menu: Import only, Send to, Reuse settings, Details, Hide from list" width="580" height="905" loading="lazy"></a></figure>
<figure><a href="media/outpost/rover-concept.webp"><img src="media/outpost/rover-concept.webp" alt="A six-wheeled rover with dusty white panels, orange stripes, folded solar wings and a camera mast, on a grey background" width="1200" height="800" loading="lazy"></a><figcaption>The concept, on a plain background for 3D.</figcaption></figure>
</div>

> A six-wheeled Mars exploration rover: white body panels dusted rust-orange, orange accent stripes, folded solar wings, a camera mast, rocker-bogie suspension, three-quarter view, plain light grey background

From the picture, with three image-to-3D models:

<div class="grid grid-3">
<figure><a href="media/outpost/rover-tripo.webp"><img src="media/outpost/rover-tripo.webp" alt="Tripo 3.1's rover, seen from the side" width="960" height="720" loading="lazy"></a><figcaption>Tripo 3.1, 45 CU</figcaption></figure>
<figure><a href="media/outpost/rover-hunyuan.webp"><img src="media/outpost/rover-hunyuan.webp" alt="Hunyuan 3D 3.1 Pro's rover, seen from the front" width="960" height="720" loading="lazy"></a><figcaption>Hunyuan 3D 3.1 Pro, 120 CU</figcaption></figure>
<figure><a href="media/outpost/rover-opus.webp"><img src="media/outpost/rover-opus.webp" alt="Claude Opus 5.5 3D's rover, seen from the side" width="960" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D, 400 CU</figcaption></figure>
</div>

<figure class="shot"><a href="media/outpost/rover.webp"><img src="media/outpost/rover.webp" alt="The rover by the landing pad: six wheels on rocker-bogie arms, a camera mast, dusty panels, solar arrays behind" width="1280" height="720" loading="lazy"></a><figcaption>Claude Opus 5.5 3D's rover, in 15 parts, with the solar arrays of step 6 behind it.</figcaption></figure>

## 6. Props

Meshy 7.1 from text, 120 CU each: a solar panel array, a communications mast, a stack of supply crates and an oxygen canister. Each prompt ends with the Unreal-ready text, and each mesh lands at the viewport pivot with simple collision, Nanite on and its PBR material.

<figure class="shot"><a href="media/outpost/props.webp"><img src="media/outpost/props.webp" alt="The outpost from a corner: the communications mast with its dish in front, the landing pad, solar arrays, the rover and the second module" width="1280" height="720" loading="lazy"></a><figcaption>The mast, two solar arrays, crates, the rover and the second module around the landing pad.</figcaption></figure>

## 7. A screen

The **Video** lane makes clips as MP4 with a File Media Source and shows them on a Media Plate. P-Video 2 Pro, 5 s at 768p: 35 CU.

<div class="pair">
<figure><a href="media/outpost/panel-video.webp"><img src="media/outpost/panel-video.webp" alt="The Video lane: P-Video 2 Pro, the radar prompt, a start and an end frame, 5 seconds, 768p, Generate at 35 CU" width="580" height="905" loading="lazy"></a></figure>
<figure><video src="media/outpost/radar.mp4" poster="media/outpost/radar.webp" autoplay muted loop playsinline preload="none" width="960" height="548" aria-label="A green radar sweep on a dark screen"></video><figcaption>On a Media Plate by the habitat; the film shows it glowing green.</figcaption></figure>
</div>

> A glowing green radar sweep on a dark control-room screen: a rotating beam, blips appearing and fading, a faint range grid, flat screen view, seamless loop

## 8. Sound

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

## 9. A game

The kit turns Scenario results into something to play or watch. Agents call it through the plugin's local Scenario MCP server (see [With an agent](#12-with-an-agent)); scripts call the same actions. `make_game` spread seven glowing oxygen canisters (the prop from step 6) over free floor, put the goal at the habitat's airlock, and added a timer, the score, the pickup chime and a HUD. The game actors also work in a packaged build.

```json
{"title": "Last Light at Outpost Seven",
 "pickups": {"mesh": "<the oxygen canister>", "count": 7, "sound": "<the pickup chime>", "name": "oxygen canisters"},
 "goal": {"at_m": [-3.0, 9.0]},
 "music": "<the score>",
 "objective": "Bring the oxygen canisters back to the habitat airlock before sunset"}
```

<figure class="shot"><a href="media/outpost/game.webp"><img src="media/outpost/game.webp" alt="Play in the editor: the HUD reads Last Light at Outpost Seven, 0 of 7 oxygen canisters, a 3:16 timer, over the mannequin on the landing pad" width="956" height="515" loading="lazy"></a><figcaption><code>play_level</code> starts Play in the editor.</figcaption></figure>

## 10. The film

`make_film` built a Level Sequence of five shots around the habitat (aerial, orbit, walk, orbit, aerial) with cuts, fades and the score; `render_film` rendered it with Movie Render Queue at 1080p, high quality. With ffmpeg installed, `render_film` also encodes the MP4 with its music; without it, it leaves the image sequence. The film is at [the top of the page](#outpost-seven).

## 11. Every request, kept

Every request is written to the project's job list before it is sent, so a closed editor loses nothing. **Jobs** lists them by day, from you, a script or an agent, with state and price. **Library** shows everything in your Scenario project, made in Unreal or anywhere else; importing from it is free.

<div class="grid grid-2">
<figure><a href="media/outpost/panel-jobs.webp"><img src="media/outpost/panel-jobs.webp" alt="The Jobs page: each request with its model, prompt, state and price, and Show or Import and place" width="580" height="905" loading="lazy"></a><figcaption>Jobs</figcaption></figure>
<figure><a href="media/outpost/panel-library.webp"><img src="media/outpost/panel-library.webp" alt="The Library page: the project's images, 3D models and videos as thumbnails" width="580" height="905" loading="lazy"></a><figcaption>Library</figcaption></figure>
</div>

## 12. With an agent

The **Agent** page connects Claude Code, Codex, Cursor or Claude Desktop to the plugin's local Scenario MCP server in one click. An agent can read the level, price and run models, and land the results; it spends Creative Units only with a price quote it asked for first, and every spend shows a notification. Changing the project, which the kit needs, is a permission you turn on.

<div class="grid grid-2">
<figure><a href="media/outpost/panel-agent.webp"><img src="media/outpost/panel-agent.webp" alt="The Agent page: the server switch, Set up buttons for Claude Code, Codex, Cursor and Claude Desktop, permissions and activity" width="580" height="905" loading="lazy"></a><figcaption>Agent</figcaption></figure>
<figure><a href="media/outpost/panel-settings.webp"><img src="media/outpost/panel-settings.webp" alt="The Settings page: the account, the project's usage this month, where results go and how they import" width="580" height="905" loading="lazy"></a><figcaption>Settings</figcaption></figure>
</div>

## Read on

- [Handbook](USER_GUIDE.md): every page of the Studio, the lanes, jobs, imports, settings and limits.
- [Quick start](QUICK_START.md): install, sign in, a first result.
- [Scenario MCP guide](MCP_GUIDE.md): agents, the kit, scripts and the command line.
- [Troubleshooting](TROUBLESHOOTING.md).
