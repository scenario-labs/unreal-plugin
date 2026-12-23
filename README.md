<p align="center">
  <a href="https://www.scenario.com/"><img src="docs/images/scenario-logo.png" height="84" alt="Scenario"></a>
</p>
<h1 align="center">Scenario for Unreal Engine</h1>
<p align="center">
  <a href="https://github.com/scenario-labs/unreal-plugin/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/scenario-labs/unreal-plugin"></a>
  <a href="https://github.com/scenario-labs/unreal-plugin/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/scenario-labs/unreal-plugin/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Unreal Engine 5.6, 5.7, 5.8, 5.9" src="https://img.shields.io/badge/Unreal%20Engine-5.6%20%7C%205.7%20%7C%205.8%20%7C%205.9-0E1128?logo=unrealengine&logoColor=white">
  <a href="https://docs.scenario.com"><img alt="API documentation" src="https://img.shields.io/badge/documentation-api-black.svg"></a>
  <a href="https://help.scenario.com"><img alt="App documentation" src="https://img.shields.io/badge/documentation-app-black.svg"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/scenario-labs/unreal-plugin"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/scenario-labs/unreal-plugin?label=openssf+scorecard&style=flat"></a>
</p>

[![Outpost Seven in Unreal Engine 5.8: a communications mast, solar arrays, a rover and a habitat module from Scenario, under a Scenario sky](docs/images/hero-outpost.jpg)](https://unreal.scenario.com)

Every Scenario model inside the Unreal Editor: images, video, 3D, PBR materials, audio and skies. Each request is priced before you send it, and each result lands as a native Unreal asset, placed in your level in one undo step. For games, virtual production, film, architecture and previs.

[unreal.scenario.com](https://unreal.scenario.com) builds the level above step by step, from the Third Person template's grey blocks to a game and a film, with every prompt and price.

People use the Studio tab and a quick composer in the viewport. Agents (Claude Code, Codex, Cursor, Claude Desktop) use the same features through the plugin's local Scenario MCP server.

- **Every model and workflow** in your Scenario account, including your team's trained models, with lanes and recommended picks for Unreal.
- **Priced first.** The Generate button shows the exact Creative Unit cost of your settings; a paid request is sent once and survives editor restarts.
- **Native results.** Meshes through Interchange with PBR materials, skeletons and morph targets; textures with the right settings per map; material instances; Sound Waves; Media Plates; sky spheres and HDRI backdrops.
- **Provenance.** Every imported asset keeps its model, prompt, price and job id, stripped from cooked builds.
- **Agents.** A local Scenario MCP server with one-click setup, price quotes, permissions and an activity log.

## The Studio

The **Scenario** button in the level editor toolbar opens the Studio, a tab you can dock anywhere. Six pages sit on its left rail.

![The six Studio pages in turn: Create, Library, Jobs, Workflows, Agent and Settings](docs/images/studio-tour.gif)

| | | |
| --- | --- | --- |
| [![Create page](docs/images/studio-create.png)](docs/images/studio-create.png) | [![Library page](docs/images/studio-library.png)](docs/images/studio-library.png) | [![Jobs page](docs/images/studio-jobs.png)](docs/images/studio-jobs.png) |
| **Create.** Pick a lane and a model, write a prompt, add references. The Generate button shows the exact price. | **Library.** Everything in your Scenario project, made in Unreal or anywhere else. Importing is free. | **Jobs.** Every request from you or an agent, by day. Jobs survive editor restarts. |
| [![Workflows page](docs/images/studio-workflows.png)](docs/images/studio-workflows.png) | [![Agent page](docs/images/studio-agent.png)](docs/images/studio-agent.png) | [![Settings page](docs/images/studio-settings.png)](docs/images/studio-settings.png) |
| **Workflows.** Several models in one request, built on scenario.com, filled in Create. | **Agent.** Connect Claude Code, Codex, Cursor or Claude Desktop in one click, set permissions, read the activity log. | **Settings.** Where results go, how they import, when to ask before spending. |

## Agents: a prompt to a world, a game or a film

Agents reach the plugin through its local Scenario MCP server. Besides generating, pricing and importing, they get a small kit that turns Scenario results into something you can walk or watch:

- `build_world` and `dress_world`: a walkable level with sun, sky, fog and ground, dressed with Scenario 3D results.
- `make_game`: pickups, a goal, a timer and music on the open level.
- `make_film` and `render_film`: a Level Sequence with cine cameras around the landmark, rendered with Movie Render Queue.
- `play_level` and `kit_status`: play the result in the editor and check what was built.

The three clips below come from one level, rendered in Unreal 5.8 with Movie Render Queue at 720p. An agent built the level from one prompt: Scenario made the shrine, torii, lantern, bamboo and rock models, the ground and path materials, the sky and the ambience; `build_world` and `dress_world` laid them out, and a few Python steps placed the torii and lit the lanterns. The game and the film were then made with the kit tools through the local Scenario MCP, with music from Scenario. Click a preview for the video.

| | | |
| --- | --- | --- |
| [![Walking up the path through the torii to the shrine](docs/images/world-flythrough.gif)](docs/media/world-flythrough.mp4) | [![Glowing lantern pickups around the shrine](docs/images/game-lantern-hunt.gif)](docs/media/game-lantern-hunt.mp4) | [![Cuts between the shrine, a lantern and the torii](docs/images/film-misty-shrine.gif)](docs/media/film-misty-shrine.mp4) |
| **World.** A walk up the path and an orbit around the shrine (`make_film`, `render_film`). | **Game.** `make_game` turned the level into Lantern Hunt: eight lantern pickups, a goal at the shrine, a timer and Scenario music. Play it with `play_level`. | **Film.** Six shots with cuts, fades and a Scenario score (`make_film`, `render_film`). |

The [Scenario MCP guide](docs/MCP_GUIDE.md) lists every tool and the permissions they need.

## Requirements

- Unreal Engine 5.6, 5.7, 5.8 or 5.9 (Editor), on macOS or Windows. Releases are built and tested on Windows with Unreal 5.6, 5.7, 5.8 and 5.9, and on macOS with Unreal 5.8 and 5.9; macOS with Unreal 5.6 and 5.7 is not tested yet.
- A Scenario account: [app.scenario.com](https://app.scenario.com).

## Install

**Windows with Unreal 5.6, 5.7, 5.8 or 5.9, and macOS with Unreal 5.8 or 5.9:** download the zip for your system and Unreal version from [unreal.scenario.com](https://unreal.scenario.com/#install) or the [latest release](https://github.com/scenario-labs/unreal-plugin/releases/latest), such as `Scenario-<version>-UE5.8-Win64.zip`. Unzip it into your project so the folder reads `<Project>/Plugins/Scenario/Scenario.uplugin` (create the `Plugins` folder if the project has none), open the project, and click the **Scenario** button in the level editor toolbar. Release zips are not signed yet: on macOS, run `xattr -dr com.apple.quarantine "<Project>/Plugins/Scenario"` once if the editor cannot load the plugin.

**macOS with Unreal 5.6 and 5.7, or from source:** the installer compiles the plugin for your Unreal version and installs it into your project.

1. Install what Unreal compiles with: on Windows, [Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine) with the **.NET desktop development**, **Desktop development with C++** and **Game development with C++** workloads; on macOS, Xcode.
2. Download **Source code (zip)** from the [latest release](https://github.com/scenario-labs/unreal-plugin/releases/latest) and unzip it.
3. Double-click `Install-Windows.bat` (on macOS, `Install-macOS.command`) and choose your project's `.uproject` file.

The installer compiles for the Unreal version your project uses, in a few minutes, and installs the plugin in `<Project>/Plugins/Scenario`. A previous copy moves to `<Project>/Saved/Scenario/`, next to the build log. If you had turned Scenario off in the project, turn it on again in **Edit > Plugins** and restart the editor. The installers are not signed yet: Windows may ask you to confirm (**More info**, then **Run anyway**), and macOS may block the first run (allow it in **System Settings > Privacy & Security**, then double-click again).

From source: run the same installer from a clone of this repository. Copying `Plugins/Scenario/` into a project yourself works only in a C++ project, which Unreal compiles when it opens; a Blueprint-only project stops with "module 'ScenarioCore' could not be found".

## Documentation

The guide is online at [unreal.scenario.com](https://unreal.scenario.com).

- [User guide](docs/SHOWCASE.md): how it works, the Outpost Seven example in eleven steps, install and the essentials.
- [Quick start](docs/QUICK_START.md): a first asset in your level in two minutes.
- [Handbook](docs/USER_GUIDE.md): the full manual: sign-in, lanes, jobs and recovery, imports, settings.
- [Scenario MCP guide](docs/MCP_GUIDE.md): connect an agent, permissions, tools, scripts and the command line.
- [Unreal Canvas](docs/CANVAS.md): Scenario in Unreal Canvas (Unreal Engine 5.9), shown on Signal Pass, a scene made from one concept image to a level in Unreal.
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Privacy](docs/PRIVACY.md): what is sent, stored and kept local.
- [Architecture](docs/ARCHITECTURE.md): for contributors.

## Development

The repository root is a host project (`ScenarioHost.uproject`) for building and testing the plugin. With Unreal installed (`UE_ROOT` points to it):

```sh
tools/build.sh --host   # package the plugin and build the host editor target
tools/test.sh           # automation tests, headless
python3 tools/lint.py   # repository checks that need no engine
```

Rules for contributors and coding agents are in [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues as described in [SECURITY.md](SECURITY.md); for help, see [SUPPORT.md](SUPPORT.md).

## License

[MIT](LICENSE). Scenario is a trademark of Scenario Inc. Unreal and Unreal Engine are trademarks of Epic Games, Inc.
