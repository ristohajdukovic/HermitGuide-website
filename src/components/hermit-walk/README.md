# Hermit Walk

Scroll-driven story section: the Hermit walks a winding route through an illustrated old town as the visitor scrolls past four steps. Used on the homepage (`#walk`). Built to be reused on destination pages with a different illustration.

| File | What it is |
|---|---|
| `hermit-walk.svg` | The illustration (generated, do not hand-edit). Also served as `/assets/img/hermit-walk.svg`. |
| `hermit-walk.js` | The component. Vanilla JS, no dependencies. The homepage inlines a copy in its page script. |
| `../../../tools/hermit_walk_art.py` | Generator for the SVG: city layout, route, stage markers, points of interest, the Hermit. |
| Styles | `src/css/site.css`, section "round 18: Hermit Walk" (`.walk-*` classes). |

## Markup

```html
<section id="walk" class="sec night walk" data-hermit-walk aria-labelledby="walk-h">
  <div class="wrap">
    …heading…
    <div class="walk-grid">
      <div class="walk-stage"><div class="walk-art" id="walk-art">
        <img src="/assets/img/hermit-walk.svg" alt="…" width="1100" height="900" loading="lazy" decoding="async">
      </div></div>
      <ol class="walk-steps">
        <li class="walk-step"><span class="mono walk-n">01</span><h3 class="serif walk-t">…</h3><p>…</p></li>
        … 4 steps …
      </ol>
    </div>
  </div>
</section>
```

The script finds every `[data-hermit-walk]` on its own (`HermitWalk.autoInit()`).

## How it behaves

| Topic | Behaviour |
|---|---|
| Scroll mapping | Step centres are the knots: step 1 → checkpoint 01 (route 0), step 2 → 02 (0.25), step 3 → 03 (0.5), step 4 → 04 (0.75). The café (1.0) is reached before the end of the list releases the pinned art. |
| Walking | Leg/arm cycle advances by distance walked, so no moonwalking. Stops when scrolling stops, reverses and turns around when scrolling up. |
| Gestures | Points and looks up at story stops, looks back at details, puts the headphones on during step 1, holds a coffee at the end, idle nods and glances when standing still. |
| Depth | The Hermit is re-inserted among the town's objects by his ground position (painter's order), so he passes behind trees and in front of facades. |
| Camera | On small stages the view follows him; it moves with a composited CSS transform, not the viewBox (steady 60 fps). |
| Layout | ≥981px: steps left, art pinned right. ≤980px: art pinned under the header, steps scroll below it. |
| Reduced motion | He jumps between checkpoints; no walk cycle, waves, passers-by or camera drift. |
| No JavaScript | The `<img>` shows the whole route, all story markers and the Hermit at the start; the four steps are normal content. |
| Re-rendering | The live SVG sits in a shadow root on `.walk-art`, so the page runtime's morphing never resets it. |

## A destination version

1. Copy `tools/hermit_walk_art.py`, change the layout section (buildings, landmarks, `WAY` route points, `POIS`) and the output path.
2. Keep these hooks: `#hw-route`, `.hw-progress`, `.hw-objects` (children with `data-d`), `.hw-hermit` and its parts, `.hw-cp[data-at]`, `.hw-poi[data-at][data-span][data-act]`.
3. Point the section's `<img src>` at the new SVG. The occlusion guard in the generator lowers or drops buildings that would hide the route, so check its printout.
