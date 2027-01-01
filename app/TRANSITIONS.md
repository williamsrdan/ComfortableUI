# Transitions

Transitions are small JSON files. In **Editors › Video**, open the **Transitions** tab (next to Media, above the media list) and drop a file in, or click to import it. Imported transitions appear in every clip's transition menu.

## Make one with Claude

Press **Copy transition guide for Claude**, paste it into any Claude chat, describe the effect you want, and save Claude's reply as `something.json`.

## How they work

During a transition the outgoing clip **a** and the incoming clip **b** are both drawn, with b on top. `p` runs from 0 to 1 over the transition. Each property is a small maths expression of `p`.

```json
{
  "comfortableui_transition": 1,
  "name": "Slide up",
  "duration": 0.6,
  "color": "#000000",
  "a": { "opacity": "1-p" },
  "b": { "y": "1-easeOut(p)" },
  "mask": { "type": "none" }
}
```

| Field | Meaning |
|---|---|
| `duration` | Default length in seconds (0.1–5). Users can change it per clip. |
| `color` | Optional colour shown behind both clips (a dip to black or white). |
| `a`, `b` | `opacity`, `scale`, `x`, `y` for the outgoing and incoming clip. Left out = normal (1, 1, 0, 0). `x`/`y` are fractions of the frame (x 1 = one frame width right). |
| `mask` | Reveals `b` through a shape: `type` is `none`, `wipe`, `iris` or `split`; `angle` (wipe only, degrees; 0 = left→right); `softness` 0.001–1; `progress` expression (0 = hidden, 1 = fully shown); `invert`. |

Expressions may use `p`, numbers, `+ - * / ^ ( )`, `pi`, and `min max abs sin cos sqrt pow floor clamp(x,lo,hi) mix(a,b,t) step(edge,x) smooth(t) easeIn(t) easeOut(t) easeInOut(t)`. Anything else is rejected when the file is imported.

At the very start of the main video track, the transition fades in from black; at the end of the last clip, it fades out to black. On overlay and text tracks, clips fade in and out over what's underneath.
