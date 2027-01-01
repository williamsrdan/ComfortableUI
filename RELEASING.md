# Releasing a new version of ComfortableUI

The app's **Settings → Updates** card reads two things from this GitHub repository:

- `version.json` on the `main` branch: `{"version": "1.2.0", "file": "app/index.html", "notes": "What's new, in a sentence or three"}`
- `app/index.html` on `main` (the new version), **and** `app/index.html` at the tag `v<old version>` (for example `v1.1.0`) — the version a user started from. Having that tag is what lets the app tell *your* changes from *theirs*, so every release needs one.

## The very first upload

1. On GitHub, make a new **public** repository called `ComfortableUI`, without a README. Under **Settings › General › Features**, tick **Discussions**.
2. Press **uploading an existing file** and drag in everything *inside* the `ComfortableUI` folder. The `.github` folder has to go too; if your computer hides it, turn on hidden files.
3. Open **Releases › Create a new release**. Under **Choose a tag**, type `v1.1.0` and press **Create new tag**. It must match `APP_VERSION` in the app.
4. Paste in `RELEASE-NOTES.md` and tick **Set as a pre-release**. GitHub adds a zip of the files by itself.
5. Add the SHA-256 of `app/index.html` to the notes (step 4 below).

## Steps for each release

0. Run the privacy scan with your own private terms file, kept outside this folder: `python tools/privacy_scan.py . --terms ../private-terms.txt` (names, project names, your own model and LoRA file names, one per line). It must say **Clean.**
1. In `app/index.html`, raise `const APP_VERSION='1.1.0'` to the new number (for example `1.2.0`).
2. Put the same number and a short note in `version.json`.
3. Commit, then tag the commit: `git tag v1.2.0 && git push && git push --tags`.
4. On the GitHub release page, list the SHA-256 of `app/index.html` (`Get-FileHash .\app\index.html -Algorithm SHA256`), so people can check their copy (see SECURITY.md).

Never delete old tags: someone still on 1.1.0 needs `v1.1.0` to update cleanly. If a tag is missing, the update still works, but every difference is shown for the user to choose.

## How the merge works

The app splits the page into pieces — each top-level function or constant in the code, each line of CSS, and the HTML between tags — and compares the user's copy, the version they started from, and the new release:

- changed only in the release → the release's piece is used;
- changed only by the user → the user's piece is kept;
- changed in both → shown side by side; the user picks (their own is selected to start with);
- something the user added that looks like a new official piece (similar code, similar name) → shown side by side with **Keep mine / Use official / Keep both**.

The merged file is saved in `~/ComfortableUI/updates/` with a copy of the official file and of the user's current version. An app can't replace itself, so the user pastes a ready-made request into Claude, which republishes their artifact with the merged file.

Keep the `data-cu` marks on the app's `<script>` and `<style>` tags: the updater uses them to read the running app's own code.

Keep the page's markup strict, so editors such as Visual Studio show no errors: give every attribute a value (`hidden=""`), write `&amp;` in links, close single tags (`<input />`), keep all `<style>` blocks in the head, and leave the `//<![CDATA[` and `//]]>` lines around the scripts.

## Your own version, or someone else's

People who change ComfortableUI and share their own version (as this one grew from Andy Lo's dashboard) publish it the same way: a GitHub repository with `version.json`, `app/index.html` and the `v<version>` tags.

The [LICENSE.txt](LICENSE.txt) asks four things of a version you share:

1. **Keep `LICENSE.txt`,** and the same text at the top of `app/index.html`.
2. **Keep the code open:** public, free, complete and readable, not minified.
3. **Add yourself to the credits** and keep everyone already there. Add an entry at the end of `CREDITS.md`, and one at the top of `const CHAIN=[` in `app/index.html`, which shows it in Settings › Credits. Say what you changed and link to the version you started from. A donation link is fine.
4. **Give it a name that shows it's yours,** so nobody takes it for an official release. And don't sell it.

It also makes two requests, which you're free to pass up: offer fixes and ideas to the official version first (see [CONTRIBUTING.md](CONTRIBUTING.md)), and name your version **ComfortableUI + what you added**, such as *ComfortableUI + Weather Maps*.

- **To make your copy update from your repository by default**, change `const UPD_DEF={repo:'…',branch:'main',path:'app/index.html'}` in `app/index.html` to your repository.
- **To follow someone else's version without changing code**, use Settings → Updates → *Where updates come from* → **Add another source…** and enter its name, repository, branch and app file. Saved sources stay in the list, and **Back to the official releases** is always there.

The app shows a source by its name ("Official ComfortableUI releases", or the name you gave it), not by its GitHub owner. To keep your own name out of the official address too, host the official repository under a GitHub organization (free to create, for example `ComfortableUI/ComfortableUI`) and point `UPD_DEF` there.
