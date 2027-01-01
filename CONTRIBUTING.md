# Helping ComfortableUI along

Everyone who uses the app gets what goes into the official version, so that's the best place for a fix or a new idea. It also saves you from keeping a version of your own up to date.

## Something broke

**Settings › Credits › Report a problem** in the app gathers what's needed and shows it to you first. Paste it into a [new problem report](https://github.com/williamsrdan/ComfortableUI/issues/new?template=problem.md).

Many tools are marked **Not tested yet**. They're built and their wiring is checked, but nobody has run them with the real models. [app/TESTING.md](app/TESTING.md) lists them. "It worked" is as useful as "it didn't".

## It worked, or you have a question

Tell us in [Discussions](https://github.com/williamsrdan/ComfortableUI/discussions). Say what you tried and which graphics card you have.

## An idea

Look through [RELEASE-NOTES.md](RELEASE-NOTES.md) first: it lists what's coming. Then open a [new idea](https://github.com/williamsrdan/ComfortableUI/issues/new?template=idea.md). You don't need to know how it could be built.

## A change you've made

You don't have to be a programmer. Many changes start as "ask your Claude to change this in the app".

1. Try it on your own copy first, and say what you tried it on (graphics card, system).
2. Send the changed `app/index.html`, or a pull request, with a few words on what it does and why. One change at a time is much easier to take in.
3. Leave out anything personal: folders, names, keys, model lists. `python tools/privacy_scan.py .` finds most of it.

By sending a change you agree that it's shared under the same [license](LICENSE.txt) as the rest, and that it's yours to give. You're added to the [chain of credits](CREDITS.md) when it goes in.

Not everything can go in. The app stays free, works without a paid service, keeps people's files on their own computer, and keeps its two NSFW limits.

## Your own version

You're free to make one; the license says how. We ask, without requiring it, that you name it after what you added: **ComfortableUI + Weather Maps**, say. [RELEASING.md](RELEASING.md) has the steps.
