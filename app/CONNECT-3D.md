# Connecting Blender, Unity and Unreal Engine (optional)

ComfortableUI makes 3D models as **.glb** files in your `outputs/` folder. Blender, Unity, Unreal Engine, Godot and most 3D apps open them. None of the connections below is needed to use ComfortableUI — they let you send results straight into a 3D app, and let **your Claude** (the Claude desktop app) work inside that app.

In the app: **Create › 3D › Connect Blender, Unity or Unreal…**, or **Settings → Presets, Guide and 3D apps**. Each tab there has a **Copy a setup request for my Claude** button that asks your Claude to do the setup with you.

## What ComfortableUI itself needs
- **Hunyuan3D 2.0 or 2.1** — built into ComfyUI. Download it on the **Models** page (the download includes the BiRefNet background remover).
- Terrain needs nothing extra: a heightmap picture is turned into a landscape inside the app.

## Blender (free) — direct “Send to Blender”
1. Install [Blender](https://www.blender.org/download/) 3.0 or newer.
2. Get the **BlenderMCP** add-on: download `addon.py` from [github.com/ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp). In Blender: *Edit › Preferences › Add-ons › Install…*, choose `addon.py`, tick **Interface: Blender MCP**.
3. In Blender's 3D view press **N**, open the **BlenderMCP** tab, press **Connect to Claude**.
4. On a 3D result in ComfortableUI choose **Send to › Blender** — the model appears in your scene. (ComfortableUI talks to the add-on on `localhost:9876`.)
5. For Claude to control Blender too: install [uv](https://docs.astral.sh/uv/), then in the Claude desktop app open *Settings › Developer › Edit Config* and add under `mcpServers`:
   ```json
   "blender": { "command": "uvx", "args": ["blender-mcp"] }
   ```
   On Windows use `"command": "cmd", "args": ["/c", "uvx", "blender-mcp"]`. Restart Claude. Only run one copy of the server.

### Rigging characters and creatures
Choose **Send to › Rig it… (Blender)** on a character or creature. ComfortableUI copies step-by-step instructions for your Claude (Rigify meta-rig, automatic weights, FBX export). Paste them into the Claude desktop app with the Blender connection on.
Advanced, inside ComfyUI: the [ComfyUI-UniRig](https://github.com/PozzettiAndrea/ComfyUI-UniRig) add-on (UniRig / Make-It-Animatable) auto-rigs meshes; it needs its own model downloads.

## Unity
1. Unity 6 or newer with the **AI Assistant** package (*Window › Package Manager › Unity Registry*). Unity's official MCP server comes with it and needs a Unity AI trial or subscription.
2. Open your project, then *Edit › Project Settings › AI › Unity MCP*. Check the bridge is running and, under **Integrations**, choose **Claude Desktop › Configure**. Restart Claude.
3. For .glb files, install the `com.unity.cloud.gltfast` package (or convert to FBX in Blender).
4. In ComfortableUI choose **Send to › Unity** on a 3D result — a ready request is copied for your Claude.

## Unreal Engine
1. Unreal Engine **5.8+** includes an experimental **Unreal MCP**: *Edit › Plugins*, search “MCP”, enable it and restart the editor. Follow Epic's page *“Unreal MCP in Unreal Editor”* to connect Claude. On older versions, community servers such as [Unreal_mcp](https://github.com/ChiR24/Unreal_mcp) work.
2. Unreal's Interchange importer opens .glb directly (drag it into the Content Browser).
3. In ComfortableUI choose **Send to › Unreal Engine** on a 3D result — a ready request is copied for your Claude.

## Notes
- Hunyuan3D makes the **shape**; it isn't painted yet. Paint it in Blender (Texture Paint, or project the source picture), or ask your Claude in Blender to do it.
- The 3D viewer loads its library from the internet the first time it opens.
