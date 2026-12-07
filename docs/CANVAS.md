# Scenario in Unreal Canvas

Unreal Canvas, the node canvas that comes with Unreal Engine 5.9, runs Scenario's models out of the box. Sign in with your Scenario account, and text, pictures, upscales, 3D models, rigs, video and voices come out on the canvas, ready to go into your Unreal project.

<p class="cta"><a class="button" href="media/canvas/desert-outpost.ucpkg">Download the starter canvas</a> <a class="button-quiet" href="#sign-in">Sign in to Scenario</a></p>

<figure class="shot">
<video src="media/canvas/trailer.mp4" poster="media/canvas/trailer.webp" autoplay muted loop playsinline preload="metadata" width="1284" height="716" aria-label="A stylized desert trading outpost at dusk: the camera pushes in and a small rust-orange robot sentinel waves"></video>
<figcaption>The trailer shot of <a href="#the-starter-canvas-desert-outpost">the starter canvas</a>: its key art set in motion by Seedance 2.5, with its own sound. Every picture, model and sound on this page comes from one run of that canvas.</figcaption>
</figure>

This page needs Unreal Canvas 1.2 or later.

## Sign in

1. In Unreal Canvas, open **Settings** (the gear, top right) **▸ Providers ▸ Add provider ▸ Scenario**.
2. Keep **Scenario account** and press **Sign in**. Your browser opens Scenario's sign-in page; approve, and come back. There is no API key to paste.

Every run spends your Scenario credits. It is billed to your current Scenario team, the one selected on [app.scenario.com](https://app.scenario.com), and lands in that team's default project.

## The starter canvas: Desert Outpost

One graph that starts from a sentence, goes through every kind of Scenario model Unreal Canvas ships, and ends with a rigged character and a prop for Unreal.

<figure class="shot"><a href="media/canvas/graph.webp"><img src="media/canvas/graph.webp" alt="The Desert Outpost graph in Unreal Canvas after a run: frames for the idea, art direction, key art, hero, prop, trailer, voice and outputs, each card showing its result" width="1240" height="500"></a><figcaption>The graph after a run. Each frame is a stage; the cards with a yellow border are the prompts you edit.</figcaption></figure>

| Stage | Kind | Scenario model | Price |
| --- | --- | --- | --- |
| Art direction: the idea becomes a concept-art prompt | Text | Claude Haiku 4.5 | 0.75 CU |
| Key art | Image | Nanobanana Pro, 1K, 16:9 | 24 CU |
| Poster | Upscale | Magnific Upscaler Creative, 2× | 30 CU |
| Hero concept, from the key art | Image | Nanobanana Pro, 1K | 25 CU |
| Hero 3D | 3D | Tripo 3.1 | 45 CU |
| Hero rigged | Rigging | Rodin Hyper3D Rigging | 60 CU |
| Prop concept, from the key art | Image | Nanobanana Pro, 1K | 25 CU |
| Prop 3D | 3D | Tripo P2 | 220 CU |
| Trailer, from the key art | Video | Seedance 2.5, 720p, 5 s, with sound | 232 CU |
| The sentinel's voice | Voice | Seed Audio 1.0 | 5 CU |

A full run costs about 670 CU at these prices; the prop's 3D model and the trailer are most of it. Cards run as soon as their inputs are ready, and the whole graph takes a few minutes.

<figure class="shot"><a href="media/canvas/key-art.webp"><img src="media/canvas/key-art.webp" alt="Painted key art: a desert trading outpost of wooden buildings in a red-rock canyon at dusk, covered wagons, a small rust-orange robot sentinel and a sign reading Desert Sky Traders" width="1600" height="894" loading="lazy"></a><figcaption>The poster: the key art Nanobanana Pro drew from Claude's prompt, upscaled 2× by Magnific.</figcaption></figure>

The hero and the prop take the key art as their reference picture, so they keep its style:

<div class="grid grid-2">
<figure><a href="media/canvas/hero-concept.webp"><img src="media/canvas/hero-concept.webp" alt="The robot sentinel alone, full body, arms out in a T-pose, on a plain grey background" width="640" height="640" loading="lazy"></a><figcaption>Hero concept, posed for 3D and rigging.</figcaption></figure>
<figure><a href="media/canvas/prop-concept.webp"><img src="media/canvas/prop-concept.webp" alt="A weathered wooden supply crate and a water barrel under a hanging lantern on a post, on a plain grey background" width="640" height="640" loading="lazy"></a><figcaption>Prop concept: a supply crate, a barrel and a lantern.</figcaption></figure>
</div>

<figure class="shot"><a href="media/canvas/hero.webp"><img src="media/canvas/hero.webp" alt="The hero frame of the graph: the hero prompt, the concept picture, the Tripo 3.1 model and the rigged model with its skeleton" width="904" height="380" loading="lazy"></a><figcaption>The hero from concept to 3D model to rig, in the graph.</figcaption></figure>

<div class="sounds">
<p><strong>Voice</strong>: Seed Audio reads the sentinel's line, in a voice matched to the hero concept. "Welcome to the outpost, traveler. The water is cold, the lantern is lit, and the road ahead is long."</p>
<audio controls preload="none" src="media/canvas/voice.m4a"></audio>
</div>

### Run it

1. **[Download the starter canvas](media/canvas/desert-outpost.ucpkg)** (a 7 KB `.ucpkg` file).
2. In Unreal Canvas, click the folder icon next to **CANVAS** in the top bar, then **New / Open ▸ Open canvas file…**, and pick the file. It opens with a **Start here** note and the **Desert Outpost** graph.
3. [Sign in to Scenario](#sign-in) if you have not yet.
4. Press **Run** on the **Desert Outpost** graph card.

Change the **Idea** card, or any prompt, to make your own world. Each Run of the graph card runs every stage again and keeps the earlier run as a take beside it; to redo one stage only, open the graph and run that card.

## Into Unreal

Open a result and press **Import to Content Browser**: a mesh becomes a Static Mesh with its material and textures, a rigged mesh a Skeletal Mesh with its skeleton and physics asset, a picture a texture.

<figure class="shot"><a href="media/canvas/unreal.webp"><img src="media/canvas/unreal.webp" alt="The Unreal Editor's level viewport: the robot sentinel and the supply crate on sand in front of a carved desert shrine, a cactus on the right" width="1600" height="859" loading="lazy"></a><figcaption>The sentinel and the supply crate from the starter canvas in a level, with a shrine and cacti made earlier with Scenario.</figcaption></figure>

<figure class="shot"><a href="media/canvas/unreal-assets.webp"><img src="media/canvas/unreal-assets.webp" alt="The Content Browser open on the Outpost folder: SK_Sentinel as a Skeletal Mesh, its skeleton, physics asset, material and textures, and the supply crate's folder" width="1600" height="859" loading="lazy"></a><figcaption>What the import brings in: the sentinel as a Skeletal Mesh, with its skeleton, physics asset, material and textures.</figcaption></figure>

## Every Scenario model

- The Model menu of the prompt bar, and of every card, lists the Scenario models that come with Unreal Canvas.
- **Browse models…**, under the gear of that menu, lists Scenario's whole catalog, live: image, video, 3D, rigging and audio. One pick adds a model to the menu.

## Your Scenario library

In **Library** (left rail), set the location menu to **Scenario**: your Scenario assets, newest first, with the credits you have left and a project picker. Drag a tile onto the canvas, or double-click it, to use it.

## Questions

**Which team and project does a run bill?** Your current Scenario team, in its default project, whichever project the Library shows.

**Can I use an API key instead?** Yes: in **Add provider ▸ Scenario**, set **Connection** to **Scenario API id:secret**.

**Where do I get help?** [help.scenario.com](https://help.scenario.com).
