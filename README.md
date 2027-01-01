# ComfortableUI

A friendly studio for making and editing AI pictures, video, music, voices, writing and 3D **on your own computer**, with your own [ComfyUI](https://github.com/comfyanonymous/ComfyUI). Free, with nothing locked.

> **Early pre-release, and we need your feedback.** A lot is built, but much of it hasn't been tried with the real AI models or on many computers. Expect rough edges, and keep your own copies of anything important. [TESTING.md](app/TESTING.md) says what's been checked and what hasn't.

![Create: one prompt box, with pictures, video, audio, text and 3D](docs/create.png)

## What it does

- **Create** pictures, video, music, voices, sound effects, writing and 3D, with the models you already have.
- **Edit** them in a picture editor with layers, a video timeline, a music editor, lip sync and audio tools.
- **Remember** your characters, places, poses and sounds, and call them with `@Name`.
- **Stories** for a whole book or video series, with pages, maps, family trees and book export.
- **Licence marks** that say whether you can sell what you make.
- **Local first.** Paid services stay hidden until you set one up yourself.

The full list is in [app/README.md](app/README.md).

![More tools, with the size and licence of each download](docs/more-tools.png)

## Install

You need **[ComfyUI](https://www.comfy.org/download)** and the **[Claude desktop app](https://claude.com/download)**, with a Claude plan that can publish artifacts.

1. **[Download ComfortableUI](https://github.com/williamsrdan/ComfortableUI/archive/refs/heads/main.zip)** (a zip) and extract it. Opening it without extracting won't work.
2. **Windows:** double-click **Install.bat** and follow the steps. **Mac or Linux:** see [Install by hand](app/README.md#any-system-by-hand).
3. In ComfyUI, **open a Build**. ComfortableUI can't connect until you do.

The app asks for full access to your computer, because it starts ComfyUI, downloads models and saves your work. Claude may warn you that someone else wrote it. That's a sensible warning: [SECURITY.md](SECURITY.md) lists everything the app can reach and how to check your copy. If you'd rather not allow it, or your Claude won't, **[Offline mode](app/offline/OFFLINE.md)** runs the local parts without Claude.

## Tell us how it goes

- **It worked, it didn't, or you have a question:** [Discussions](https://github.com/williamsrdan/ComfortableUI/discussions). Say what you tried and which graphics card you have. "It worked" helps as much as "it didn't".
- **Something broke:** in the app, press **Settings › Credits › Report a problem**, then paste it into a [new issue](https://github.com/williamsrdan/ComfortableUI/issues/new?template=problem.md).
- **An idea or a fix:** [CONTRIBUTING.md](CONTRIBUTING.md).

Answers can take a while, because this is one person's project.

## License and credits

Free to use, change and share, **but not to sell**. What you make with it is yours. If you share your own version, its code stays open and the credits stay in. The full terms are short: [LICENSE.txt](LICENSE.txt).

Made by **[WilliamsRDan](https://williamsrdan.com)**, together with Claude. It began as a rebuild of the dashboard in [Andy Lo's video](https://www.youtube.com/watch?v=DXOE3ul3v7k). Everyone else is in [CREDITS.md](CREDITS.md) and [app/README.md](app/README.md#credits).
