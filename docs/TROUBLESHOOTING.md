# Troubleshooting

Start with **Settings > Diagnostics** in the Scenario Studio. **Copy diagnostics** copies the plugin, engine and OS versions, the sign-in and spending state, job counts and the last error. It holds no key, token or prompt. It does include your team and project ids and a local folder path: fine for Scenario support, but remove those lines before posting in a public issue. The Output Log (**Window > Output Log**, filter `LogScenario`) has the details.

## Install

| Symptom | Cause and fix |
|---|---|
| macOS: "the plugin's libraries cannot be opened" or "is damaged" | macOS blocked the downloaded files: the zips are not signed yet. Close the editor, run `xattr -dr com.apple.quarantine "<Project>/Plugins/Scenario"` in Terminal, reopen the project. |
| "The following modules are missing or built with a different engine version" | The zip is for another Unreal version. **Help > About Unreal Editor** shows yours: download the zip for it and replace `<Project>/Plugins/Scenario`. On macOS with Unreal 5.6 or 5.7, which have no zip yet, run the [installer](#the-installer-macos-with-unreal-56-or-57) instead. |
| "Plugin 'Scenario' failed to load because module 'ScenarioCore' could not be found" | The folder holds the plugin's source code, not a release zip. Replace `<Project>/Plugins/Scenario` with the zip for your Unreal version, or on macOS with Unreal 5.6 or 5.7 run the [installer](#the-installer-macos-with-unreal-56-or-57). |
| No **Scenario** button in the toolbar | Check **Edit > Plugins > Scenario** is enabled, then restart. The Studio is also in **Window > Scenario Studio**. |
| The plugin is enabled but nothing loads | The Output Log lists the failing module. The plugin needs the Interchange and glTF Exporter plugins, which ship with Unreal and are enabled with it. |
| Unreal 5.8 and later: Python Editor Script Plugin, Editor Scripting Utilities, File Sandbox and Toolset Registry (and Data Validation on 5.9) are enabled after installing | From Unreal 5.8 the plugin requires Epic's Toolset Registry, so agents on Epic's Unreal MCP can use Scenario; the others are the registry's own dependencies. Keep them enabled. |

### The installer (macOS with Unreal 5.6 or 5.7)

| Symptom | Cause and fix |
|---|---|
| `Install-macOS.command` "Not Opened" or "cannot be opened" | macOS blocks downloaded scripts that are not signed. Open **System Settings > Privacy & Security**, click **Open Anyway** next to the installer's name, then double-click it again. |
| The installer says the build failed | The log is in `<Project>/Saved/Scenario/Install-<time>.log`; the installer prints its first errors. The usual cause is an Xcode that was never opened once to finish its setup. |
| Windows: the installer needs Visual Studio | Only when building from source: every supported Unreal version has a Windows zip. The [installer instructions](../README.md#install) list what to install. |

## Sign-in

| Symptom | Cause and fix |
|---|---|
| The browser opens but Unreal keeps waiting | The browser could not reach the editor's local sign-in address, often a different browser profile or a remote session. Use **Copy link** in the right profile, or **Sign in with a code**. |
| "Scenario did not accept this API key and secret." | Copy both values again from scenario.com (API keys page). An API key belongs to one project. |
| "Your Scenario session ended. Sign in again." (HTTP 401) | The session expired or the key was revoked. Sign in again; jobs and imported assets stay. |
| The Studio opens on another project than the one you chose | An API key set for scripts takes precedence over your sign-in: see [Scripts and the command line](MCP_GUIDE.md#9-scripts-and-the-command-line). |
| **Settings** says the sign-in is kept in a file, not the keychain | The system's credential store refused it. The Output Log says why. |

## Prices and generation

| Message or state | Meaning and fix |
|---|---|
| **Choose a project** | Your account has several projects. Pick one in the Studio, or with **Switch project** on **Settings**. |
| **Retry price** on the button | The price check failed (network, or settings Scenario refused). The line under the button gives the reason ("Price unavailable: ..."); fix the field it names. |
| "This account cannot do that in the selected Scenario project." (HTTP 403) | Your role in that project cannot run this model, or your team blocked it. Ask a team admin, or switch project. |
| "Not enough Creative Units for this run." | Top up or change plan on scenario.com, or pick a cheaper model or lower settings. |
| "Scenario is limiting requests right now." (HTTP 429) | Too many requests at once. Wait a moment; price checks resume by themselves. A paid request refused this way did not run. |
| "Could not reach Scenario." / **Offline** banner | No connection. Running jobs continue on Scenario and resume here when you are back. |
| **Blocked by Scenario's content rules** | Moderation refused the prompt or a reference. Change it. |
| "SCENARIO_NO_SPEND is set: prices only, nothing is sent." | The editor was started in prices-only mode (see [Scripts and the command line](MCP_GUIDE.md#9-scripts-and-the-command-line)). Start it normally to generate. |
| "Automatic price checks are off for this session because a price check returned a job." | A safety stop: a free price check should never start a job. Check the price by hand; report it if it happens again. |
| "An identical request may still be running." under **Generate** | The same request is not confirmed yet. Click **Check in Jobs**, then **Check** on that job, or **Mark as not sent** in its **...** menu if it is not on Scenario. |

## Unconfirmed jobs and paying twice

A job shows **Not confirmed** when the connection dropped while the request was being sent: Scenario may or may not have received it. The plugin never sends a paid request twice by itself, and it blocks an identical request until that job is checked.

1. Click **Check** on the job, or **Check now** in the banner above the list. When Scenario has exactly one matching job, it is linked and continues normally.
2. If nothing matches after a minute, check your project on scenario.com.
3. Only when you are sure it is not there, click **Mark as not sent** in the job's **...** menu. Sending again is then allowed.

## Downloads and imports

| Symptom | Cause and fix |
|---|---|
| "The download link expired. Getting a fresh one resumes the download." | Signed links last a limited time. Click **Resume download**; partial files resume. |
| Download stopped when the editor closed | It resumes at the next start. **Resume download** on the job forces it. |
| "Scenario no longer has this job." / "...this file." | The job or asset was deleted on Scenario, or is too old. Nothing to recover. |
| "Could not write the download to disk." | Check free space and write permissions on `<Project>/Saved/Scenario/`. |
| **Import failed** | The notification and the job's **Details** show the importer's message; the Output Log (filter `LogInterchange`) has more. The downloaded file stays in `Saved/Scenario/Downloads/`. The notification has **Try again**. The job then shows **Download stopped**; **Resume download** fetches the files again before the next import. |
| A mesh is huge or tiny | The model ignored real-world scale. Turn on **Unreal-ready** before generating, or scale the actor. |
| A material looks too shiny, or too rough | The model's map holds the opposite of what its name says. The import uses maps named smoothness as roughness, because PATINA labels its roughness map that way; turn **Invert smoothness** on in Project Settings > Plugins > Scenario and import again for a model whose smoothness map is real smoothness. |
| Scenario materials render black after turning Substrate on or off | The PBR parent follows the renderer the editor started with. Restart the editor after changing **Substrate materials** in Project Settings > Rendering; new imports then use the matching parent (`M_Scenario_PBR` or `M_Scenario_PBR_Substrate`). |
| A video or HDR sky is imported but not placed | It needs Unreal's Media Plate plugin (videos) or HDRI Backdrop plugin (`.hdr` skies). Enable it in **Edit > Plugins**, restart, then **Place again** in the job's **...** menu. |

## Agents

See [Troubleshooting agents](MCP_GUIDE.md#7-troubleshooting-agents) in the Scenario MCP guide.

- **Other servers in the editor.** Epic's Unreal MCP server and Remote Control's web server have no token. Epic's MCP server listens on this computer only unless the engine's HTTP listener settings say otherwise; Remote Control's web interface binds all network interfaces (`0.0.0.0`) by default. Anything that reaches them over the network can drive the editor. Keep them on loopback (`127.0.0.1`) or behind a firewall, and turn Remote Control off when you do not use it. The Scenario MCP server always listens on `127.0.0.1` and checks its token, and paid calls through Epic's server always wait for your approval.
- **Two entries in one config file.** Epic's setup for its server writes its own `unreal-mcp` entry into the project's `.mcp.json`, `.cursor/mcp.json` or similar, and rewrites that entry when run again. **Set up** on the Agent page writes only the `scenario-unreal` entry, in your user configuration, and keeps every other entry. Both servers can stay connected.

## Where things are

| What | Where |
|---|---|
| Job list, downloads, captures | `<Project>/Saved/Scenario/` (**Open state folder** on **Settings**) |
| Logs | Output Log; `<Project>/Saved/Logs/` |
| Project settings | `Config/DefaultEditor.ini`, section `[/Script/ScenarioEditor.ScenarioProjectSettings]` |
| Your preferences | Editor Preferences > Plugins > Scenario |
| Credentials | System credential store (see [Privacy](PRIVACY.md)) |

## Getting help

- Plugin bugs: [open an issue](https://github.com/scenario-labs/unreal-plugin/issues/new/choose) with **Copy diagnostics** (ids and paths removed) and the steps to reproduce. Never paste a key, secret or signed link.
- Account, Creative Units and billing: [help.scenario.com](https://help.scenario.com) or support@scenario.com.
- Security: see [SECURITY.md](../SECURITY.md).
