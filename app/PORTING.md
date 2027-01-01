# Running ComfortableUI with a different AI (not Claude)

ComfortableUI is built for Claude and runs best inside the Claude desktop app. If you want to use it with another AI chat or model, give your AI this file **and** `index.html`, and ask it to make the changes below. Everything else — ComfyUI, models, your projects, presets and files — stays the same.

## What depends on Claude (only two things)

### 1. The desktop bridge: `claude.use("desktop")`
The app is a single web page. The Claude desktop app gives it a `desktop` object for files, programs and the window. Another host must supply an object with the same shape (all calls return Promises):

- `fs`: `readFile(path, "utf8"|"base64")` (no encoding → Uint8Array), `writeFile(path, data, "utf8"|"base64")`, `mkdir(path,{recursive})`, `exists(path)`, `readdir(path)` → `[{name,isFile,isDirectory}]`, `stat(path)` → `{size,mtimeMs,isFile,isDirectory}`, `rename(a,b)`, `copyFile(a,b)`, `rm(path,{recursive,force})`
- `childProcess.exec(command,{timeout,cwd,env})` → `{stdout,stderr,code}`; `childProcess.spawn(cmd,args,{cwd,env,shell})` → object with `stdout.on('data')`, `stderr.on('data')`, `on('exit'|'close'|'error')`, `kill()`
- `shell.showItemInFolder(path)`, `shell.trashItem(path)`, `shell.openPath(path)`
- `os.platform()`, `os.homedir()`
- `permissions.state("full-access")` / `permissions.request(["full-access"])` → return `"granted"`
- Optional (can be stubs): `Menu.popup(items)`, `window.setOptions(opts)`, `app.dock.setIcon(png)`, `install.state()` → `"installed"`

**Easiest route:** wrap `index.html` in a small desktop shell (Electron or Tauri) or a local Node/Python helper server, and add near the top of the page:
```js
window.claude = { use: async name => name === "desktop" ? myDesktopBridge : name === "sample" ? mySample : null };
```
The app also needs to reach ComfyUI at `http://127.0.0.1:8188`; it does this with `curl` through `childProcess`, so no browser network permissions are needed.

### 2. The AI calls: `claude.use("sample")`
The app asks the AI through one function, `sample(messages, options)`:
- `messages`: `[{role:"user"|"assistant", content:"text"}]`
- `options.tools`: `[{name, description, inputSchema, execute: async args => result}]` — the AI may call tools; run `execute`, send the JSON result back to the model, repeat until it answers in text
- `options.onText({text})`: called with the text so far while streaming
- `options.signal` (AbortSignal), `options.images` (data URLs, for vision), `options.modelTier` ("quick" | "default" | "complex" — map to your small/medium/large model), `options.cache`
- returns `{text}`

Write `mySample` on top of your AI's API (OpenAI-compatible, Gemini, Mistral, a local Ollama or LM Studio server…) with tool calling. If your model can't call tools, the Advisor, Prompt guide research and the Video editor assistant won't work, but writing (Create › Text) still will.

Features that use `sample`: Create › Text (when “Claude” is picked), Settings › What do I need? (advisor with search tools), Prompt guide pages, Presets › Ask to fill a list, Video editor › assistant, AI text graphics wording. Without any AI, the app still makes images, video, music, voice and 3D through ComfyUI and VoiceStudio.

## Wording to change
- Labels that say “Claude” (engine name `ENG.claude`, “Ask Claude…”, “Copy request for my Claude”) → your AI's name.
- `Install.bat` / `scripts/*.ps1` look for and start the Claude desktop app — point them at your shell instead.
- `START HERE.txt` and `README.md` install steps.

## Keep these as they are
- The studio folder files (`studio.json`, `presets.json`, `settings.json`, `guide/`, `outputs/`, `exports/`). Only add fields; never rename or reset them.
- All ComfyUI workflow builders (`graph…` functions) — they don't depend on the AI.

## A request you can paste into your AI
> I'm attaching `index.html` (ComfortableUI, a single-page app built for the Claude desktop app) and `PORTING.md`. Please make it run with **[your AI / host]**: add a `window.claude` shim at the top of the page that provides the `desktop` bridge and a `sample()` function exactly as PORTING.md describes, using **[your API / local server]**, and change the user-facing “Claude” wording to **[name]**. Don't change anything else, and keep every data file format the same. Then tell me how to run it.

## A working example

`offline/cui_offline.py` is a complete stand-in for the Claude desktop bridge (files, running programs, opening folders, the Recycle Bin), used by ComfortableUI Offline. If you port ComfortableUI to another AI, you can serve the page the same way and only add your AI for the Claude-written features.
