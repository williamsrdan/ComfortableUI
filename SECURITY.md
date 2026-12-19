# ComfortableUI — what it can access, and how to check a copy

ComfortableUI is one file, `app/index.html`, installed as an app in the Claude desktop app. It asks Claude for **full access** because it has to start ComfyUI, download models and save your work on your own computer. This page lists everything that access is used for, so you, or your Claude, can check the code against it. The same list is at the very top of `app/index.html`.

Anthropic doesn't review apps before people install them, and Claude shows a warning when an app comes from someone else. That's working as it should. The checks below are how you decide for yourself.

## Websites it contacts, and why

| Address | When | Why |
|---|---|---|
| `127.0.0.1:8188` (or the address in Settings) | Always | Your own ComfyUI, which makes everything. |
| `huggingface.co` | When you download a model | The model files you pick on the Models page. |
| `civitai.com`, `civitai.red` | When you look up a model or LoRA | Finding it by its fingerprint: trigger words and licence. Your own Civitai key, if you added one, goes only there. |
| `raw.githubusercontent.com` | Update checks | The repository shown in Settings › Updates (official: `williamsrdan/ComfortableUI`). Nothing is installed until you press Update. |
| `cdn.jsdelivr.net` | When the 3D viewer opens | three.js 0.160.0. Each file is pinned by its SHA-384 in the page's import map, so a changed file would be refused. |
| `fonts.googleapis.com`, `fonts.gstatic.com` | Page load | Fonts. |
| `github.com`, `pypi.org` | Only when you press Install for a ComfyUI add-on | The add-on's code, then its Python requirements, installed through ComfyUI's own Python. |
| `html.duckduckgo.com`, `api.github.com`, `civitai.com` | Only when you ask the "What do I need?" assistant | Web, add-on and model searches for its answer. |
| Your cloud GPU, `api.comfy.org`, `fal.ai`, `replicate.com`, `higgsfield.ai`, or a service you add | Only if you set one up in Settings › Beyond this PC | Running jobs there and showing your balance. Each key is stored only in your settings on this PC and sent only to that service's own hosts, which are listed beside it. |

Paid and cloud options stay hidden until you set one up. Until then, everything runs on your PC.

## Folders it writes to

- **Your studio folder** (default `~/ComfortableUI`): `studio.json`, `settings.json`, `presets.json`, `guide/`, `outputs/`, `exports/`, `imports/`, `inputs/`, `memory/`, `loras.json`, `templates.json`, and `.tmp/` for scratch files it makes and removes.
- **ComfyUI's models folder:** only the downloads you start. **ComfyUI's input folder:** the files you send to a job.
- **ComfyUI's custom_nodes folder:** only when you press Install for an add-on.
- **`~/.comfortableui`** (Offline mode), and on Windows **`%LOCALAPPDATA%\ComfortableUI`** (the launcher scripts).
- **Desktop and Start-menu shortcuts:** only when you press a button that says so.

**Deleting:** what you delete in the app goes to the Trash or Recycle Bin. On its own it removes only its scratch files, preset backups beyond the newest 20, and an unfinished download it is replacing.

## Programs it starts

- **ComfyUI:** Comfy Desktop, or the start file you picked.
- **ComfyUI's own Python:** to run the app's small scripts (reading model files, audio checks, video export, the Offline helper).
- **curl:** downloads and the requests above.
- **PowerShell on Windows:** start-up, graphics-card info and shortcuts.
- **Smaller tools:** `nvidia-smi` or `/sys` files (graphics memory), `tar` (unpacking add-ons), and `ssh` (cloud GPU downloads, only if you set that up).
- **Blender or VoiceStudio:** only when you connect or install them.

It never asks Windows for administrator rights. It doesn't read your list of installed programs, browser data or passwords, or anything outside the folders above. To find ComfyUI, it asks only whether a program named ComfyUI or Comfy Desktop is running, and where it is installed.

## Check that your copy is the official one

1. On the GitHub release page, each file has a SHA-256 fingerprint.
2. Get the fingerprint of your copy:
   - **Windows (PowerShell):** `Get-FileHash .\app\index.html -Algorithm SHA256`
   - **macOS or Linux:** `shasum -a 256 app/index.html`
3. The two must match exactly. If they don't, don't install it: the file was changed after release.

The official repository is linked from williamsrdan.com, and the website is linked from the repository, so you can check one against the other.

## Optional: ask your Claude to review it first

The normal install message asks Claude to copy the file across unchanged, which uses very little of your plan's limit. If you'd like a review first, send this instead. A review reads much more of the file, so it uses more of your limit.

> Before installing, please review the attached app/index.html for me. (1) Work out its SHA-256 and tell me, so I can compare it with the release page. (2) Read the PERMISSIONS comment at the top of the file. (3) Search the code for every web address it contacts, every program it starts and every folder it writes or deletes in, and tell me anything that isn't in that list. (4) If it all matches, publish the file unchanged as an artifact I can install as an app; if not, stop and show me what differs.

## Reporting a problem

Please open an issue on the GitHub repository, or use its **Report a vulnerability** button (Security › Advisories) for anything that shouldn't be public.
