# Scenario in Unreal Canvas

Unreal Canvas, the node canvas that comes with Unreal Engine 5.9, comes with Scenario: sign in with your Scenario account and every Scenario model runs in it, with your Scenario library one click away. The quickest way in is the starter canvas, a small project from an idea to an Unreal asset.

This page needs Unreal Canvas 1.2 or later.

## Sign in

1. In Unreal Canvas, open **Settings** (the gear, top right) **▸ Providers ▸ Add provider ▸ Scenario**.
2. Keep **Scenario account** and press **Sign in**. Your browser opens Scenario's sign-in page; approve, and come back. There is no API key to paste.

## Models

- The Model menu of the prompt bar, and of every card, lists the Scenario models that come with Unreal Canvas.
- **Browse models…** in that menu lists Scenario's whole catalog, live: image, video, 3D, rigging and audio. One pick adds a model to the menu.

Every run spends your Scenario credits. It is billed to your default Scenario team and lands in its default project.

## Your Scenario library

In **Library** (left rail), set the location menu to **Scenario**: your Scenario assets, newest first, with the credits you have left and a project picker. Drag a tile onto the canvas, or double-click it, to use it.

## The starter canvas

<p><img src="media/canvas/starter.webp" alt="The Scenario starter canvas in Unreal Canvas: a Start here note and the Idea to Unreal asset graph" width="720"></p>

**[Download the Scenario starter canvas](media/canvas/scenario-starter.ucpkg)** (a 2 KB `.ucpkg` file).

- **Start here**: the steps below, on the canvas.
- **Idea to Unreal asset**, a graph:
  - its **Prompt** comes ready, a stylized desert shrine, and you edit it from the toolshelf;
  - **Concept art** draws the prop with Nanobanana Pro;
  - **3D model** turns that picture into a textured mesh with Tripo 3.1.

Nothing has run yet: every card runs on your own Scenario account, and **Browse models…** in any Model menu swaps in any other Scenario model.

1. In Unreal Canvas, click the folder icon next to **CANVAS** in the top bar, then **New / Open ▸ Open canvas file…**, and pick the file.
2. Sign in to Scenario if you have not yet (see above).
3. In the graph, run **Concept art**, then **3D model**.
4. Open the result and press **Import to Content Browser** to bring the mesh, its material and textures into your Unreal project.

## The Scenario extension

Optional. The Scenario extension adds, on top of what Unreal Canvas ships:

- **The Scenario panel** (left rail): your Scenario library with text search and **Add to canvas**, **Send to Scenario** on a card's right-click menu (**More**), on a selection and in the viewer, and your credits;
- **tools for agents**: the in-app assistant, Claude Code, Codex and other MCP clients can search your Scenario library, add assets to the canvas, send cards to Scenario and read your credits. None of them spends credits.

It runs no code in Unreal Canvas. To install it, with [Git](https://git-scm.com/downloads) on your computer:

1. Open **Settings ▸ Extensions ▸ Install ▾ ▸ From a git repository**, enter `https://github.com/scenario-labs/unreal-canvas` and install. Leave the tag empty to get the newest release.
2. Press **Allow** on the Scenario row. The row lists what the extension asks for and why.
3. In **Settings ▸ Providers**, press **Sign in** on **Scenario panel**, under **Other connections**.

**Check for updates** in **Settings ▸ Extensions** finds newer releases.

## Questions

**Do I need the extension to use Scenario?** No. Unreal Canvas signs in to Scenario, runs every Scenario model and shows your Scenario library on its own.

**Which team and project does a run bill?** Your default Scenario team, in its default project, whichever project the Library shows.

**Can I use an API key instead?** Yes: in **Add provider ▸ Scenario**, set **Connection** to **Scenario API id:secret**.

**Where do I get help?** [help.scenario.com](https://help.scenario.com). The extension's source is [scenario-labs/unreal-canvas](https://github.com/scenario-labs/unreal-canvas), MIT licensed.
