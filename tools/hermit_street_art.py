#!/usr/bin/env python3
"""Generate the Hermit Walk street (Task 06): a side-view, city-independent European old-town street the Hermit walks
along while the visitor scrolls. One continuous journey with four moments:

  01 bring someone along  a companion waits by the fountain, waves, and walks along with her own headphones
  02 set your pace        they stop at a café; a small pause card shows three narration lengths (short, balanced, full)
  03 take a detour        the planned line runs straight on; they turn through a garden gate into a park past a bandstand
  04 ask the city         in front of a domed building the Hermit looks up, a question bubble, then an answer

No prices, durations, entitlements or city names in the art. Same palette, outline style and figures as the town
illustration (tools/hermit_walk_art.py, tools/hermit_figures.py).

Hooks the component reads (src/components/hermit-walk/hermit-walk.js): #hw-route, .hw-progress, .hw-objects (children
with data-d = ground y, back to front), .hw-hermit, .hw-companion[data-join], .hw-cp[data-at][data-still][data-hold],
.hw-poi[data-at][data-span][data-act], text[data-label]; svg[data-w data-h data-ground data-persp].

Usage: python3 tools/hermit_street_art.py [--out PATH]   (default: src/components/hermit-walk/hermit-walk.svg)"""
import argparse, math, random
from pathlib import Path
from hermit_figures import hermit, companion

W, H = 3400, 600
BY = 440            # base line of the back row of buildings
WY = 458            # where the walkers' feet are on the back pavement
CURB, FRONT = 472, 544
rnd = random.Random(6)

NAVY, CREAM, PAPER, MUST, RED, REDINK, TEAL = '#1B2440', '#FBF6EC', '#F3E8D4', '#E9B24C', '#D2452F', '#C13F29', '#2C8A74'
GROUND, STREET, PLAZA, GRASS, GRASS_D = '#EADBBF', '#E2CFAA', '#EDE0C4', '#CFD6B4', '#B9C49B'
FACADES = ['#FBF6EC', '#F4E2BC', '#F0D6C6', '#E3E6D6', '#F2E6CF', '#EBD9B8']
ROOFS = ['#C3593E', '#A94A33', '#4A5578']
COPPER, WIN, SKY_FAR = '#5FA48C', '#2E3A5E', '#E6D8BD'
L = 'class="l"'

objects, ground, far, overlay = [], [], [], []


def add(d, svg):
    objects.append((d, svg))


def shade(hexc, f):
    c = [max(0, min(255, int(int(hexc[i:i + 2], 16) * f))) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(c)


def rect(x, y, w, h, fill, extra='', line=True):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {L if line else ""} {extra}/>'


def poly(pts, fill, extra='', line=True):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" {L if line else ""} {extra}/>'


# ------------------------------------------------------------------ building blocks (elevation)
def window(x, y, w, h, arch=False, shutters=None, box=False):
    s = ''
    if shutters:
        s += rect(x - w * .42, y, w * .38, h, shutters, 'stroke-width=".6"') + rect(x + w + w * .04, y, w * .38, h, shutters, 'stroke-width=".6"')
    if arch:
        s += f'<path d="M{x:.1f} {y + h:.1f}v{-(h - w / 2):.1f}a{w / 2:.1f} {w / 2:.1f} 0 0 1 {w:.1f} 0v{h - w / 2:.1f}z" fill="{WIN}" {L}/>'
    else:
        s += rect(x, y, w, h, WIN)
        s += f'<path d="M{x + w / 2:.1f} {y:.1f}v{h:.1f}M{x:.1f} {y + h * .42:.1f}h{w:.1f}" stroke="{CREAM}" stroke-opacity=".55" stroke-width="1.2"/>'
    s += rect(x - 2, y + h, w + 4, 3, CREAM, 'stroke-width=".6"')
    if box:
        s += rect(x - 1, y + h + 3, w + 2, 5, '#7A5236', '', False) + ''.join(
            f'<circle cx="{x + 3 + k * (w - 6) / 3:.1f}" cy="{y + h + 2:.1f}" r="2.6" fill="{RED if k % 2 else MUST}"/>' for k in range(4))
    return s


def roof(x, w, top, kind, col):
    if kind == 'gable':
        return poly([(x - 6, top), (x + w / 2, top - w * .42), (x + w + 6, top)], col)
    if kind == 'mansard':
        s = poly([(x - 6, top), (x + 10, top - 38), (x + w - 10, top - 38), (x + w + 6, top)], col)
        n = max(1, int(w // 56))
        for k in range(n):
            dx = x + w * (k + 1) / (n + 1)
            s += (rect(dx - 8, top - 30, 16, 20, CREAM, 'stroke-width=".6"') + poly([(dx - 11, top - 30), (dx, top - 40), (dx + 11, top - 30)], shade(col, .85), 'stroke-width=".6"')
                  + rect(dx - 4, top - 25, 8, 12, WIN, '', False))
        return s
    if kind == 'step':
        n, s = 4, ''
        for k in range(n):
            s += rect(x + k * w / (2 * n), top - (k + 1) * 14, w - k * w / n, 14, col if k == 0 else shade(col, 1.0), 'stroke-width=".6"')
        return s
    return rect(x - 5, top - 10, w + 10, 10, shade(col, 1.1))   # flat with cornice


def chimney(x, y, col):
    return rect(x, y - 24, 12, 24, shade(col, .9)) + rect(x - 2, y - 27, 16, 4, shade(col, .75), 'stroke-width=".6"')


def awning(x, w, y, col):
    stripes = ''.join(f'<path d="M{x + k * 14:.1f} {y:.1f}h7l-1 16h-7z" fill="{CREAM}" opacity=".9"/>' for k in range(int(w // 14) + 1) if x + k * 14 + 7 <= x + w)
    scallop = ''.join(f'<path d="M{x + k * 14:.1f} {y + 16:.1f}q7 7 14 0" fill="{col}" {L}/>' for k in range(int(w // 14)))
    return f'<g>{poly([(x, y), (x + w, y), (x + w + 4, y + 16), (x - 4, y + 16)], col)}{stripes}{scallop}</g>'


def sign(x, y, icon):
    """a hanging shop sign with a picture, no words (city-independent, nothing to translate)"""
    s = f'<path d="M{x:.1f} {y:.1f}h22" stroke="{NAVY}" stroke-width="1.6"/><path d="M{x + 6:.1f} {y:.1f}v5M{x + 18:.1f} {y:.1f}v5" stroke="{NAVY}" stroke-width=".9"/>'
    s += f'<circle cx="{x + 12:.1f}" cy="{y + 17:.1f}" r="12" fill="{MUST}" {L}/>'
    cx, cy = x + 12, y + 17
    if icon == 'cup':
        s += f'<path d="M{cx - 6:.1f} {cy - 3:.1f}h10v5a5 5 0 0 1 -10 0z" fill="{CREAM}" stroke="{NAVY}" stroke-width="1"/><path d="M{cx + 4:.1f} {cy - 1:.1f}a2.4 2.4 0 0 1 0 4" fill="none" stroke="{NAVY}" stroke-width="1"/>'
    elif icon == 'book':
        s += f'<path d="M{cx:.1f} {cy - 5:.1f}q-4 -2 -8 0v10q4 -2 8 0q4 -2 8 0v-10q-4 -2 -8 0zv10" fill="{CREAM}" stroke="{NAVY}" stroke-width="1"/>'
    elif icon == 'key':
        s += f'<circle cx="{cx - 3:.1f}" cy="{cy:.1f}" r="3.4" fill="none" stroke="{NAVY}" stroke-width="1.6"/><path d="M{cx:.1f} {cy:.1f}h7v3M{cx + 4:.1f} {cy:.1f}v2.4" fill="none" stroke="{NAVY}" stroke-width="1.6"/>'
    elif icon == 'bread':
        s += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="7" ry="4.4" fill="#D9A25E" stroke="{NAVY}" stroke-width="1"/><path d="M{cx - 3:.1f} {cy - 3:.1f}l-1.5 5M{cx + 1:.1f} {cy - 4:.1f}l-1.5 6M{cx + 4.4:.1f} {cy - 3:.1f}l-1.5 5" stroke="{NAVY}" stroke-width=".8"/>'
    return s


def house(x, w, h, col, roofk='gable', rcol=None, floors=None, shop=None, chimney_at=None, arch=False, shutters=None, balcony=False, boxes=False):
    """a narrow town house standing on the back pavement; shop = (awning colour, sign icon) or None"""
    rcol = rcol or rnd.choice(ROOFS)
    top = BY - h
    s = rect(x, top, w, h, col)
    s += rect(x - 3, top - 4, w + 6, 6, shade(col, .92), 'stroke-width=".6"')   # cornice
    floors = floors or max(2, int((h - 66) // 52))
    cols = max(2, int(w // 42))
    gap = w / cols
    for f in range(floors):
        y = top + 18 + f * ((h - 84) / floors)
        for c in range(cols):
            ww = min(20, gap * .5)
            s += window(x + gap * c + (gap - ww) / 2, y, ww, 30, arch=arch and f == 0, shutters=shutters if f > 0 else None, box=boxes and f == floors - 1)
    if balcony:
        y = top + 18 + 1 * ((h - 84) / floors) + 34
        s += rect(x + w * .2, y, w * .6, 3, NAVY, '', False) + ''.join(f'<path d="M{x + w * .2 + k * 6:.1f} {y:.1f}v-12" stroke="{NAVY}" stroke-width="1.1"/>' for k in range(int(w * .6 / 6) + 1)) + rect(x + w * .2, y - 13, w * .6, 2, NAVY, '', False)
    # ground floor: a shop front or a door with two windows
    gy = BY - 60
    s += rect(x, gy - 4, w, 4, shade(col, .88), 'stroke-width=".6"')
    if shop:
        acol, icon = shop
        s += rect(x + 8, gy + 8, w - 40, 46, WIN) + f'<path d="M{x + 8 + (w - 40) / 2:.1f} {gy + 8:.1f}v46" stroke="{CREAM}" stroke-opacity=".5" stroke-width="1.2"/>'
        s += rect(x + w - 28, gy + 12, 20, 48, shade(col, .55)) + f'<circle cx="{x + w - 12:.1f}" cy="{gy + 38:.1f}" r="1.4" fill="{MUST}"/>'
        s += awning(x + 4, w - 8, gy - 2, acol)
        if icon:
            s += sign(x + w - 6, gy - 30, icon)
    else:
        dw = 22
        s += f'<path d="M{x + w / 2 - dw / 2:.1f} {BY:.1f}v-38a{dw / 2:.1f} {dw / 2:.1f} 0 0 1 {dw:.1f} 0v38z" fill="{shade(rnd.choice(["#7A5236", "#4A5578", "#2C6A5C"]), 1)}" {L}/>'
        s += f'<path d="M{x + w / 2:.1f} {BY - 46:.1f}v46" stroke="{NAVY}" stroke-opacity=".35"/>'
        for side in (-1, 1):
            s += window(x + w / 2 + side * (w / 4 + 4) - 9, gy + 14, 18, 28, arch=arch)
    s += rect(x, BY - 6, w, 6, shade(col, .8), 'stroke-width=".6"')   # plinth
    s += roof(x, w, top - 4, roofk, rcol)
    if chimney_at is not None:
        s = chimney(x + w * chimney_at, top - (w * .42 * .55 if roofk == 'gable' else 30), rcol) + s
    return s


def tower(x, w, h, col):
    top = BY - h
    s = rect(x, top, w, h, col)
    for k in range(4):
        y = top + 54 + k * (h - 120) / 4
        s += window(x + w / 2 - 8, y, 16, 34, arch=True)
    cx, cy = x + w / 2, top + 26
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="{CREAM}" {L}/><path d="M{cx:.1f} {cy:.1f}v-9M{cx:.1f} {cy:.1f}l6 3" stroke="{NAVY}" stroke-width="1.6" stroke-linecap="round"/>'
    s += rect(x - 4, top - 6, w + 8, 8, shade(col, .9), 'stroke-width=".6"')
    s += poly([(x - 2, top - 6), (cx, top - 120), (x + w + 2, top - 6)], '#4A5578')
    s += f'<path d="M{cx:.1f} {top - 120:.1f}v-12" stroke="{MUST}" stroke-width="2.4"/><circle cx="{cx:.1f}" cy="{top - 135:.1f}" r="4" fill="{MUST}" {L}/>'
    return s


def domed_building(x, w):
    """the end of the walk: a domed building with a portico (generic, no particular city)"""
    h = 214
    top = BY - h
    col = '#F2E6CF'
    cx = x + w / 2
    s = ''
    # dome on a drum
    s += rect(cx - 96, top - 70, 192, 70, '#EBD9B8')
    for k in range(6):
        s += window(cx - 80 + k * 30, top - 56, 12, 34, arch=True)
    s += f'<path d="M{cx - 104:.1f} {top - 70:.1f}a104 96 0 0 1 208 0z" fill="{COPPER}" {L}/>'
    s += ''.join(f'<path d="M{cx + dx:.1f} {top - 70:.1f}q{dx * .25:.1f} -62 {-dx:.1f} -92" fill="none" stroke="{NAVY}" stroke-opacity=".3" stroke-width="1.2"/>' for dx in (-66, -33, 33, 66))
    s += rect(cx - 13, top - 190, 26, 26, '#EBD9B8') + f'<path d="M{cx - 17:.1f} {top - 190:.1f}a17 15 0 0 1 34 0z" fill="{COPPER}" {L}/>'
    s += f'<path d="M{cx:.1f} {top - 205:.1f}v-12" stroke="{MUST}" stroke-width="2.6"/><circle cx="{cx:.1f}" cy="{top - 220:.1f}" r="5" fill="{MUST}" {L}/>'
    # body with two wings
    s += rect(x, top, w, h, col)
    s += rect(x - 6, top - 8, w + 12, 10, shade(col, .9))
    for k in range(int(w // 46)):
        wx = x + 18 + k * 46
        if abs(wx + 9 - cx) < 120:
            continue
        s += window(wx, top + 34, 18, 38, arch=True) + window(wx, top + 104, 18, 38)
    # portico: steps, columns, pediment
    s += rect(cx - 120, BY - 10, 240, 10, '#E3D2AE') + rect(cx - 108, BY - 18, 216, 8, '#EBDDBD')
    for k in range(6):
        s += rect(cx - 100 + k * 38, top + 40, 14, h - 58, CREAM) + rect(cx - 103 + k * 38, top + 36, 20, 6, shade(col, .9), 'stroke-width=".6"')
    s += poly([(cx - 122, top + 38), (cx, top - 30), (cx + 122, top + 38)], '#EBD9B8')
    s += poly([(cx - 96, top + 30), (cx, top - 14), (cx + 96, top + 30)], '#E3D0AA', 'stroke-width=".6"')
    s += f'<circle cx="{cx:.1f}" cy="{top + 12:.1f}" r="9" fill="{MUST}" {L}/>'
    s += f'<path d="M{cx - 16:.1f} {BY - 18:.1f}v-64a16 16 0 0 1 32 0v64z" fill="#7A5236" {L}/>'
    return s


def lamp(x, y):
    return (f'<g><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="7" ry="2.4" fill="{NAVY}" opacity=".14"/><path d="M{x:.1f} {y:.1f}v-104" stroke="{NAVY}" stroke-width="3.2"/>'
            f'<path d="M{x - 5:.1f} {y:.1f}h10" stroke="{NAVY}" stroke-width="4"/>'
            f'<path d="M{x - 8:.1f} {y - 104:.1f}h16l-3 -16h-10z" fill="{MUST}" {L}/><path d="M{x - 9:.1f} {y - 120:.1f}h18l-9 -7z" fill="{NAVY}"/></g>')


def tree(x, y, r=26, h=64, tone=0):
    c1, c2 = ('#3F8B6F', '#2C7A5F') if tone == 0 else ('#5E9B6A', '#4A855A')
    return (f'<g><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * .7:.1f}" ry="{r * .18:.1f}" fill="{NAVY}" opacity=".14"/>'
            f'<path d="M{x:.1f} {y:.1f}v{-h * .55:.1f}" stroke="#7A5236" stroke-width="5"/>'
            f'<circle cx="{x:.1f}" cy="{y - h:.1f}" r="{r:.1f}" fill="{c1}" {L}/><circle cx="{x + r * .32:.1f}" cy="{y - h - r * .25:.1f}" r="{r * .55:.1f}" fill="{c2}" opacity=".55"/></g>')


def bench(x, y):
    return (f'<g><path d="M{x - 20:.1f} {y:.1f}v-12M{x + 20:.1f} {y:.1f}v-12" stroke="{NAVY}" stroke-width="2.2"/>'
            + rect(x - 24, y - 16, 48, 5, '#7A5236') + rect(x - 24, y - 28, 48, 4, '#7A5236') + '</g>')


def bollard(x, y):
    return f'<g><path d="M{x:.1f} {y:.1f}v-18" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/><circle cx="{x:.1f}" cy="{y - 19:.1f}" r="3.4" fill="{MUST}"/></g>'


def planter(x, y):
    return f'<g>{rect(x - 16, y - 16, 32, 16, "#C3593E")}' + ''.join(f'<circle cx="{x - 10 + k * 7:.1f}" cy="{y - 19 - (k % 2) * 3:.1f}" r="5" fill="{"#3F8B6F" if k % 2 else "#5E9B6A"}"/>' for k in range(4)) + '</g>'


def cafe_table(x, y, col):
    return (f'<g><path d="M{x:.1f} {y:.1f}v-58" stroke="{NAVY}" stroke-width="1.8"/>'
            f'<path d="M{x - 30:.1f} {y - 50:.1f}q30 -26 60 0z" fill="{col}" {L}/><path d="M{x - 30:.1f} {y - 50:.1f}q15 -10 30 -24q15 14 30 24" fill="none" stroke="{CREAM}" stroke-width="1.4" opacity=".6"/>'
            f'<ellipse cx="{x:.1f}" cy="{y - 24:.1f}" rx="14" ry="3" fill="{CREAM}" {L}/><path d="M{x:.1f} {y - 24:.1f}v24M{x - 8:.1f} {y:.1f}h16" stroke="{NAVY}" stroke-width="1.6"/>'
            f'<path d="M{x - 26:.1f} {y:.1f}v-16h8v-10M{x + 26:.1f} {y:.1f}v-16h-8v-10" fill="none" stroke="{NAVY}" stroke-width="1.6"/></g>')


def fountain(x, y):
    return (f'<g><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="50" ry="9" fill="{NAVY}" opacity=".12"/>'
            + rect(x - 48, y - 22, 96, 22, '#E3D2AE') + rect(x - 52, y - 26, 104, 6, '#EBDDBD', 'stroke-width=".6"')
            + rect(x - 6, y - 60, 12, 36, '#E3D2AE') + f'<ellipse cx="{x:.1f}" cy="{y - 60:.1f}" rx="24" ry="5" fill="#EBDDBD" {L}/>'
            f'<path class="hw-water" d="M{x:.1f} {y - 64:.1f}q-2 -18 -18 4M{x:.1f} {y - 64:.1f}q2 -18 18 4" fill="none" stroke="#8CC3D9" stroke-width="2.4" stroke-linecap="round"/>'
            f'<rect x="{x - 44:.1f}" y="{y - 20:.1f}" width="88" height="6" fill="#9DCBDD" opacity=".8"/></g>')


def bandstand(x, y):
    s = f'<g><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="70" ry="10" fill="{NAVY}" opacity=".12"/>'
    s += rect(x - 66, y - 14, 132, 14, '#E3D2AE')
    for k in range(5):
        s += f'<path d="M{x - 56 + k * 28:.1f} {y - 14:.1f}v-62" stroke="{CREAM}" stroke-width="5"/><path d="M{x - 56 + k * 28:.1f} {y - 14:.1f}v-62" stroke="{NAVY}" stroke-opacity=".5" stroke-width="1"/>'
    s += f'<path d="M{x - 60:.1f} {y - 30:.1f}h120" stroke="{NAVY}" stroke-width="1.4"/>'
    s += poly([(x - 76, y - 76), (x, y - 118), (x + 76, y - 76)], COPPER)
    s += ''.join(f'<path d="M{x - 76 + k * 19:.1f} {y - 76:.1f}q9.5 9 19 0" fill="{CREAM}" {L}/>' for k in range(8))
    s += f'<path d="M{x:.1f} {y - 118:.1f}v-12" stroke="{MUST}" stroke-width="2.4"/><circle cx="{x:.1f}" cy="{y - 132:.1f}" r="3.4" fill="{MUST}"/>'
    # music: two notes, still
    s += f'<g fill="{REDINK}"><path d="M{x + 26:.1f} {y - 92:.1f}v-16l9 -3v16" fill="none" stroke="{REDINK}" stroke-width="1.6"/><circle cx="{x + 24:.1f}" cy="{y - 92:.1f}" r="3"/><circle cx="{x + 33:.1f}" cy="{y - 95:.1f}" r="3"/></g>'
    return s + '</g>'


def hedge(x0, x1, y, gaps=()):
    s = ''
    x = x0
    while x < x1:
        if not any(a <= x <= b for a, b in gaps):
            s += f'<circle cx="{x:.1f}" cy="{y - 9:.1f}" r="11" fill="#5E9B6A" {L}/>'
        x += 15
    return f'<g>{s}</g>'


def gate(x, y):
    return (f'<g>{rect(x - 46, y - 74, 10, 74, "#EBDDBD")}{rect(x + 36, y - 74, 10, 74, "#EBDDBD")}'
            f'<path d="M{x - 41:.1f} {y - 74:.1f}q41 -34 82 0" fill="none" stroke="{NAVY}" stroke-width="3"/>'
            f'<circle cx="{x - 41:.1f}" cy="{y - 80:.1f}" r="5" fill="{MUST}" {L}/><circle cx="{x + 41:.1f}" cy="{y - 80:.1f}" r="5" fill="{MUST}" {L}/></g>')


def far_skyline():
    """pale silhouettes behind the street: roofs, spires, a dome; static (no parallax)"""
    s, x = '', -40
    r2 = random.Random(3)
    while x < W + 40:
        w = r2.uniform(70, 150); h = r2.uniform(60, 150)
        kind = r2.random()
        base = 372
        s += f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{SKY_FAR}"/>'
        if kind < .45:
            s += f'<polygon points="{x - 4:.1f},{base - h:.1f} {x + w / 2:.1f},{base - h - w * .38:.1f} {x + w + 4:.1f},{base - h:.1f}" fill="{SKY_FAR}"/>'
        elif kind < .6:
            s += f'<path d="M{x + w / 2 - 6:.1f} {base - h:.1f}v-60l6 -40 6 40v60z" fill="{SKY_FAR}"/>'
        elif kind < .7:
            s += f'<path d="M{x + w / 2 - 34:.1f} {base - h:.1f}a34 36 0 0 1 68 0z" fill="{SKY_FAR}"/><path d="M{x + w / 2:.1f} {base - h - 36:.1f}v-14" stroke="{SKY_FAR}" stroke-width="4"/>'
        x += w + r2.uniform(-10, 20)
    clouds = ''.join(f'<path d="M{cx - 40:.1f} {cy:.1f}a18 18 0 0 1 22 -16a24 24 0 0 1 42 4a16 16 0 0 1 16 12z" fill="{CREAM}" opacity=".75"/>'
                     for cx, cy in ((260, 90), (980, 60), (1620, 110), (2260, 70), (2950, 100)))
    return clouds + s


# ------------------------------------------------------------------ the street (x positions of the story)
X_START, X_JOIN, X_CAFE, X_FORK, X_BAND, X_REJOIN, X_CP4, X_END = 150, 560, 1000, 1560, 1870, 2200, 2620, 3010
PARK = (1590, 2170)
PARK_Y = 396

ROUTE_D = (f'M{X_START} {WY} L{X_FORK} {WY} C{X_FORK + 70} {WY} {X_FORK + 90} {PARK_Y} {X_FORK + 190} {PARK_Y} '
           f'L{X_REJOIN - 190} {PARK_Y} C{X_REJOIN - 90} {PARK_Y} {X_REJOIN - 70} {WY} {X_REJOIN} {WY} L{X_END} {WY}')


def route_len_fracs():
    """lengths along ROUTE_D, sampled (straight segments exact, curves by sampling)"""
    def cub(p0, p1, p2, p3, n=200):
        pts = []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0]
            y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]
            pts.append((x, y))
        return pts
    pts = [(X_START, WY), (X_FORK, WY)]
    pts += cub((X_FORK, WY), (X_FORK + 70, WY), (X_FORK + 90, PARK_Y), (X_FORK + 190, PARK_Y))[1:]
    pts += [(X_REJOIN - 190, PARK_Y)]
    pts += cub((X_REJOIN - 190, PARK_Y), (X_REJOIN - 90, PARK_Y), (X_REJOIN - 70, WY), (X_REJOIN, WY))[1:]
    pts += [(X_END, WY)]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return pts, acc


PTS, ACC = route_len_fracs()
TOTAL = ACC[-1]


def frac_x(x, park=False):
    """route fraction where the route reaches x (first time; park=True: on the park path)"""
    for i in range(1, len(PTS)):
        (ax, ay), (bx, by) = PTS[i - 1], PTS[i]
        if (ax <= x <= bx) and (not park or min(ay, by) < WY - 1):
            t = 0 if bx == ax else (x - ax) / (bx - ax)
            return (ACC[i - 1] + t * (ACC[i] - ACC[i - 1])) / TOTAL
    raise ValueError(x)


def at(f):
    L_ = f * TOTAL
    for i in range(1, len(ACC)):
        if ACC[i] >= L_:
            t = (L_ - ACC[i - 1]) / max(1e-9, ACC[i] - ACC[i - 1])
            return PTS[i - 1][0] + t * (PTS[i][0] - PTS[i - 1][0]), PTS[i - 1][1] + t * (PTS[i][1] - PTS[i - 1][1])
    return PTS[-1]


F_JOIN, F_CAFE, F_FORK, F_BAND, F_REJOIN, F_CP4 = frac_x(X_JOIN), frac_x(X_CAFE), frac_x(X_FORK), frac_x(X_BAND, True), frac_x(X_REJOIN), frac_x(X_CP4)

# ------------------------------------------------------------------ ground: pavements, street, park
ground.append(f'<rect x="0" y="{BY}" width="{W}" height="{CURB - BY}" fill="{PLAZA}"/>')
ground.append(''.join(f'<path d="M{x} {BY}v{CURB - BY}" stroke="{NAVY}" stroke-opacity=".08"/>' for x in range(0, W, 48)))
ground.append(f'<rect x="0" y="{CURB}" width="{W}" height="5" fill="#D9C7A2"/><rect x="0" y="{CURB + 5}" width="{W}" height="{FRONT - CURB - 5}" fill="url(#hw-cobble)"/>')
ground.append(f'<rect x="0" y="{FRONT}" width="{W}" height="5" fill="#D9C7A2"/><rect x="0" y="{FRONT + 5}" width="{W}" height="{H - FRONT - 5}" fill="{PLAZA}"/>')
ground.append(''.join(f'<path d="M{x} {FRONT + 5}v{H - FRONT}" stroke="{NAVY}" stroke-opacity=".08"/>' for x in range(24, W, 48)))
# the park: lawn behind the hedge, a gravel loop
ground.append(f'<path d="M{PARK[0]} {BY}V{PARK_Y - 40}Q{(PARK[0] + PARK[1]) / 2} {PARK_Y - 70} {PARK[1]} {PARK_Y - 40}V{BY}z" fill="{GRASS}"/>')
ground.append(f'<path d="M{X_FORK} {WY}C{X_FORK + 70} {WY} {X_FORK + 90} {PARK_Y} {X_FORK + 190} {PARK_Y}L{X_REJOIN - 190} {PARK_Y}C{X_REJOIN - 90} {PARK_Y} {X_REJOIN - 70} {WY} {X_REJOIN} {WY}" fill="none" stroke="{STREET}" stroke-width="26" stroke-linecap="round"/>')
# the route: a soft guide line on the pavement, the walked part drawn over it in red
ground.append(f'<path id="hw-route" d="{ROUTE_D}" fill="none" stroke="{CREAM}" stroke-width="6" stroke-linecap="round" stroke-dasharray="1 11"/>')
ground.append(f'<path class="hw-progress" d="{ROUTE_D}" fill="none" stroke="{REDINK}" stroke-width="4" stroke-linecap="round" stroke-dashoffset="0"/>')

# checkpoints: plaques on the pavement. data-still: where the reduced-motion version shows each moment;
# data-hold: share of the step spent standing still at the checkpoint (the café stop)
STILLS = [F_JOIN + .02, F_CAFE, frac_x(X_FORK + 150, True), 1.0]
HOLDS = [0, .5, 0, 0]
for i, (f, still, hold) in enumerate(zip([0.0, F_CAFE, F_FORK, F_CP4], STILLS, HOLDS)):
    x, y = at(f)
    ground.append(f'<g class="hw-cp" data-at="{f:.4f}" data-still="{still:.4f}" data-hold="{hold}" transform="translate({x:.1f} {y + 10:.1f})">'
                  f'<ellipse rx="17" ry="6.5" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.6"/>'
                  f'<text y="3.4" text-anchor="middle" font-family="Courier Prime, monospace" font-weight="700" font-size="9.5" fill="#1B2440">0{i + 1}</text></g>')

# ------------------------------------------------------------------ the back row (left to right)
far.append(far_skyline())
x = -30
layout = [
    # (width, height, kind, extras)
    (150, 250, 'mansard', dict(chimney_at=.2)),
    (120, 214, 'gable', dict(shop=(TEAL, 'key'))),
    (140, 270, 'flat', dict(balcony=True, boxes=True)),
    (110, 226, 'gable', dict(shutters=TEAL, chimney_at=.7)),
    (160, 240, 'mansard', dict(shop=(RED, 'bread'))),
    (120, 280, 'step', dict()),
    ('cafe', 210, 230, 'mansard'),
    (130, 250, 'gable', dict(shutters='#4A5578', boxes=True)),
    ('tower', 120, 330),
    (140, 236, 'flat', dict(shop=(TEAL, 'book'), balcony=True)),
    (100, 220, 'gable', dict(chimney_at=.3)),
]
for item in layout:
    if item[0] == 'cafe':
        _, w, h, rk = item
        add(BY - .5, house(x, w, h, '#F0D6C6', rk, '#4A5578', shop=(RED, 'cup'), boxes=True))
        x += w + 4
        continue
    if item[0] == 'tower':
        _, w, h = item
        add(BY - .5, tower(x, w, h, '#EBD9B8'))
        x += w + 4
        continue
    w, h, rk, ex = item
    add(BY - .5, house(x, w, h, rnd.choice(FACADES), rk, **ex))
    x += w + 4
assert x <= PARK[0] + 40, x
# the park between the houses
for tx, ty, r, h_, tone in ((1640, 382, 30, 70, 0), (1720, 356, 24, 58, 1), (2030, 360, 26, 62, 0), (2110, 380, 32, 74, 1), (1800, 352, 20, 52, 1), (1950, 350, 22, 54, 0)):
    add(ty, tree(tx, ty, r, h_, tone))
add(PARK_Y - 14, bandstand(X_BAND, PARK_Y - 14))
add(PARK_Y + 8, bench(2010, PARK_Y + 8))
add(BY + 2, hedge(PARK[0], PARK[1], BY + 2, gaps=((X_FORK + 10, X_FORK + 120), (X_REJOIN - 120, X_REJOIN - 10))))
add(BY + 1, gate(X_FORK + 66, BY + 1))
x = PARK[1] + 6
for item in [(130, 236, 'gable', dict(shop=(MUST, None), chimney_at=.25)), (150, 262, 'mansard', dict(boxes=True, shutters=TEAL)),
             (110, 224, 'gable', dict()), (120, 250, 'flat', dict(shop=(TEAL, 'cup'))), (90, 210, 'gable', dict(chimney_at=.6))]:
    w, h, rk, ex = item
    add(BY - .5, house(x, w, h, rnd.choice(FACADES), rk, **ex))
    x += w + 4
DOME_X = x + 10
add(BY - .4, domed_building(DOME_X, 560))
x = DOME_X + 566
while x < W + 10:
    w = 120
    add(BY - .5, house(x, w, 230, rnd.choice(FACADES), 'gable'))
    x += w + 4
# props on the back pavement, behind the walkers' line
add(BY + 8, fountain(X_JOIN + 70, BY + 10))
for tx_ in (X_CAFE - 60, X_CAFE + 64):
    add(BY + 12, cafe_table(tx_, BY + 14, RED if tx_ < X_CAFE else TEAL))
add(BY + 6, bench(1330, BY + 8))
add(BY + 6, planter(2520, BY + 8))
# the front pavement: lamps and a few things in front of the walkers (never where they stop)
for lx in (380, 1240, 1760, 2280, 2760, 3260):
    add(FRONT + 34, lamp(lx, FRONT + 34))
for bx_ in (120, 860, 1460, 2620, 3140):
    add(FRONT + 30, bollard(bx_, FRONT + 30))
add(FRONT + 38, planter(640, FRONT + 38))

# ------------------------------------------------------------------ story pops
def poi(kind, at_, span, act='', x=None):
    """x: where the card stands, so the camera can keep it in the picture with the walkers (Task 06.1)"""
    return f'class="hw-poi hw-poi-{kind}" data-at="{at_:.4f}" data-span="{span:.4f}" data-act="{act}"' + (f' data-x="{x:.0f}"' if x is not None else '')


def card(x, y, w, h, inner, tail=True):
    t = f'<path d="M-8 {h / 2:.1f}l8 12 8 -12" fill="{CREAM}" stroke="{NAVY}" stroke-width="1.4"/><path d="M-6.4 {h / 2 - 1:.1f}h12.8" stroke="{CREAM}" stroke-width="3"/>' if tail else ''
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g class="hw-pop"><rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w}" height="{h}" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="1.4"/>'
            f'{t}{inner}</g></g>')


def phone_icon(x, y, col):
    return (f'<g transform="translate({x} {y})"><rect x="-9" y="-15" width="18" height="30" rx="4" fill="{NAVY}"/><rect x="-6.5" y="-11" width="13" height="20" rx="1.6" fill="{col}"/>'
            f'<path d="M-3 -2v4M0 -4.5v9M3 -2v4" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round"/></g>')


# 01: listening along — two phones, one story (no numbers, no seat counts)
jx, jy = at(F_JOIN)
overlay.append(f'<g {poi("join", (F_CAFE - .02) / 2, (F_CAFE - .02) / 2 + .001, x=jx + 6)}>' + card(jx + 6, jy - 128, 96, 46,
               phone_icon(-26, 0, TEAL) + phone_icon(26, 0, MUST)
               + f'<path d="M-12 -5q12 -10 24 0M-8 1q8 -6 16 0" fill="none" stroke="{REDINK}" stroke-width="2" stroke-linecap="round"/>') + '</g>')
# 02: pause, and three narration lengths (labels translated by the page)
cx_, cy_ = at(F_CAFE)
chips = ''
for k, (key, txt, col, w_) in enumerate((('short', 'SHORT', TEAL, 62), ('balanced', 'BALANCED', REDINK, 88), ('full', 'FULL', MUST, 52))):
    xx = [-82, -4, 76][k]
    on = key == 'balanced'
    chips += (f'<g transform="translate({xx} 12)"><rect x="{-w_ / 2}" y="-10" width="{w_}" height="20" rx="10" fill="{col if on else CREAM}" stroke="{col}" stroke-width="1.6"/>'
              f'<text data-label="{key}" y="3.6" text-anchor="middle" font-family="Courier Prime, monospace" font-weight="700" font-size="9.5" letter-spacing=".5" fill="{CREAM if on else NAVY}">{txt}</text></g>')
pause = (f'<g transform="translate(0 -14)"><circle r="11" fill="{NAVY}"/><rect x="-4.6" y="-5" width="3.2" height="10" rx="1" fill="{CREAM}"/><rect x="1.4" y="-5" width="3.2" height="10" rx="1" fill="{CREAM}"/></g>')
overlay.append(f'<g {poi("pace", F_CAFE, .05, "cup", x=cx_)}>' + card(cx_, cy_ - 142, 214, 66, pause + chips) + '</g>')
# 03: the planned line straight on (fades to "the road not taken"), the detour sign at the gate
overlay.append(f'<g {poi("planned", (F_FORK + F_REJOIN) / 2, (F_REJOIN - F_FORK) / 2 + .02)}><g class="hw-pop">'
               f'<path d="M{X_FORK + 20} {WY + 2}H{X_REJOIN - 20}" fill="none" stroke="{NAVY}" stroke-width="3" stroke-dasharray="8 8" stroke-linecap="round" opacity=".55"/></g></g>')
fx, fy = at(F_FORK)
overlay.append(f'<g {poi("detour", (F_FORK - .01 + F_REJOIN) / 2, (F_REJOIN - F_FORK + .01) / 2, x=fx + 24)} transform="translate({fx + 24:.1f} {fy - 86:.1f})"><g class="hw-pop">'
               f'<path d="M0 30v52" stroke="{NAVY}" stroke-width="2.2"/><rect x="-22" y="-14" width="44" height="44" rx="9" fill="{MUST}" stroke="{NAVY}" stroke-width="1.5"/>'
               f'<path d="M-9 20v-12a8 8 0 0 1 8 -8h12M5 -6l7 6 -7 6" fill="none" stroke="{NAVY}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
overlay.append(f'<g {poi("band", F_BAND, .03, "look-up")}></g>')
# 04: at the dome they look up and ask; the answer comes back as a little waveform and lines
ex, ey = at(1.0)
overlay.append(f'<g {poi("ask-q", 1.0, 1.0 - F_CP4 + .005, "look-up point")} transform="translate({ex + 38:.1f} {ey - 128:.1f})"><g class="hw-pop">'
               f'<path d="M-19 -19h38a8 8 0 0 1 8 8v18a8 8 0 0 1 -8 8h-22l-12 10v-10h-4a8 8 0 0 1 -8 -8v-18a8 8 0 0 1 8 -8z" fill="{NAVY}"/>'
               f'<text x="0" y="8" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-weight="800" font-size="24" fill="{CREAM}">?</text></g></g>')
overlay.append(f'<g {poi("ask-a", 1.0, .06, x=ex + 146)} transform="translate({ex + 146:.1f} {ey - 196:.1f})"><g class="hw-pop">'
               f'<path d="M-62 -28h124a9 9 0 0 1 9 9v38a9 9 0 0 1 -9 9h-82l-22 16 5 -16h-25a9 9 0 0 1 -9 -9v-38a9 9 0 0 1 9 -9z" fill="{CREAM}" stroke="{NAVY}" stroke-width="1.5"/>'
               f'<g fill="{TEAL}">' + ''.join(f'<rect x="{-50 + k * 7}" y="{-hh / 2:.1f}" width="4" height="{hh}" rx="2"/>' for k, hh in enumerate((8, 16, 24, 12, 28, 18, 10))) + '</g>'
               f'<path d="M4 -12h46M4 0h38M4 12h28" stroke="{NAVY}" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/></g></g>')

# ------------------------------------------------------------------ assemble
objects.sort(key=lambda o: o[0])
obj_svg = '\n'.join(f'<g data-d="{d:.1f}">{s}</g>' for d, s in objects)
defs = (f'<defs><style>.hw-svg .l{{stroke:#1B2440;stroke-opacity:.62;stroke-width:1px;stroke-linejoin:round}}</style>'
        f'<pattern id="hw-cobble" width="16" height="10" patternUnits="userSpaceOnUse"><rect width="16" height="10" fill="#DCCAA4"/>'
        f'<rect x="1" y="1" width="7" height="3.4" rx="1.6" fill="#CDB991"/><rect x="9" y="1.4" width="6" height="3" rx="1.5" fill="#D3C09A"/>'
        f'<rect x="4.4" y="6" width="7" height="3" rx="1.5" fill="#CDB991"/><rect x="-2.6" y="6.2" width="5" height="3" rx="1.5" fill="#D3C09A"/></pattern>'
        f'<linearGradient id="hw-sky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#F7EEDD"/><stop offset="1" stop-color="{PAPER}"/></linearGradient></defs>')
ALT = ('Illustration: the Hermit, wearing headphones, walks along an old European street. A companion joins him with her own '
       'headphones, they stop at a café, take a detour through a park past a bandstand, and ask about a domed building at the end of the street.')
x0, y0 = at(0.0)
jx, jy = at(F_JOIN)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="hw-svg hw-street" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-labelledby="hw-art-t" '
       f'data-w="{W}" data-h="{H}" data-ground="{WY}" data-persp="0.0016" data-sky="100" data-focus="{x0:.0f}">'
       f'<title id="hw-art-t">{ALT}</title>{defs}'
       f'<rect width="{W}" height="{BY}" fill="url(#hw-sky)"/><g class="hw-far">{"".join(far)}</g>'
       f'<g class="hw-ground">{"".join(ground)}</g>'
       f'<g class="hw-objects">{obj_svg}\n'
       f'{companion().replace("<g class=\"hw-companion\" data-d=\"0\" transform=\"translate(0 0)\">", f"<g class=\"hw-companion\" data-d=\"{jy:.1f}\" data-join=\"{F_JOIN:.4f}\" transform=\"translate({jx:.1f} {jy:.1f}) scale(-1.16 1.16)\">")}\n'
       f'{hermit().replace("<g class=\"hw-hermit\" data-d=\"0\" transform=\"translate(0 0)\">", f"<g class=\"hw-hermit\" data-d=\"{y0:.1f}\" transform=\"translate({x0:.1f} {y0:.1f}) scale(1.22)\">")}</g>'
       f'<g class="hw-overlay">{"".join(overlay)}</g></svg>')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(Path(__file__).resolve().parent.parent / 'src/components/hermit-walk/hermit-walk.svg'))
    out = Path(ap.parse_args().out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding='utf-8')
    print(f'{out} {len(svg) // 1024} KB, route {TOTAL:.0f}px, {len(objects)} objects; join {F_JOIN:.3f} cafe {F_CAFE:.3f} fork {F_FORK:.3f} band {F_BAND:.3f} rejoin {F_REJOIN:.3f} cp4 {F_CP4:.3f}')
