# ComfortableUI 1.1.0, first public pre-release

A friendly studio for making and editing AI pictures, video, music, voices, writing and 3D on your own computer, with your own [ComfyUI](https://github.com/comfyanonymous/ComfyUI). Free, with nothing locked. You may use, change and share it, but not sell it. If you share your own version, its code stays open and the credits stay in. What you make with it is yours. Everything runs on your PC unless you choose to connect a paid service.

**This is an early version.** It has been used on very little hardware so far. The installer was last run from start to finish on December 18, with an earlier build, so please say if it trips you up. Expect rough edges, and keep your own copies of anything important.

## What's in it

- **Create:** pictures, video, music, voices, sound effects, writing and 3D, with the models you already have.
- **Editors:** change or extend a picture, layers, a video timeline with effects, captions, search inside a clip and background removal, music stems, lip sync, character swap, upscaling and audio tools.
- **More tools:** depth maps, relighting, smoother motion, removing things from video, movement from poses, 360° pictures, training a LoRA and more.
- **Memory:** characters, places, props, poses, sounds and rules you call with `@Name`, and Stories for whole book or video series, with pages, maps, family trees, a fact check, and books as EPUB or Word.
- **Licences:** a mark on every model and result says whether you can sell what you make.

## Not tested on real hardware yet

We'd rather show you what's in the works than hide it. These are built, but they need more computer than we have, so your report may be the first. They're marked **Not tested yet** in the app, and [app/TESTING.md](app/TESTING.md) says what each one needs.

- Most of **Editors › More tools**
- Character swap, AI effects, AI transitions, longer clips and lip sync on a graphics card that can run them
- Training a LoRA with a real model
- Captions, and finding a sound or a sight in a clip, with the real models
- Following a subject through a clip
- Paid services and rented cloud GPUs. Check the cost on the service's own page, too
- Most graphics cards, macOS and Linux
- Updating from inside the app

## Install

[Download the zip](https://github.com/williamsrdan/ComfortableUI/archive/refs/heads/main.zip), extract it, and double-click **Install.bat**. On a Mac or Linux, follow `app/README.md`. You need the Claude desktop app and ComfyUI.

The app asks Claude for full access to your computer, because it starts ComfyUI, downloads models and saves your work. [SECURITY.md](SECURITY.md) lists everything it can reach and how to check your copy.

## Not in yet

Changing one voice into another, voices without VoiceStudio, other languages, a timeline inside a timeline, and a monthly limit for paid services.

## Tell us what happens

Tell us in [Discussions](https://github.com/williamsrdan/ComfortableUI/discussions): what you tried, whether it worked, and which graphics card you have. "It worked" helps as much as "it didn't". For something that broke, **Settings › Credits › Report a problem** gathers what's needed for an [issue](https://github.com/williamsrdan/ComfortableUI/issues), and shows it to you first. Ideas and fixes are welcome for the official version, and [CONTRIBUTING.md](CONTRIBUTING.md) says how.

`app/index.html` SHA-256: `43d1b08f1f948bc9954e4462d63db69d5b368d73e92a5b4290f7fe13b975c1c0`
