# Testing ComfortableUI (pre-release)

Thank you for trying it early. Things will break. What helps most is hearing how it fits **your** way of making things.

## First

1. **Install** with Install.bat (see START HERE.txt), and note anything confusing.
2. **Open a Build in ComfyUI.** Its opening screen asks which one (*Desktop*, a Cloud build…). ComfortableUI can't connect until you pick one.
3. **Does it know your computer?** The first time it connects, it names your graphics card and memory and suggests models. Is it right?

## Not tested for real yet

These were built from each maker's documents and checked with stand-ins. If you have what they need, you may be the first to try them:

Anything in the app with a **Not tested yet** mark belongs here too. "Checked" below means the app's side was tested and ComfyUI accepted the job, but no real model has finished it.

**Wants a big graphics card (16 GB or more is a fair guess)**
- Character swap from filmed footage, Copy the movement from a video, Dance to music, Move things along a path, See-through effect clip
- Remove something from a video, Make a video wider or taller
- Split into layers, Relight from another picture, 360° picture from words
- Lip sync with InfiniteTalk, Wan S2V, HuMo or LTX
- Training a LoRA for SDXL, FLUX, Z-Image or Qwen. Training itself ran start to finish on a tiny blank model, so the steps are right. How good the results are, nobody knows yet.

**May run on 8 GB, or slowly on less**
- New video from the lines or depth, Replace part of a video, and Move the camera into a picture, with the small Wan models
- **Longer clips** (2 to 8 parts): do faces and colours hold up from part to part?
- AI effects, Continue… and AI transition…
- Upscale with new detail (SeedVR2 3B), pictures and video
- ACE Music V1 Flash, and **Singer** with ACE-Step 1.5
- Training a LoRA for an SD 1.5 model at 512

**Should run on almost anything**
- **Find:** a sound, more like this, something you can see. **Captions** and **Cut by the words**. These were checked with stand-in models, so the real question is how well they hear and see.
- Depth map, Surface directions, Smoother motion
- Movement from poses, 360° pictures, project files and books work without a model and passed their tests. Try them with your own material.
- **Newer versions** on Models, with your own files.

**Everything else**
- **Subject tracking** (Editors › Video › Cut out › Subject): does it stay with the person?
- **Paid services** (Comfy partner services, fal.ai, Replicate, Higgsfield) and **a rented cloud GPU**. Start with something small and cheap, and compare the cost shown with what you were charged.
- **Most graphics cards, Macs and Linux.**
- **Updates**, until there have been two releases.

## Please try what you'd really use

- **Create:** a picture, a clip, music, a voice, some writing. Try **× 4**, then **List…** with three prompts.
- **Editors › Images:** change part of a picture, extend it, open it in **Layers…**
- **Editors › Video:** **Edit a video › Choose a video…**, then trim, add an effect, a title and music, remove the background, and export an MP4.
- **Pose…** on Create › Images: bend a figure and make a picture from it.
- **Memory:** a character called with `@Name`; a story with a few pages; a map with pins; **Check the facts** on a chapter and **Make a book…**
- **Music editor:** split a song into stems and shape their volume.
- **Offline mode:** close Claude, turn off Wi-Fi, and open **ComfortableUI Offline**. Tell us about anything that asks for the internet.
- **Settings › What do I need?** Ask for the models you'd want for your own work.

## When something goes wrong

1. **Can't connect?** Check that a Build is open in ComfyUI.
2. **Settings › Credits › Report a problem** gathers your setup and the last errors. It leaves out prompts, titles, folders and keys, and shows you everything before you copy it.
3. Paste it into a new issue on GitHub, or send it to WilliamsRDan. Add what you were doing and what you expected.

Wishes count too: missing models, steps you had to do by hand, things another tool does better.
