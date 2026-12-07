# Scenario in Unreal Canvas

Unreal Canvas, the creative space that comes with Unreal Engine 5.9, has Scenario built in. Sign in with your Scenario account to make concept art, 3D models, rigged characters, video and voices next to your project, then bring them into Unreal in one click.

<p class="cta"><a class="button" href="media/canvas/desert-outpost.ucpkg">Download the starter canvas</a> <a class="button-quiet" href="#sign-in">Sign in to Scenario</a></p>

<figure class="shot">
<video src="media/canvas/film.mp4" poster="media/canvas/film.webp" controls preload="metadata" playsinline width="1920" height="1080" aria-label="Desert Outpost in 40 seconds: one idea becomes art direction, key art, a poster, a hero and a prop in 3D, a rig and a walk, a trailer and a voice, then the sentinel walks out of the outpost in Unreal"></video>
<figcaption>Desert Outpost in 40 seconds: one idea, every step on one canvas, and the sentinel walking in Unreal. It all starts from <a href="#the-starter-canvas-desert-outpost">the starter canvas</a>.</figcaption>
</figure>

## Sign in

1. In Unreal Canvas, open **Settings** (the gear, top right) **▸ Providers ▸ Add provider ▸ Scenario**.
2. Keep **Scenario account** and press **Sign in**. Your browser opens Scenario's sign-in page; approve, and you're in. No API key to paste.

Every Scenario model is now one click away, and everything you make lands in your Scenario library too.

## The starter canvas: Desert Outpost

A ready-made canvas that turns one sentence into a small game world: art direction, key art, a hero character modeled and rigged, a prop, a trailer and a voice line, with every kind of Scenario model in Unreal Canvas. It ends with the character and the prop in Unreal.

<figure class="shot"><a href="media/canvas/graph.webp"><img src="media/canvas/graph.webp" alt="The Desert Outpost canvas after a run: boxes for the idea, art direction, key art, hero, prop, trailer and voice, each showing its result" width="1240" height="500"></a><figcaption>The canvas after a run. Each box is one step; the yellow cards are the prompts you rewrite.</figcaption></figure>

| Step | Kind | Scenario model | Price |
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

Steps run side by side as soon as what they need is ready: the whole world is done in a few minutes, for about 670 Scenario credits (CU).

<figure class="shot"><a href="media/canvas/key-art.webp"><img src="media/canvas/key-art.webp" alt="Painted key art: a desert trading outpost of wooden buildings in a red-rock canyon at dusk, covered wagons, a small rust-orange robot sentinel and a sign reading Desert Sky Traders" width="1600" height="894" loading="lazy"></a><figcaption>The poster: the key art Nanobanana Pro drew from Claude's prompt, upscaled 2× by Magnific.</figcaption></figure>

<figure class="shot">
<video src="media/canvas/trailer.mp4" poster="media/canvas/trailer.webp" autoplay muted loop playsinline preload="metadata" width="1284" height="716" aria-label="A stylized desert trading outpost at dusk: the camera pushes in and a small rust-orange robot sentinel waves"></video>
<figcaption>The trailer: Seedance 2.5 brings the key art to life, sound included.</figcaption>
</figure>

The hero and the prop take the key art as their reference picture, so they keep its style:

<div class="grid grid-2">
<figure><a href="media/canvas/hero-concept.webp"><img src="media/canvas/hero-concept.webp" alt="The robot sentinel alone, full body, arms out in a T-pose, on a plain grey background" width="640" height="640" loading="lazy"></a><figcaption>Hero concept, posed for 3D and rigging.</figcaption></figure>
<figure><a href="media/canvas/prop-concept.webp"><img src="media/canvas/prop-concept.webp" alt="A weathered wooden supply crate and a water barrel under a hanging lantern on a post, on a plain grey background" width="640" height="640" loading="lazy"></a><figcaption>Prop concept: a supply crate, a barrel and a lantern.</figcaption></figure>
</div>

<figure class="shot"><a href="media/canvas/hero.webp"><img src="media/canvas/hero.webp" alt="The hero step on the canvas: the prompt, the concept picture, the Tripo 3.1 model and the rigged model with its skeleton" width="904" height="380" loading="lazy"></a><figcaption>The hero, from concept to 3D model to rig.</figcaption></figure>

<div class="sounds">
<p><strong>Voice</strong>: Seed Audio reads the sentinel's line, in a voice matched to the hero concept. "Welcome to the outpost, traveler. The water is cold, the lantern is lit, and the road ahead is long."</p>
<audio controls preload="none" src="media/canvas/voice.m4a"></audio>
</div>

### Run it

1. **[Download the starter canvas](media/canvas/desert-outpost.ucpkg)** (a 7 KB `.ucpkg` file).
2. In Unreal Canvas, click the folder icon next to **CANVAS** in the top bar, then **New / Open ▸ Open canvas file…**, and pick the file. It opens with a **Start here** note and the **Desert Outpost** card.
3. [Sign in to Scenario](#sign-in) if you have not yet.
4. Press **Run** on the **Desert Outpost** card.

Then make it yours: rewrite the **Idea**, swap any model from the **Model** menu, add steps, and run again. The whole pipeline lives on one canvas, right next to your project.

## Into Unreal

Open a result and press **Import to Content Browser**: a 3D model comes in as a Static Mesh with its material and textures, a rigged character as a Skeletal Mesh with its skeleton and physics asset, a picture as a texture.

<figure class="shot">
<video src="media/canvas/walk.mp4" poster="media/canvas/walk.webp" autoplay muted loop playsinline preload="metadata" width="1920" height="1080" aria-label="The robot sentinel walks out of the desert outpost toward the camera, past the crate and the lantern"></video>
<figcaption>Give it a walk cycle with Tripo Rigging and the sentinel walks out of the outpost, in your level.</figcaption>
</figure>

<figure class="shot"><a href="media/canvas/unreal.webp"><img src="media/canvas/unreal.webp" alt="The Unreal Editor's level viewport: the robot sentinel and the supply crate on sand in front of a carved desert shrine, a cactus on the right" width="1600" height="859" loading="lazy"></a><figcaption>The sentinel and the supply crate from the starter canvas in a level, with a shrine and cacti made earlier with Scenario.</figcaption></figure>

<figure class="shot"><a href="media/canvas/unreal-assets.webp"><img src="media/canvas/unreal-assets.webp" alt="The Content Browser open on the Outpost folder: SK_Sentinel as a Skeletal Mesh, its skeleton, physics asset, material and textures, and the supply crate's folder" width="1600" height="859" loading="lazy"></a><figcaption>What the import brings in: the sentinel as a Skeletal Mesh, with its skeleton, physics asset, material and textures.</figcaption></figure>

## Every Scenario model

- The **Model** menu of the prompt bar, and of every card, lists the Scenario models that come with Unreal Canvas.
- **Browse models…**, under the gear of that menu, opens Scenario's whole catalog, always up to date: image, video, 3D, rigging and audio. Pick one to add it to the menu.

## Your Scenario library

In **Library** (left rail), set the location menu to **Scenario**: your Scenario assets, newest first, with the credits you have left and a project picker. Drag a tile onto the canvas, or double-click it, to use it.

## Help

Questions, ideas or something to show us: [help.scenario.com](https://help.scenario.com).
