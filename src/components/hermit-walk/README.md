# Hermit Walk

Scroll-driven story section: the Hermit and a companion walk a winding route through an illustrated old town as the visitor scrolls past four steps. On the homepage (`#ask`) it tells the four guide features: bring someone along, set your pace, take a detour, ask the city. Built to be reused on destination pages with a different illustration.

| File | What it is |
|---|---|
| `hermit-walk.svg` | The illustration (generated, do not hand-edit). Also served as `/assets/img/hermit-walk.svg`. |
| `hermit-walk.js` | The component. Vanilla JS, no dependencies. The homepage inlines a copy in its page script. |
| `../../../tools/hermit_walk_art.py` | Generator for the SVG: city layout, route, stage markers, points of interest, the Hermit. |
| Styles | `src/css/site.css`, section "round 18: Hermit Walk" (`.walk-*` classes). |

## Markup

```html
<section id="ask" class="sec night walk" data-hermit-walk aria-labelledby="ask-h">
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
    <!-- texts drawn inside the art, so the build translates them with the page -->
    <span class="walk-l" data-k="short" hidden>Short</span> …
  </div>
</section>
```

The script finds every `[data-hermit-walk]` on its own (`HermitWalk.autoInit()`).

## How it behaves

| Topic | Behaviour |
|---|---|
| Scroll mapping | Step n starts at checkpoint 0n (the art's `.hw-cp[data-at]`), the last step ends at the route's end. Desktop: a scene starts when its step is centred. Phones: when the step comes into view under the pinned art, so the readable text always matches the scene. The end is reached before the list's end releases the pinned art. |
| Walking | Leg/arm cycle advances by distance walked, so no moonwalking. Stops when scrolling stops, reverses and turns around when scrolling up. |
| Story (homepage art) | 1: the companion waits on the route waving, a "+1" seat ticket pops, she joins and walks beside him. 2: at 02 three walks fan out (short teal, balanced red, full mustard) with labels, then clear. 3: the planned line runs straight on; they turn into the park past a bandstand, the planned line stays faded as the road not taken. 4: at the cathedral both look up, a "?" pops, then the answer. |
| Gestures | Pointing and looking up where the art asks for it (`data-act`), headphones go on during step 1, idle nods and glances when standing still, the companion waves while she waits. |
| Depth | Each walker is re-inserted among the town's objects by his ground position (painter's order), so he passes behind trees and in front of facades. |
| Camera | On small stages the view follows him; it moves with a composited CSS transform, not the viewBox (steady 60 fps). |
| Layout | ≥981px: steps left, art pinned right. ≤980px: art pinned under the header, steps scroll below it. |
| Reduced motion | He jumps between checkpoints; no walk cycle, waves, passers-by or camera drift. |
| No JavaScript | The `<img>` shows the whole route, all story markers and the Hermit at the start; the four steps are normal content. |
| Re-rendering | The live SVG sits in a shadow root on `.walk-art`, so the page runtime's morphing never resets it. |

## A destination version

1. Copy `tools/hermit_walk_art.py`, change the layout section (buildings, landmarks, `WAY` route points, `POIS`) and the output path.
2. Keep these hooks: `#hw-route`, `.hw-progress`, `.hw-objects` (children with `data-d`), `.hw-hermit` and its parts, optional `.hw-companion[data-join]`, `.hw-cp[data-at]` (one per step), `.hw-poi[data-at][data-span][data-act]`, `text[data-label]`.
3. Point the section's `<img src>` at the new SVG. The occlusion guard in the generator lowers or drops buildings that would hide the route, so check its printout.
