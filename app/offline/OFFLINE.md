# ComfortableUI Offline

Use ComfortableUI with no internet and without the Claude app. Everything you make on your own PC still works; only the parts Claude writes are switched off.

## Starting it

- **Windows:** double-click **ComfortableUI Offline** on your desktop (Install.bat offers to add it), or `ComfortableUI Offline.bat` in this folder.
- **macOS / Linux:** double-click `ComfortableUI Offline.command` in this folder (or run it from a terminal).

It starts ComfyUI if it isn't running (Windows), then opens ComfortableUI in its own window. Open a Build in ComfyUI as usual — ComfortableUI connects by itself when ComfyUI is ready.

## What works and what doesn't

| Works offline | Needs Claude (and internet) |
|---|---|
| Pictures, video, music, voice (VoiceStudio) and 3D on your PC | Claude-written text (pick **This PC** for Text instead) |
| All the editors, Memory, presets, Monitor, terrain, character sheets | The Claude assistant in the Video editor |
| Text with a local model in ComfyUI | “What do I need?” in Settings |
| The Guide's built-in pages and any pages you saved | New Guide pages, and “Ask Claude” for presets |
| The 3D viewer (its code comes with this folder) | — |

Model downloads and update checks work in offline mode whenever the internet happens to be there.

## Your work is the same in both

Offline mode uses the same studio folder (`~/ComfortableUI` unless you moved it), so projects, results, Memory, presets and settings are shared. Each time you open ComfortableUI in Claude, it saves a copy of that exact version for offline use (in `~/.comfortableui/offline/`) and notes where your studio folder and ComfyUI's Python are — so the offline window always matches the version you last used in Claude. **Settings → Offline mode → Save offline copy now** does it on demand.

The window remembers its own settings (skin, open tabs) separately from the Claude app's window; your work itself is shared.

## How it works (and why it's safe)

`cui_offline.py` is a small helper that runs with ComfyUI's own Python (nothing to install). It serves the ComfortableUI page to an app-style Edge or Chrome window and does the jobs the Claude desktop app normally does for it: reading and saving files, running ComfyUI's tools, opening folders, and the Recycle Bin.

- It only listens on your own PC (`127.0.0.1`), never the network.
- Every request must carry a random key that is made fresh each time it starts and only ever placed in the page it serves, so other websites open in your browser can't use it.
- It stops by itself about a minute after you close the window.

If something goes wrong, `~/.comfortableui/offline.log` has notes.
