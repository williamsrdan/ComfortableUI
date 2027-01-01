# Skins

A skin is a small JSON file. Drop it on **Settings → Appearance** (or anywhere on the Settings page) to add and switch to it. *Save this skin as a file* writes the current one to `~/ComfortableUI/skins`.

## Make one with Claude

Press **Copy skin guide for Claude** in Settings → Appearance, paste it into any Claude chat, replace the line *“The look I want: …”* with your idea, and send. Save Claude's reply as `something.json` and drag it in.

## Format

```json
{
  "comfortableui_skin": 1,
  "name": "Ocean",
  "mode": "dark",
  "vars": {
    "bg": "#06121f", "panel": "#0b1c2e", "panel2": "#10263b", "line": "#1d3a55",
    "ink": "#e4f2ff", "mute": "#98b4cc", "faint": "#62809a",
    "acc": "#2ec4ff", "acc2": "#2ec4ff26",
    "ok": "#3fd69b", "warn": "#f2c14e", "bad": "#ff6b6b", "blue": "#8fa8ff",
    "btn": "#e4f2ff", "btnink": "#06121f"
  },
  "font": "\"Segoe UI\", system-ui, sans-serif",
  "mono": "Consolas, ui-monospace, monospace",
  "css": ".card{border-radius:14px}"
}
```

| Key | Used for |
|---|---|
| `bg` | Page background |
| `panel` | Cards and header |
| `panel2` | Inputs, inner boxes, empty media |
| `line` | Borders and dividers |
| `ink` | Main text |
| `mute` | Secondary text |
| `faint` | Hints and captions |
| `acc` | Accent: primary buttons, “needs you”, playhead |
| `acc2` | Accent tint for hovers and drop targets (acc at 12–20% opacity) |
| `ok` / `warn` / `bad` | Ready, waiting, error |
| `blue` | Video clips on the timeline |
| `btn` / `btnink` | Primary button background and text |

- Colours can be any CSS colour. Missing keys fall back to the Dark or Light skin, depending on `mode`.
- `mode` is `dark` or `light` (it sets the colour of scrollbars and form controls).
- `font` and `mono` should name fonts already installed on the computer.
- `css` is optional extra CSS. `@import` and web `url(...)` are removed for safety.
- Aim for at least 7:1 contrast for `ink` on `bg`/`panel` and 4.5:1 for `mute` and `btnink`.
