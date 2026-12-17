# Scenario in Unreal Canvas

Unreal Canvas, the creative space that comes with Unreal Engine 5.9, has Scenario built in. Sign in with your Scenario account and every Scenario model is on your canvas: concept art, props and characters in 3D, rigs and motion, surfaces, skies, video and sound, ready to go into your Unreal project with one click.

<p class="cta"><a class="button" href="#install-unreal-canvas">Get started</a> <a class="button-quiet" href="#signal-pass">See how Signal Pass was made</a></p>

<figure class="shot">
<video src="media/canvas/film.mp4" poster="media/canvas/film.webp" controls preload="metadata" playsinline width="1280" height="720" aria-label="Scenario in Unreal Canvas: the Signal Pass film, from a grey blockout to a lit snowbound relay station at dusk where a courier robot walks to the antenna tower"></video>
<figcaption>Signal Pass: a snowbound relay station on a mountain pass at dusk, made with Scenario inside Unreal Canvas and built in Unreal Engine 5.9.</figcaption>
</figure>

## Install Unreal Canvas

Unreal Canvas is an experimental plugin of Unreal Engine 5.9 and later, on Windows, macOS (Apple silicon) and Linux. Epic's [Getting Started with Unreal Canvas](https://dev.epicgames.com/documentation/unreal-engine/getting-started-with-unreal-canvas-in-unreal-engine) lists its requirements and covers the setup in full.

1. In the Unreal Editor, open **Edit ▸ Plugins**, search for **Unreal Canvas Bridge**, turn it on and restart the editor.
2. Open **Tools ▸ Unreal Canvas** and press **Install Unreal Canvas**.
3. When the editor offers a newer Unreal Canvas, choose **Download and update**.

## Add Scenario

Scenario signs you in with your Scenario account (OAuth): no API key to create, copy or paste. **It needs Unreal Canvas 1.3.0 or later.**

1. Press **Add provider** in the prompt bar, or open **Settings** (the gear, top right) **▸ Providers ▸ Add provider**, and pick **Scenario**: image, video, audio, 3D and text.
2. Keep **Scenario account** and press **Sign in**. Your browser opens Scenario's sign-in page; approve, and Scenario's models are on your canvas.

<div class="grid grid-3">
<figure><a href="media/canvas/add-provider.webp"><img src="media/canvas/add-provider.webp" alt="Unreal Canvas's Choose a model provider dialog: fal.ai, Google AI (Gemini), Luma Agents, Scenario for image, video, audio, 3D and text, TopView and World Labs, then ComfyUI on your own server" width="520" height="720" loading="lazy"></a><figcaption>Add provider: pick Scenario.</figcaption></figure>
<figure><a href="media/canvas/sign-in.webp"><img src="media/canvas/sign-in.webp" alt="Connect Scenario, with the Scenario account connection: Sign in with your Scenario account opens Scenario's sign-in page in your browser, no API key needed" width="520" height="720" loading="lazy"></a><figcaption>Sign in with your Scenario account.</figcaption></figure>
<figure><a href="media/canvas/connected.webp"><img src="media/canvas/connected.webp" alt="Scenario is connected: signed in to Scenario, its image, video, audio, 3D and text models are available for use" width="520" height="720" loading="lazy"></a><figcaption>Connected: Scenario's models are ready.</figcaption></figure>
</div>

## Use Scenario in Unreal Canvas

### Every Scenario model

Pick an output in the prompt bar (image, video, audio, mesh and more) and its **Model** menu lists Scenario's models for it: GPT Image, Gemini, FLUX, Seedance, Kling, Runway, Tripo, Meshy, Rodin, Hy3D, ElevenLabs and many more, all through your Scenario account.

<figure class="shot"><a href="media/canvas/models.webp"><img src="media/canvas/models.webp" alt="Four Model menus of Unreal Canvas's prompt bar, for image, video, mesh and audio models, every model from Scenario: GPT Image, Gemini, FLUX, Seedance, Kling, Runway, Tripo, Meshy, Rodin, Hy3D, ElevenLabs and more" width="1395" height="532" loading="lazy"></a><figcaption>The Model menu for images, video, 3D and audio: every model comes from Scenario.</figcaption></figure>

**Browse models…**, under the gear of a **Model** menu, opens Scenario's whole catalog for that output: search, press **Add**, and the model is in the menu.

<figure class="shot"><a href="media/canvas/browse-models.webp"><img src="media/canvas/browse-models.webp" alt="The Browse image generation models dialog, from Scenario: GPT Image 2, Gemini 3.1, Gemini 3.0 Pro, Seedream 4.5, Seedream 5.0 Pro and Gemini 3.1 Lite, each with Add or Remove" width="720" height="640" loading="lazy"></a><figcaption>Browse models, from Scenario's live catalog.</figcaption></figure>

### Your team and project

In **Library** (left rail), set the location to **Scenario**. The **Project** menu lists your Scenario teams and their projects: pick one, and new Scenario runs go to that project. The Library shows its images, videos, 3D models and sounds, newest first; drag one onto the canvas to use it.

<figure class="shot"><a href="media/canvas/project-picker.webp"><img src="media/canvas/project-picker.webp" alt="Unreal Canvas's Library set to Scenario, its Project menu open on My Team and My Studio with My Project picked, the Signal Pass videos below and the Signal Pass canvas beside it" width="1100" height="748" loading="lazy"></a><figcaption>Library ▸ Scenario, with the Project menu.</figcaption></figure>

### Connect your editor

With your project open in Unreal Engine 5.9, the **Connect** menu in Unreal Canvas's top bar finds the running editor: pick it, and renders, imports and the viewport go to your project.

<figure class="shot"><a href="media/canvas/connect.webp"><img src="media/canvas/connect.webp" alt="Unreal Canvas with the Signal Pass concept on the canvas and the Connect menu open: the SignalPass editor is running and connected, and every Unreal card works" width="1920" height="1080" loading="lazy"></a><figcaption>The Connect menu, with the Signal Pass project's editor picked.</figcaption></figure>

## Signal Pass

One scene, made with Scenario inside Unreal Canvas and built in Unreal Engine 5.9: a snowbound relay station on a mountain pass at dusk, an aurora over the ridge, a red tracked snowcat, and a courier robot walking the last stretch to the antenna tower. Each step below uses a Scenario model, and **Import to Content Browser** brings a result from the canvas into your project.

<figure class="shot"><a href="media/canvas/payoff.webp"><img src="media/canvas/payoff.webp" alt="Signal Pass rendered in Unreal Engine: the orange and white courier robot mid-stride in the snow in front of the lit relay station, the snowcat, fuel drums, dishes and the red antenna tower under an aurora" width="1600" height="900" loading="lazy"></a><figcaption>The finished shot, rendered in Unreal Engine 5.9 with Lumen and Nanite.</figcaption></figure>

### Start from your scene

Block the level out in grey and run **Viewport Render** from Unreal Canvas's toolshelf: the level's view comes back as a deck of passes. Give the render to **GPT Image 2.6 Flare** with a prompt, and the concept keeps your layout and your camera.

<figure class="shot"><a href="media/canvas/viewport-render.webp"><img src="media/canvas/viewport-render.webp" alt="Unreal Canvas with a Viewport Render card of the grey Signal Pass level: the beauty render, depth, segmentation and edge passes" width="1600" height="900" loading="lazy"></a><figcaption>Viewport Render of the grey level, with its passes.</figcaption></figure>

<figure class="shot"><a href="media/canvas/concept-from-viewport.webp"><img src="media/canvas/concept-from-viewport.webp" alt="Concept art of the relay station at dusk under an aurora, with the antenna tower, the snowcat and the courier robot walking toward the camera, its footprints in the snow" width="1672" height="941" loading="lazy"></a><figcaption>The concept, painted from the viewport render of the grey level.</figcaption></figure>

The same way, two pictures set the hero and the vehicle, each on a plain background, ready to turn into 3D.

<div class="grid grid-2">
<figure><a href="media/canvas/courier.webp"><img src="media/canvas/courier.webp" alt="The courier robot: a compact bipedal robot in snow-dusted orange and white armour with a cargo pod on its back, standing, on a plain grey background" width="800" height="1200" loading="lazy"></a><figcaption>The courier robot, GPT Image 2.6 Flare.</figcaption></figure>
<figure><a href="media/canvas/snowcat.webp"><img src="media/canvas/snowcat.webp" alt="A red tracked snowcat with a front blade, on a plain grey background" width="1200" height="800" loading="lazy"></a><figcaption>The snowcat, GPT Image 2.6 Flare.</figcaption></figure>
</div>

### From a picture to a prop

Select a picture's card, set the output to **Mesh**, pick a model and generate. Run the same picture on several of Scenario's image-to-3D models, **Tripo H3.5**, **Meshy 7.5** and **Hy3D 3.6 Pro**, and compare them side by side on the canvas.

<figure class="shot"><a href="media/canvas/three-meshes.webp"><img src="media/canvas/three-meshes.webp" alt="Unreal Canvas with the snowcat picture card and three mesh cards beside it, one each from Tripo H3.5, Meshy 7.5 and Hy3D 3.6 Pro, among the scene's material and sky cards" width="1600" height="900" loading="lazy"></a><figcaption>The snowcat on three models, side by side.</figcaption></figure>

Open a result in the viewer to orbit it, lit. Then **Export ▸ Import to Content Browser** asks for a folder and a name, and the model lands in your project: a Static Mesh with Nanite on, its color, normal and ORM textures, and a material instance.

<div class="grid grid-2">
<figure><a href="media/canvas/courier-viewer.webp"><img src="media/canvas/courier-viewer.webp" alt="Unreal Canvas's viewer showing the courier robot in 3D, made by Tripo H3.5 from the courier picture" width="1920" height="1080" loading="lazy"></a><figcaption>The Tripo H3.5 courier in the viewer.</figcaption></figure>
<figure><a href="media/canvas/import-dialog.webp"><img src="media/canvas/import-dialog.webp" alt="The Import to Content Browser dialog over the viewer: folder /Game/SignalPass/Meshes and the name SM_Courier_TripoH35" width="1920" height="1080" loading="lazy"></a><figcaption>Import to Content Browser, straight into the project.</figcaption></figure>
</div>

### Describe the surface

Switch the model to **PATINA Material** and describe a surface: it comes back as a seamless tile. Signal Pass got fresh, wind-rippled snow for its ground; weathered steel is another surface from the same model.

<div class="grid grid-2">
<figure><a href="media/canvas/patina-snow.webp"><img src="media/canvas/patina-snow.webp" alt="Fresh powder snow with wind ripples, tiled: the texture as returned and its base colour side by side" width="1600" height="900" loading="lazy"></a><figcaption>Snow, PATINA Material, tiled.</figcaption></figure>
<figure><a href="media/canvas/patina-steel.webp"><img src="media/canvas/patina-steel.webp" alt="Weathered red-painted corrugated steel with chipped paint, tiled: the texture as returned and its base colour side by side" width="1600" height="900" loading="lazy"></a><figcaption>Weathered steel, PATINA Material, tiled.</figcaption></figure>
</div>

<figure class="shot"><a href="media/canvas/snow-in-level.webp"><img src="media/canvas/snow-in-level.webp" alt="Close render in Unreal Engine of the snow at the foot of the relay station's steps, under the warm windows" width="1600" height="900" loading="lazy"></a><figcaption>The PATINA snow on the ground of the level, at the station steps.</figcaption></figure>

### A sky from one prompt

**Scenario Skybox GPT** takes a prompt, with the concept as a style reference, and returns a 360° panorama. Set as the level's sky, it relights the whole scene at dusk.

<div class="grid grid-2">
<figure><a href="media/canvas/sky-before.webp"><img src="media/canvas/sky-before.webp" alt="The Signal Pass level under a flat grey sky: the station, the snowcat, the courier and the antenna tower in neutral light" width="1280" height="720" loading="lazy"></a><figcaption>Before: a flat sky.</figcaption></figure>
<figure><a href="media/canvas/sky-after.webp"><img src="media/canvas/sky-after.webp" alt="The same view under the Scenario Skybox GPT panorama: a deep blue dusk sky, warm windows and cool snow" width="1280" height="720" loading="lazy"></a><figcaption>After: the Skybox GPT panorama as the sky.</figcaption></figure>
</div>

<figure class="shot"><a href="media/canvas/sky.webp"><img src="media/canvas/sky.webp" alt="A 360 degree panorama of a mountain pass at dusk under an aurora" width="1600" height="800" loading="lazy"></a><figcaption>The panorama, Scenario Skybox GPT.</figcaption></figure>

### Rig it, move it

One **Scenario Astra Rigging** job gives the Tripo H3.5 courier a skeleton, a walk and a run. It comes into Unreal as a Skeletal Mesh with its animations, and in Sequencer the courier walks up the pass, feet planted, leaving footprints in the snow. Motion models such as **Meshy Animation** add more moves to a character of up to 300,000 triangles.

<figure class="shot">
<video src="media/canvas/courier-walk.mp4" poster="media/canvas/courier-walk.webp" autoplay muted loop playsinline preload="metadata" width="1920" height="1080" aria-label="The courier robot walks away from the relay station across the snow, the camera leading it, footprints behind it"></video>
<figcaption>The walk, played in Sequencer.</figcaption>
</figure>

<div class="grid grid-2">
<figure><video src="media/canvas/courier-walk-side.mp4" autoplay muted loop playsinline preload="metadata" width="1920" height="1080" aria-label="Side tracking shot of the courier robot walking through the snow"></video><figcaption>The walk, from the side.</figcaption></figure>
<figure><video src="media/canvas/courier-run.mp4" autoplay muted loop playsinline preload="metadata" width="1920" height="1080" aria-label="Side tracking shot of the courier robot running through the snow"></video><figcaption>The run, from the same rig.</figcaption></figure>
</div>

### One blockout, every look

Render a camera move of the level, even in grey, and **Seedance 2.5** turns it into a finished shot in any look, following the same layout and the same motion.

<div class="grid grid-2">
<figure><a href="media/canvas/blockout.webp"><img src="media/canvas/blockout.webp" alt="The hero shot in clay: the courier, the station, the snowcat and the tower, all untextured grey" width="1600" height="900" loading="lazy"></a><figcaption>The blockout.</figcaption></figure>
<figure><a href="media/canvas/payoff.webp"><img src="media/canvas/payoff.webp" alt="The same frame finished in Unreal Engine, lit at dusk" width="1600" height="900" loading="lazy"></a><figcaption>The same frame, finished.</figcaption></figure>
</div>

<div class="grid grid-3">
<figure><video src="media/canvas/look-seedance-anime.mp4" autoplay muted loop playsinline preload="metadata" width="854" height="480" aria-label="The hero shot restyled as anime by Seedance 2.5"></video><figcaption>Anime.</figcaption></figure>
<figure><video src="media/canvas/look-seedance-stopmotion.mp4" autoplay muted loop playsinline preload="metadata" width="854" height="480" aria-label="The hero shot restyled as stop-motion by Seedance 2.5"></video><figcaption>Stop-motion.</figcaption></figure>
<figure><video src="media/canvas/look-seedance-1970s.mp4" autoplay muted loop playsinline preload="metadata" width="854" height="480" aria-label="The hero shot restyled as 1970s film by Seedance 2.5"></video><figcaption>1970s film.</figcaption></figure>
</div>

### Score it in place

**ElevenLabs Sound Effects v3** makes the sound right on the canvas: the wind on the pass, and the courier's servo steps.

<div class="sounds">
<p><strong>Wind over the pass</strong></p>
<audio controls preload="none" src="media/canvas/sound-wind.m4a"></audio>
<p><strong>Servo footsteps</strong></p>
<audio controls preload="none" src="media/canvas/sound-steps.m4a"></audio>
</div>

## Help

Questions, ideas or something to show us: [help.scenario.com](https://help.scenario.com).
