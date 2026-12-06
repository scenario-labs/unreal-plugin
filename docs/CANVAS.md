# Scenario for Unreal Canvas

Unreal Canvas is the node canvas that comes with Unreal Engine 5.9. The Scenario extension brings Scenario's models into it, signed in with your Scenario account, with your Scenario library, your credits, and the team and project you work in. The quickest way in is the starter canvas: open it, press **Install**, and it sets the extension up for you.

## The starter canvas

<p><img src="media/canvas/starter.webp" alt="The Scenario starter canvas in Unreal Canvas: a Start here note, the Idea to Unreal asset graph, and a Your Scenario account frame with a credits card and the extension link" width="720"></p>

**[Download the Scenario starter canvas](media/canvas/scenario-starter.ucpkg)** (a 3 KB `.ucpkg` file).

A small project, from an idea to an Unreal asset:

- **Start here**: the steps below, on the canvas.
- **Idea to Unreal asset**, a graph:
  - its **Prompt** comes ready, a stylized desert shrine, and you edit it from the toolshelf;
  - **Concept art** draws the prop with Nanobanana Pro;
  - **3D model** turns that picture into a textured mesh with Tripo 3.1.
- **Your Scenario account**: a card that shows the Scenario credits you have left, and the extension's address.

Nothing has run yet: every card runs on your own Scenario account. The graph uses the Scenario models that come with Unreal Canvas. From Unreal Canvas 1.3.0 they run on your Scenario sign-in; before 1.3.0 they need a Scenario API key (**Get an API key** on the Scenario provider). **Browse models…** in any Model menu swaps in any other Scenario model.

## Open it

1. In Unreal Canvas, click the folder icon next to **CANVAS** in the top bar, then **New / Open ▸ Open canvas file…**, and pick the file.
2. A strip above the canvas says the canvas uses an extension that is not running here, and that it comes from `github.com/scenario-labs/unreal-canvas`. Press **Install**.

   <p><img src="media/canvas/install-strip.webp" alt="The strip above the canvas: Scenario, not on this computer, from github.com/scenario-labs/unreal-canvas, with an Install button" width="720"></p>

3. Press **Review**, then **Allow** on the Scenario row of **Settings ▸ Extensions**. The row lists what the extension asks for and why.
4. In **Settings ▸ Model providers**, press **Sign in** on **Scenario account** (press **Restart Unreal Canvas** first if the row asks). Your browser opens Scenario's sign-in page; approve, and come back.
5. Open the **Scenario** panel from the left rail and pick your **Team** and **Project** at its top.
6. In the graph, run **Concept art**, then **3D model**. Open the result and press **Import to Content Browser** to bring the mesh, its material and textures into your Unreal project.
7. Run the credits card. Canvas asks before it runs a Python card that came from someone else: it reads only your credits, through the Scenario extension.

Opening a canvas never installs anything by itself: nothing installs until you press **Install**, and nothing runs until you press **Allow**.

## Install without the starter canvas

Unreal Canvas installs extensions from a git repository with your computer's git, so install [Git](https://git-scm.com/downloads) first if you don't have it.

1. In Unreal Canvas, open **Settings ▸ Extensions ▸ Install ▾ ▸ From a git repository**.
2. Enter `https://github.com/scenario-labs/unreal-canvas` and install. Leave the tag empty to get the newest release.
3. Press **Allow** on the Scenario row, then sign in as in steps 4 and 5 above.

**Check for updates** in **Settings ▸ Extensions** finds newer releases.

## What the extension adds

- **Every Scenario model.** In the Model menu of the prompt bar or of a card, **Browse models…** lists Scenario's catalog live: image, video, 3D, rigging and audio. One pick adds a model to the menu, and it runs on your Scenario account.
- **The Scenario panel** (left rail):
  - the Scenario team and project to work in;
  - your Scenario library, searchable by text and kind, with **Add to canvas**;
  - **Send to Scenario** on a card's right-click menu, on a selection and in the viewer;
  - the credits you have left, with a link to Scenario's plans.
- **Tools for agents.** The in-app assistant, Claude Code, Codex and other MCP clients can search your Scenario library, add assets to the canvas, send cards to Scenario and read your credits. None of them spends credits.

## Questions

**Does Unreal Canvas need the extension to use Scenario?** No. Unreal Canvas comes with a Scenario provider and a set of Scenario models. The extension adds the Scenario panel (team and project, library, credits), **Send to Scenario** and the tools for agents.

**Which team and project does a run bill?** The ones picked in the Scenario panel are the ones the panel works in. Until Unreal Canvas sends that pick with each run, a run bills your default Scenario team, in its default project.

**Where is the source?** [scenario-labs/unreal-canvas](https://github.com/scenario-labs/unreal-canvas), MIT licensed. Issues and questions go there, or to [help.scenario.com](https://help.scenario.com).
