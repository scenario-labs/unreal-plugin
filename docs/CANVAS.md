# Scenario in Unreal Canvas

Unreal Canvas, the creative space that comes with Unreal Engine 5.9, has Scenario built in. Sign in with your Scenario account and every Scenario model is on your canvas: concept art, props and characters in 3D, rigs and motion, surfaces, skies, video and sound, ready to go into your Unreal project with one click.

<p class="cta"><a class="button" href="#sign-in">Sign in to Scenario</a> <a class="button-quiet" href="#signal-pass">See Signal Pass</a></p>

<figure class="shot"><a href="media/canvas/signal-pass.webp"><img src="media/canvas/signal-pass.webp" alt="Concept art of Signal Pass: a snowbound relay station on a mountain pass at dusk, warm windows, a lattice antenna tower with red beacons, a red tracked snowcat and a faint aurora over the ridge" width="1672" height="941"></a><figcaption>Signal Pass, the scene of this page, as it started: one concept image made in Unreal Canvas.</figcaption></figure>

## Sign in

1. In Unreal Canvas, open **Settings** (the gear, top right) **▸ Providers ▸ Add provider ▸ Scenario**.
2. Keep **Scenario account** and press **Sign in**. Your browser opens Scenario's sign-in page; approve, and you're in. No API key to paste.

The Scenario models that come with Unreal Canvas are ready at once. **Browse models…**, under the gear of any **Model** menu, opens Scenario's whole catalog for that kind of output: search, press **Add**, and the model is in the menu.

## Connect your editor

With your project open in Unreal Engine 5.9, the **Connect** menu in Unreal Canvas's top bar finds the running editor: pick it, and renders, imports and the viewport go to your project.

<figure class="shot"><a href="media/canvas/connect.webp"><img src="media/canvas/connect.webp" alt="Unreal Canvas with the Signal Pass concept on the canvas and the Connect menu open: the SignalPass editor is running and connected, and every Unreal card works" width="1920" height="1080" loading="lazy"></a><figcaption>The Connect menu, with the Signal Pass project's editor picked.</figcaption></figure>

## Signal Pass

One scene, made with Scenario inside Unreal Canvas and built in Unreal Engine 5.9: a snowbound relay station on a mountain pass at dusk, an aurora over the ridge, a red tracked snowcat, and a courier robot walking the last stretch up to the antenna tower. Each step below is a Scenario model run from Unreal Canvas, and each result went into the level with **Import to Content Browser**.

### Start from a concept

Type the scene in the prompt bar, pick **GPT Image 2.6 Flare** in the **Model** menu, and generate: the concept above came back in about twenty seconds, as a card on the canvas. The same way, two more pictures set the hero and the vehicle, each on a plain background, ready to turn into 3D.

<div class="grid grid-2">
<figure><a href="media/canvas/courier.webp"><img src="media/canvas/courier.webp" alt="The courier robot: a compact bipedal robot in snow-dusted orange and white armour with a cargo pod on its back, standing, on a plain grey background" width="800" height="1200" loading="lazy"></a><figcaption>The courier robot, GPT Image 2.6 Flare.</figcaption></figure>
<figure><a href="media/canvas/snowcat.webp"><img src="media/canvas/snowcat.webp" alt="A red tracked snowcat with a front blade, on a plain grey background" width="1200" height="800" loading="lazy"></a><figcaption>The snowcat, GPT Image 2.6 Flare.</figcaption></figure>
</div>

### From a picture to a prop

Select a picture's card, set the output to **Mesh**, pick a model and generate. The courier went through three of Scenario's newest image-to-3D models from the same picture: **Tripo H3.5**, **Meshy 7.5** and **Hy3D 3.6 Pro**, a few minutes each, side by side on the canvas. Open a result in the viewer to orbit it, lit.

<figure class="shot"><a href="media/canvas/courier-viewer.webp"><img src="media/canvas/courier-viewer.webp" alt="Unreal Canvas's viewer showing the courier robot in 3D, made by Tripo H3.5 from the courier picture, beside the canvas with the concept, the robot and the snowcat cards" width="1920" height="1080" loading="lazy"></a><figcaption>The Tripo H3.5 courier in the viewer.</figcaption></figure>

In the viewer, **Export ▸ Import to Content Browser** asks for a folder and a name, and the model lands in your project: a Static Mesh with Nanite on, its color, normal and ORM textures, and a material instance.

<figure class="shot"><a href="media/canvas/import-dialog.webp"><img src="media/canvas/import-dialog.webp" alt="The Import to Content Browser dialog over the viewer: folder /Game/SignalPass/Meshes and the name SM_Courier_TripoH35" width="1920" height="1080" loading="lazy"></a><figcaption>Import to Content Browser, straight into the Signal Pass project.</figcaption></figure>

### Describe the surface

Switch the model to **PATINA Material** and describe a surface: it comes back as a seamless tile. Signal Pass got trodden snow for the ground and weathered steel for the station and the tower.

<div class="grid grid-2">
<figure><a href="media/canvas/mat-snow.webp"><img src="media/canvas/mat-snow.webp" alt="A seamless tile of snow with footprints" width="640" height="640" loading="lazy"></a><figcaption>Snow, PATINA Material.</figcaption></figure>
<figure><a href="media/canvas/mat-steel.webp"><img src="media/canvas/mat-steel.webp" alt="A seamless tile of corrugated steel panels with rust streaks and a dusting of snow" width="640" height="640" loading="lazy"></a><figcaption>Weathered steel, PATINA Material.</figcaption></figure>
</div>

### A sky from one prompt

**Scenario Skybox GPT** takes a prompt, and the concept image as a style reference, and returns a 360° panorama. Imported into the level as the sky, it relights the whole scene at dusk.

<figure class="shot"><a href="media/canvas/sky.webp"><img src="media/canvas/sky.webp" alt="A 360 degree panorama of a mountain pass at dusk: snowy ridges all around, a deep blue sky turning orange on the horizon and a faint aurora" width="1600" height="800" loading="lazy"></a><figcaption>The dusk panorama, Scenario Skybox GPT.</figcaption></figure>

### Rig it, move it

The courier's 3D model gets a skeleton and a walk from Scenario's rigging and motion models, and comes into Unreal as a Skeletal Mesh with its animation: in Sequencer, it walks up the pass to the tower.

### One blockout, every look

Unreal Canvas renders a camera move of your level, then **Seedance 2.5** turns that render into a finished shot, in as many looks as you want, all following the same blockout.

### Score it in place

**ElevenLabs Sound Effects v3** adds the wind on the pass and the courier's servo steps, right on the canvas.

## Every Scenario model

- The **Model** menu of the prompt bar, and of every card, lists the Scenario models that come with Unreal Canvas.
- **Browse models…**, under the gear of that menu, opens Scenario's whole catalog for images, video, 3D and audio, always up to date. Pick one to add it to the menu.

## Your Scenario library

In **Library** (left rail), set the location menu to **Scenario**: your Scenario assets, newest first. Drag a tile onto the canvas, or double-click it, to use it.

## Help

Questions, ideas or something to show us: [help.scenario.com](https://help.scenario.com).
