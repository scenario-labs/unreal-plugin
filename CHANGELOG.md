# Changelog

## [0.4.1](https://github.com/scenario-labs/unreal-plugin/compare/unreal-plugin-v0.4.0...unreal-plugin-v0.4.1) (2026-12-29)


### Documentation

* **agent:** add the spend approval rule and the expert skill handoff to the agent skill ([#58](https://github.com/scenario-labs/unreal-plugin/issues/58)) ([82a65ce](https://github.com/scenario-labs/unreal-plugin/commit/82a65ceb280da8de544483cbdee5c1637b1f6ccc))
* **docs:** list Unreal Engine 5.9 on the site and in the README ([#56](https://github.com/scenario-labs/unreal-plugin/issues/56)) ([4edd145](https://github.com/scenario-labs/unreal-plugin/commit/4edd145bccba0b5e49d50af60e6ce017eb66d6af))

## [0.4.0](https://github.com/scenario-labs/unreal-plugin/compare/unreal-plugin-v0.3.2...unreal-plugin-v0.4.0) (2026-12-23)


### Features

* **editor:** support Unreal Engine 5.9 ([#55](https://github.com/scenario-labs/unreal-plugin/issues/55)) ([6c26ed2](https://github.com/scenario-labs/unreal-plugin/commit/6c26ed28db7a020d0453be3c44547d26926145ec))


### Continuous Integration

* **agent:** run the shared mcp-check on the local MCP server's tools ([#51](https://github.com/scenario-labs/unreal-plugin/issues/51)) ([073cd05](https://github.com/scenario-labs/unreal-plugin/commit/073cd05e5e73476260f1140fa2fd709a448f0626))

## [0.3.2](https://github.com/scenario-labs/unreal-plugin/compare/unreal-plugin-v0.3.1...unreal-plugin-v0.3.2) (2026-12-17)


### Documentation

* **docs:** add link previews with a card from the components tooling ([#48](https://github.com/scenario-labs/unreal-plugin/issues/48)) ([b529d2a](https://github.com/scenario-labs/unreal-plugin/commit/b529d2a9b788f91ab8a4c131826079955d3da274))
* **docs:** add the Unreal Canvas page, shown on Signal Pass ([#49](https://github.com/scenario-labs/unreal-plugin/issues/49)) ([d643bfe](https://github.com/scenario-labs/unreal-plugin/commit/d643bfe4e31cef2b7a75d56e20ba69b68c6f8601))
* **docs:** open the site like the other plugin guides, then the example ([#45](https://github.com/scenario-labs/unreal-plugin/issues/45)) ([78c345a](https://github.com/scenario-labs/unreal-plugin/commit/78c345af3818b031e1b02a637294d9cd624325ac))
* **docs:** open the site on the looping outpost clip ([#47](https://github.com/scenario-labs/unreal-plugin/issues/47)) ([46b89f5](https://github.com/scenario-labs/unreal-plugin/commit/46b89f5c1b4b3278d1b4d8b4c53b4e94b1356bf6))


### Continuous Integration

* **deps:** Bump github/codeql-action/upload-sarif ([f479a29](https://github.com/scenario-labs/unreal-plugin/commit/f479a29ccc092ec2c741da30299e9ff7ad0068c0))
* **deps:** Bump github/codeql-action/upload-sarif from 4.39.4 to 4.39.5 in the actions group across 1 directory ([#38](https://github.com/scenario-labs/unreal-plugin/issues/38)) ([f479a29](https://github.com/scenario-labs/unreal-plugin/commit/f479a29ccc092ec2c741da30299e9ff7ad0068c0))
* **release:** read the release PR's branch only when one was opened ([#44](https://github.com/scenario-labs/unreal-plugin/issues/44)) ([d078474](https://github.com/scenario-labs/unreal-plugin/commit/d078474619d5b608c85b76bec455f274f985ce38))

## [0.3.1](https://github.com/scenario-labs/unreal-plugin/compare/unreal-plugin-v0.3.0...unreal-plugin-v0.3.1) (2026-12-03)


### Bug Fixes

* **agent:** make dress_template levels playable right away ([3338ea1](https://github.com/scenario-labs/unreal-plugin/commit/3338ea11136b4c0687de802375d89e51799c8cba))
* **editor:** place every part of a 3D result, keep placed skies without collision ([3338ea1](https://github.com/scenario-labs/unreal-plugin/commit/3338ea11136b4c0687de802375d89e51799c8cba))


### Documentation

* **docs:** open unreal.scenario.com with Outpost Seven, every lane on one level ([1416276](https://github.com/scenario-labs/unreal-plugin/commit/14162761d2286113551a414ff2413ef982098663))
* **docs:** write the handbook for Unreal users, every zip at the top ([8fb34af](https://github.com/scenario-labs/unreal-plugin/commit/8fb34afa830c8baa2a6cc52ac212a61a426b7430))


### Continuous Integration

* **release:** post release notes to the www.scenario.com changelog ([8fb34af](https://github.com/scenario-labs/unreal-plugin/commit/8fb34afa830c8baa2a6cc52ac212a61a426b7430))

## [0.3.0](https://github.com/scenario-labs/unreal-plugin/compare/unreal-plugin-v0.2.1...unreal-plugin-v0.3.0) (2026-12-02)


### Features

* **agent:** list core tools and a catalog, with titles and hints ([#15](https://github.com/scenario-labs/unreal-plugin/issues/15)) ([d22a4e0](https://github.com/scenario-labs/unreal-plugin/commit/d22a4e03a5a7e0918cccad77d14d8193b473e748))
* **core:** call Scenario's REST API instead of the hosted MCP ([#8](https://github.com/scenario-labs/unreal-plugin/issues/8)) ([63ab795](https://github.com/scenario-labs/unreal-plugin/commit/63ab795cbd49542a1490ef518cddcdc01f5aa758))
* **core:** run LoRAs and compositions on their base model ([#16](https://github.com/scenario-labs/unreal-plugin/issues/16)) ([4a93f21](https://github.com/scenario-labs/unreal-plugin/commit/4a93f210352c1a257c7efad9a79706f92ab01bfb))
* **core:** sign in as Unreal's registered OAuth application ([#6](https://github.com/scenario-labs/unreal-plugin/issues/6)) ([63ab795](https://github.com/scenario-labs/unreal-plugin/commit/63ab795cbd49542a1490ef518cddcdc01f5aa758))
* **release:** ship Windows zips and release with release-please ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))
* **tools:** add double-click installers for Windows and macOS ([#18](https://github.com/scenario-labs/unreal-plugin/issues/18)) ([545f642](https://github.com/scenario-labs/unreal-plugin/commit/545f642fc40bd2dae4943b82ff6199f3e7afccd2))
* **tools:** serve the docs site at unreal.scenario.com with every zip ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))


### Bug Fixes

* **core:** compile and quit cleanly on Windows ([#19](https://github.com/scenario-labs/unreal-plugin/issues/19)) ([726e2e6](https://github.com/scenario-labs/unreal-plugin/commit/726e2e6869aabafa9745acf230bc446ba1f756c4))
* **core:** load the plugin from source on Unreal 5.6 and 5.7 ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))
* **core:** share the saved sign-in between editors and show the account ([#14](https://github.com/scenario-labs/unreal-plugin/issues/14)) ([a2f9962](https://github.com/scenario-labs/unreal-plugin/commit/a2f9962544ac1b173fe9eab1eba0019f7a7d67e7))
* **editor:** build and import on Unreal 5.6 and 5.7 ([#21](https://github.com/scenario-labs/unreal-plugin/issues/21)) ([c6054af](https://github.com/scenario-labs/unreal-plugin/commit/c6054af114cbc4835ff53b6d350d75e256222156))
* **tools:** load the plugin in projects without C++ code on Windows ([#20](https://github.com/scenario-labs/unreal-plugin/issues/20)) ([570acc1](https://github.com/scenario-labs/unreal-plugin/commit/570acc193644027d89cd1ff8b9cbfd0d6588a44c))


### Documentation

* **docs:** contents in a left column, handbook pages in the header ([562733e](https://github.com/scenario-labs/unreal-plugin/commit/562733e7744ea333ab34f14008bcd218db06b1e6))


### Miscellaneous Chores

* **repo:** add the CodeRabbit configuration as delivered ([#7](https://github.com/scenario-labs/unreal-plugin/issues/7)) ([c16af49](https://github.com/scenario-labs/unreal-plugin/commit/c16af49065b6f7a5a41d541122467466c3eea9d7))
* **repo:** align with the shared open source practices ([#1](https://github.com/scenario-labs/unreal-plugin/issues/1)) ([3b7b283](https://github.com/scenario-labs/unreal-plugin/commit/3b7b2839d7e0edda4a11e38d64d099f821ba26d1))
* **tools:** refuse a version line that release-please does not update ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))


### Continuous Integration

* **deps:** Bump astral-sh/setup-uv from 10.3.0 to 10.3.2 in the actions group ([#3](https://github.com/scenario-labs/unreal-plugin/issues/3)) ([acc46fd](https://github.com/scenario-labs/unreal-plugin/commit/acc46fd1e6feb63b4022f7484971d2ec200883f4))
* **deps:** Bump github/codeql-action/upload-sarif ([95f316f](https://github.com/scenario-labs/unreal-plugin/commit/95f316f860c72ab5ca0441b9f280ed21eabcf98d))
* **deps:** Bump github/codeql-action/upload-sarif from 4.39.2 to 4.39.3 in the actions group across 1 directory ([#5](https://github.com/scenario-labs/unreal-plugin/issues/5)) ([95f316f](https://github.com/scenario-labs/unreal-plugin/commit/95f316f860c72ab5ca0441b9f280ed21eabcf98d))
* **deps:** bump the actions group with 4 updates ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))
* **repo:** skip www.scenario.com in the link check ([1afa604](https://github.com/scenario-labs/unreal-plugin/commit/1afa604595b261d6b1e018eed7a78ff637f66d86))
* **tools:** run the Windows installer against a stand-in Unreal ([545f642](https://github.com/scenario-labs/unreal-plugin/commit/545f642fc40bd2dae4943b82ff6199f3e7afccd2))

## 0.2.1 (2026-10-22)

- Uploads and thumbnail downloads send the plugin's User-Agent. Before, Unreal's default User-Agent went with them, and it names the project.
- `docs/PRIVACY.md` is checked against the code and no longer a draft: every host the plugin contacts, what each one receives, what is stored where (including `workspace.json`, the agent configuration files the Set up buttons write, and imported videos copied to `Content/Movies`), and the Toolset Registry route.
- The docs site has a new page template and in-page search, written for this repository.

## 0.2.0 (2026-10-21)

- Unreal 5.8: Scenario toolset and agent skill in Epic's Toolset Registry, so agents on Epic's Unreal MCP can price, run and land Scenario jobs. Every paid call from there answers `pending_approval` and waits for Approve in the editor.
- `job_status` and `wait_for_job` take the `approval_id` of a spend waiting for the person.
- Agent tool search (Editor Preferences, off by default): `tools/list` returns four tools that find, describe and call the others.
- The Agent page shows whether Epic's Unreal MCP server is running, and on which port.
- Imports use the plugin's own Interchange pipelines: 1 unit = 1 cm, simple collision, Nanite from Project Settings (now on by default, skipped for meshes with translucent slots), no generated lightmap UVs. The result's checks report each rule per mesh.
- Maps named smoothness keep their own role. New setting **Invert smoothness** (off by default, because PATINA labels a roughness map "texture-smoothness"): when on, the import adds an inverted roughness copy wired into the material instance and keeps the original.
- The PBR parent material follows Substrate: a Substrate slab graph when `r.Substrate` is on, the legacy graph otherwise. The import notice names it.
- `scene_summary` and placements report World Partition, one file per actor and data layers; only loaded actors are listed.
- `screenshot_viewport` returns a frame check (black, white, uniform, clipped or crushed frames) and says when the viewport has a fixed exposure.

## 0.1.0 (unreleased)

First version.

- Studio tab (Create, Workflows, Library, Jobs, Results, Connection) and a quick composer in the level viewport.
- Seven lanes: Image, Video, 3D (text, image, edit), Material, Audio, Environment (sky and HDRI), Render (restyle the viewport).
- Model picker over every Scenario model and the team's trained models; recommendations; Prompt Spark; workflows.
- Prices checked before every paid request; single-use quotes; a job list that survives restarts, with resumable downloads and recovery of uncertain requests.
- Imports as native assets with provenance, placement in one undo step, import checks, context menus in the Content Browser and the level.
- Sign-in with the browser, a device code or an API key; credentials in the system credential store.
- Local Scenario MCP server for agents, with Connect buttons for Claude Code, Codex, Cursor and Claude Desktop, permissions, approvals and an activity log; the `scenario-unreal` agent skill.
- Python, Blueprint and command-line access to the same actions.
- Kit tools for agents: a walkable world, a game (pickups, goal, timer, music, HUD) or a dressed Epic template level, and a short film rendered with Movie Render Queue, from Scenario results.
- Scenario Gameplay runtime module: pickup, goal and game rules actors.
