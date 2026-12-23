# Quick start

From install to a first generated asset in your level in about two minutes. You need a Scenario account ([create one free](https://app.scenario.com)) and Unreal Engine 5.6, 5.7, 5.8 or 5.9.

## 1. Install

1. Close the editor.
2. [Download](https://unreal.scenario.com/#install) the zip for your system and Unreal version: Windows with Unreal 5.6, 5.7, 5.8 or 5.9, or macOS with Unreal 5.8 or 5.9. For macOS with Unreal 5.6 or 5.7, see [Install](https://unreal.scenario.com/#install).
3. Unzip it into your project so the folder reads `<Project>/Plugins/Scenario/Scenario.uplugin`.
4. Open the project.
5. On macOS, if the editor says the plugin's libraries cannot be opened, macOS blocked the downloaded files: the zips are not signed yet. Run this once in Terminal, with your project's folder, then reopen the project:

   ```sh
   xattr -dr com.apple.quarantine "<Project>/Plugins/Scenario"
   ```

A notification says **Scenario is installed**. Click **Open Scenario**, or the **Scenario** button in the level editor toolbar (Alt+Shift+S).

## 2. Sign in

1. Click **Sign in with Scenario**. Your browser opens on scenario.com; approve the request there, then come back to Unreal.
2. If your account has several projects, pick the **Team** and **Project** to generate in, then **Use this project**. Unreal remembers it for this project.

Shared accounts can use **Use an API key instead**. The key is checked with a free call and stored in the system keychain, never in project files.

## 3. Generate

<p><img src="media/outpost/panel-image.webp" alt="The Create page with the Image lane, GPT Image 2.5 Flare, a rover prompt and Generate at 12.75 CU" width="340"></p>

1. In **Create**, keep the **Image** lane and its first recommended model.
2. Type a prompt, for example `weathered bronze shield, front view, plain background`.
3. Wait a second: the **Generate** button shows the price of these exact settings in Creative Units (CU). Checking the price is free.
4. Click **Generate** (Ctrl+Enter, Cmd+Enter on macOS). The job card shows its progress.
5. When the card says **Ready**, click **Import and place**. The image is imported as a texture with a material and placed in front of the camera, or applied to the selected actor. Ctrl+Z undoes the placement in one step.

The asset sits in `/Game/Scenario/Images/<date>/` and remembers its model, prompt, price and job id: right-click it, **Scenario > Show generation**.

## Next

- Try the **3D** lane with **Unreal-ready** on for a mesh at real-world scale with its pivot at the base.
- Right-click an actor, **Scenario > Generate material for this**.
- Connect an agent on the **Agent** page: see the [Scenario MCP guide](MCP_GUIDE.md).
- Everything else is in the [user guide](USER_GUIDE.md). If something goes wrong, see [Troubleshooting](TROUBLESHOOTING.md).
