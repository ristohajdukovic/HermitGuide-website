#!/usr/bin/env python3
"""Generate the Hermit Walk illustration: an isometric, city-independent European old town,
a winding pedestrian route with four story stages, and an articulated Hermit character.

Output: src/components/hermit-walk/hermit-walk.svg  (an <svg> element, inlined into the page)

Everything on the ground (streets, route, markers) sits in .hw-ground; every standing object sits
in .hw-objects sorted back-to-front by data-d (its ground y). The component inserts the Hermit into
.hw-objects at the right depth while he walks, so he passes behind trees and in front of facades.

To make a destination version (e.g. Vienna), copy this file and change LANDMARKS / the layout
functions; keep the ids/classes the component uses (hw-route, hw-progress, hw-hermit, data-at...).
"""
import math, random, json
from pathlib import Path

W, H = 1100, 900          # artboard (viewBox)
U = 24                    # world unit in px
OX, OY = 430, 118         # screen position of world origin
C30, S30 = math.cos(math.radians(30)), 0.5
rnd = random.Random(11)

# palette (site colours + muted derivatives)
NAVY, CREAM, PAPER, MUST, RED, REDINK, TEAL = '#1B2440', '#FBF6EC', '#F3E8D4', '#E9B24C', '#D2452F', '#C13F29', '#2C8A74'
GROUND, STREET, PLAZA, GRASS = '#EADBBF', '#E2CFAA', '#EDE0C4', '#CFD6B4'
FACADES = ['#FBF6EC', '#F4E2BC', '#F0D6C6', '#E3E6D6', '#F2E6CF', '#EBD9B8']
ROOF_T, ROOF_T2, ROOF_S, COPPER = '#C3593E', '#A94A33', '#4A5578', '#5FA48C'
LINE = 'class="l"'


def P(gx, gy, gz=0.0):
    return (OX + (gx - gy) * U * C30, OY + (gx + gy) * U * S30 - gz * U)


def pts(seq):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in seq)


def poly(seq, fill, extra='', line=True):
    cls = LINE
    if 'stroke-width=".6"' in extra:
        cls, extra = 'class="l t"', extra.replace('stroke-width=".6"', '')
    return f'<polygon points="{pts(seq)}" fill="{fill}" {cls if line else ""} {extra}/>'


def shade(hexc, f):
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    c = [max(0, min(255, int(v * f))) for v in c]
    return '#%02X%02X%02X' % tuple(c)


objects = []   # (depth, svg)
ground = []
overlay = []


def add(depth, svg):
    objects.append((depth, svg))


def guard(name, gx, gy, r, h):
    if 'occludes' in globals() and occludes(gx, gy, r, h):
        CLAMPS.append(('PROP COVERS ROUTE', name, gx, gy))


# ------------------------------------------------------------------ building blocks
def face_left(x0, y, xa, xb, za, zb):     # plane gy=y (faces down-left)
    return [P(x0 + xa, y, za), P(x0 + xb, y, za), P(x0 + xb, y, zb), P(x0 + xa, y, zb)]


def face_right(x, y0, ya, yb, za, zb):    # plane gx=x (faces down-right)
    return [P(x, y0 + ya, za), P(x, y0 + yb, za), P(x, y0 + yb, zb), P(x, y0 + ya, zb)]


def windows_left(x0, y, w, h, floors, fill='#2E3A5E', step=1.0, door=None, gz0=0.0):
    out = []
    n = max(1, int(w / step))
    for f in range(floors):
        z0 = gz0 + 0.38 + f * (h - 0.2) / floors
        for i in range(n):
            xa = (i + 0.32) * w / n
            if door is not None and f == 0 and i == door:
                out.append(poly(face_left(x0, y, xa - 0.04, xa + 0.42, gz0, gz0 + 0.62), '#5B3A2E', 'stroke-width=".8"'))
                continue
            out.append(poly(face_left(x0, y, xa, xa + 0.34, z0, z0 + 0.42), fill, 'stroke-width=".6"'))
    return ''.join(out)


def windows_right(x, y0, d, h, floors, fill='#2E3A5E', step=1.0, gz0=0.0):
    out = []
    n = max(1, int(d / step))
    for f in range(floors):
        z0 = gz0 + 0.38 + f * (h - 0.2) / floors
        for i in range(n):
            ya = (i + 0.32) * d / n
            out.append(poly(face_right(x, y0, ya, ya + 0.34, z0, z0 + 0.42), shade(fill, 0.86), 'stroke-width=".6"'))
    return ''.join(out)


def house(x0, y0, w, d, h, col, roof='gable', floors=None, door=0, extra=''):
    """A townhouse: two visible facades, windows, roof. (x0,y0) back corner, w along gx, d along gy.
    Its height is clamped so it never hides the route (or the Hermit walking on it)."""
    extra_h = {'gable': min(1.3, d * .45) + .55, 'gable-y': min(1.3, w * .45), 'mansard': .9, 'flat': .2}[roof]
    allowed = max_height(x0, y0, w, d)
    if h + extra_h > allowed:
        nh = allowed - extra_h
        if nh < 1.3:
            CLAMPS.append(('dropped', x0, y0, round(h, 1)))
            return
        CLAMPS.append(('lowered', x0, y0, round(h, 1), round(nh, 1)))
        h = nh
    floors = floors or max(1, int(round(h / 0.9)))
    s = []
    # left (+gy) face and right (+gx) face
    s.append(poly(face_left(x0, y0 + d, 0, w, 0, h), col))
    s.append(poly(face_right(x0 + w, y0, 0, d, 0, h), shade(col, 0.86)))
    s.append(windows_left(x0, y0 + d, w, h, floors, door=door))
    s.append(windows_right(x0 + w, y0, d, h, floors))
    # cornice line
    s.append(f'<polyline points="{pts([P(x0, y0 + d, h - 0.12), P(x0 + w, y0 + d, h - 0.12), P(x0 + w, y0, h - 0.12)])}" fill="none" stroke="#1B2440" stroke-opacity=".35" stroke-width="1.4"/>')
    if roof == 'gable':      # ridge along gx
        rh = min(1.3, d * 0.45)
        m = y0 + d / 2
        s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, m, h + rh), P(x0, m, h + rh)], ROOF_T2))
        s.append(poly([P(x0, y0 + d, h), P(x0 + w, y0 + d, h), P(x0 + w, m, h + rh), P(x0, m, h + rh)], ROOF_T))
        s.append(poly([P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0 + w, m, h + rh)], shade(col, 0.8)))
        if w > 1.6:
            cx = x0 + w * 0.7
            s.append(poly([P(cx, m - .25, h + rh * .5), P(cx + .35, m - .25, h + rh * .5), P(cx + .35, m - .25, h + rh + .55), P(cx, m - .25, h + rh + .55)], shade(col, .75)))
    elif roof == 'gable-y':  # ridge along gy
        rh = min(1.3, w * 0.45)
        m = x0 + w / 2
        s.append(poly([P(x0, y0, h), P(x0, y0 + d, h), P(m, y0 + d, h + rh), P(m, y0, h + rh)], ROOF_T2))
        s.append(poly([P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(m, y0 + d, h + rh), P(m, y0, h + rh)], ROOF_T))
        s.append(poly([P(x0, y0 + d, h), P(x0 + w, y0 + d, h), P(m, y0 + d, h + rh)], shade(col, 0.92)))
    elif roof == 'mansard':
        i = 0.35
        rh = 0.9
        top = [P(x0 + i, y0 + i, h + rh), P(x0 + w - i, y0 + i, h + rh), P(x0 + w - i, y0 + d - i, h + rh), P(x0 + i, y0 + d - i, h + rh)]
        s.append(poly([P(x0, y0 + d, h), P(x0 + w, y0 + d, h), top[2], top[3]], ROOF_S))
        s.append(poly([P(x0 + w, y0, h), P(x0 + w, y0 + d, h), top[2], top[1]], shade(ROOF_S, .82)))
        s.append(poly(top, shade(ROOF_S, 1.15)))
        for k in range(max(1, int(w / 1.3))):
            xa = x0 + (k + .45) * w / max(1, int(w / 1.3))
            s.append(poly([P(xa, y0 + d - .15, h + .25), P(xa + .32, y0 + d - .15, h + .25), P(xa + .32, y0 + d - .15, h + .7), P(xa, y0 + d - .15, h + .7)], '#2E3A5E', 'stroke-width=".6"'))
    elif roof == 'flat':
        s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0, y0 + d, h)], shade(col, 1.04)))
        s.append(f'<polyline points="{pts([P(x0, y0 + d, h + .18), P(x0 + w, y0 + d, h + .18), P(x0 + w, y0, h + .18)])}" fill="none" stroke="#1B2440" stroke-opacity=".5" stroke-width="1.2"/>')
    s.append(extra)
    add(P(x0 + w / 2, y0 + d / 2)[1], '<g>' + ''.join(s) + '</g>')


def row(x0, y0, length, d, axis='x', heights=(2.4, 3.6), roofs=('gable', 'mansard', 'gable'), widths=(1.8, 2.8), gap=0.0):
    """A row of townhouses along gx (axis='x') or gy (axis='y')."""
    pos = 0.0
    while pos < length - 0.9:
        w = min(rnd.uniform(*widths), length - pos)
        h = rnd.uniform(*heights)
        col = rnd.choice(FACADES)
        roof = rnd.choice(roofs)
        if axis == 'x':
            house(x0 + pos, y0, w, d, h, col, roof if roof != 'gable-y' else 'gable', door=rnd.randint(0, max(0, int(w) - 1)))
        else:
            house(x0, y0 + pos, d, w, h, col, 'gable-y' if roof == 'gable' else roof)
        pos += w + gap


def tree(gx, gy, r=0.95, h=1.5, tone=0):
    if occludes(gx, gy, r, h + r * 1.1):
        CLAMPS.append(('tree skipped', gx, gy))
        return
    cols = [(TEAL, '#3F9C83', '#23705E'), ('#4E9A6E', '#64AE80', '#3B7F59')][tone]
    x, y = P(gx, gy)
    cx, cy = x, y - h * U
    s = [f'<ellipse cx="{x:.1f}" cy="{y + 2:.1f}" rx="{r * U * .9:.1f}" ry="{r * U * .42:.1f}" fill="#1B2440" opacity=".12"/>',
         f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{cy + 6:.1f}" stroke="#5B3A2E" stroke-width="3" stroke-linecap="round"/>',
         f'<circle cx="{cx - r * 6:.1f}" cy="{cy + 4:.1f}" r="{r * U * .62:.1f}" fill="{cols[2]}" {LINE}/>',
         f'<circle cx="{cx + r * 5:.1f}" cy="{cy + 2:.1f}" r="{r * U * .66:.1f}" fill="{cols[0]}" {LINE}/>',
         f'<circle cx="{cx - r * 1:.1f}" cy="{cy - r * 9:.1f}" r="{r * U * .6:.1f}" fill="{cols[1]}" {LINE}/>',
         f'<path d="M{cx - 6:.1f} {cy - r * 12:.1f}q5 -4 10 0" fill="none" stroke="#FBF6EC" stroke-opacity=".55" stroke-width="1.4" stroke-linecap="round"/>']
    add(y, '<g>' + ''.join(s) + '</g>')


def bench(gx, gy, along='x'):
    guard("bench", gx + .5, gy + .2, .7, .8)
    if along == 'x':
        seat = [P(gx, gy, .32), P(gx + 1.1, gy, .32), P(gx + 1.1, gy + .32, .32), P(gx, gy + .32, .32)]
        back = [P(gx, gy, .32), P(gx + 1.1, gy, .32), P(gx + 1.1, gy, .72), P(gx, gy, .72)]
        legs = [(gx + .1, gy + .3), (gx + 1, gy + .3)]
    else:
        seat = [P(gx, gy, .32), P(gx, gy + 1.1, .32), P(gx + .32, gy + 1.1, .32), P(gx + .32, gy, .32)]
        back = [P(gx, gy, .32), P(gx, gy + 1.1, .32), P(gx, gy + 1.1, .72), P(gx, gy, .72)]
        legs = [(gx + .3, gy + .1), (gx + .3, gy + 1)]
    s = ''.join(f'<line x1="{P(a, b)[0]:.1f}" y1="{P(a, b)[1]:.1f}" x2="{P(a, b, .32)[0]:.1f}" y2="{P(a, b, .32)[1]:.1f}" stroke="#1B2440" stroke-width="1.6"/>' for a, b in legs)
    s += poly(back, '#7A5236') + poly(seat, '#9A6A45')
    add(P(gx + .5, gy + .2)[1], f'<g>{s}</g>')


def lamp(gx, gy, h=2.2):
    guard("lamp", gx, gy, .3, h + .3)
    x, y = P(gx, gy)
    _, yt = P(gx, gy, h)
    add(y, f'<g><line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{yt:.1f}" stroke="#1B2440" stroke-width="2"/>'
           f'<path d="M{x - 4:.1f} {yt:.1f}h8l-1.5 -7h-5z" fill="{MUST}" stroke="#1B2440" stroke-width="1"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#1B2440"/></g>')


def ad_column(gx, gy):
    guard("ad column", gx, gy, .5, 2.5)
    x, y = P(gx, gy)
    r = 11
    hgt = 2.1 * U
    s = (f'<ellipse cx="{x:.1f}" cy="{y + 1:.1f}" rx="{r + 3}" ry="5" fill="#1B2440" opacity=".12"/>'
         f'<path d="M{x - r} {y - 3}v{-hgt}a{r} 4 0 0 1 {2 * r} 0v{hgt}a{r} 4 0 0 1 -{2 * r} 0z" fill="#E9DDBF" {LINE}/>'
         f'<rect x="{x - r + 2}" y="{y - hgt + 6:.1f}" width="9" height="20" fill="{RED}" opacity=".85"/>'
         f'<rect x="{x + 1}" y="{y - hgt + 10:.1f}" width="8" height="15" fill="{TEAL}" opacity=".85"/>'
         f'<rect x="{x - 6}" y="{y - hgt / 2 + 8:.1f}" width="12" height="10" fill="{MUST}" opacity=".9"/>'
         f'<path d="M{x - r - 2} {y - hgt - 2:.1f}a{r + 2} 5 0 0 1 {2 * r + 4} 0l-{r + 2} -9z" fill="{COPPER}" {LINE}/>')
    add(y, f'<g>{s}</g>')


def fountain(gx, gy, r=1.5):
    guard("fountain", gx, gy, r, 1.5)
    x, y = P(gx, gy)
    rx, ry = r * U * 1.0, r * U * .55
    s = (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#D9C7A2" {LINE}/>'
         f'<ellipse cx="{x:.1f}" cy="{y - 5:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#EFE3C8" {LINE}/>'
         f'<ellipse cx="{x:.1f}" cy="{y - 5:.1f}" rx="{rx - 5:.1f}" ry="{ry - 3:.1f}" fill="#9CC9C0" {LINE}/>'
         f'<path d="M{x - 3} {y - 5}v-26h6v26" fill="#E5D6B8" {LINE}/>'
         f'<ellipse cx="{x:.1f}" cy="{y - 31:.1f}" rx="9" ry="3.5" fill="#EFE3C8" {LINE}/>'
         f'<g class="hw-water" fill="none" stroke="#7FB8AE" stroke-width="1.6" stroke-linecap="round">'
         f'<path d="M{x} {y - 33}q-9 -10 -15 6"/><path d="M{x} {y - 33}q9 -10 15 6"/><path d="M{x} {y - 33}q-4 -12 -8 8"/><path d="M{x} {y - 33}q4 -12 8 8"/></g>')
    add(y, f'<g>{s}</g>')


def umbrella(gx, gy, col=RED):
    guard("umbrella", gx, gy, .9, 2.1)
    x, y = P(gx, gy)
    top = y - 1.9 * U
    s = (f'<ellipse cx="{x:.1f}" cy="{y + 1:.1f}" rx="16" ry="6" fill="#1B2440" opacity=".1"/>'
         f'<ellipse cx="{x:.1f}" cy="{y - 15:.1f}" rx="9" ry="3.5" fill="#E9DDBF" {LINE}/>'
         f'<line x1="{x - 7}" y1="{y - 14:.1f}" x2="{x - 6}" y2="{y - 1:.1f}" stroke="#1B2440" stroke-width="1"/><line x1="{x + 7}" y1="{y - 14:.1f}" x2="{x + 6}" y2="{y - 1:.1f}" stroke="#1B2440" stroke-width="1"/>'
         f'<line x1="{x:.1f}" y1="{y - 15:.1f}" x2="{x:.1f}" y2="{top:.1f}" stroke="#1B2440" stroke-width="1.6"/>'
         f'<path d="M{x - 22:.1f} {top + 10:.1f}Q{x:.1f} {top - 12:.1f} {x + 22:.1f} {top + 10:.1f}z" fill="{col}" {LINE}/>'
         f'<path d="M{x - 8:.1f} {top + 9:.1f}Q{x:.1f} {top - 8:.1f} {x + 8:.1f} {top + 9:.1f}" fill="#FBF6EC" opacity=".85"/>'
         f'<circle cx="{x - 13:.1f}" cy="{y - 4:.1f}" r="3" fill="#7A5236"/><circle cx="{x + 13:.1f}" cy="{y - 4:.1f}" r="3" fill="#7A5236"/>')
    add(y, f'<g>{s}</g>')


def column_monument(gx, gy):
    guard("monument", gx, gy, .9, 6.8)
    x, y = P(gx, gy)
    s = []
    s.append(poly([P(gx - .9, gy - .9, 0), P(gx + .9, gy - .9, 0), P(gx + .9, gy + .9, 0), P(gx - .9, gy + .9, 0)], '#E6D7B6'))
    s.append(poly(face_left(gx - .7, gy + .7, 0, 1.4, 0, .9), '#EFE3C8'))
    s.append(poly(face_right(gx + .7, gy - .7, 0, 1.4, 0, .9), '#DCCAA5'))
    s.append(poly([P(gx - .7, gy - .7, .9), P(gx + .7, gy - .7, .9), P(gx + .7, gy + .7, .9), P(gx - .7, gy + .7, .9)], '#F4EAD3'))
    _, yb = P(gx, gy, .9)
    _, yt = P(gx, gy, 5.4)
    s.append(f'<rect x="{x - 6:.1f}" y="{yt:.1f}" width="12" height="{yb - yt:.1f}" fill="#F2E7CF" {LINE}/>')
    s.append(f'<rect x="{x + 1:.1f}" y="{yt:.1f}" width="5" height="{yb - yt:.1f}" fill="#DCCAA5"/>')
    s.append(f'<rect x="{x - 9:.1f}" y="{yt - 5:.1f}" width="18" height="6" fill="#EFE3C8" {LINE}/>')
    # statue: robed figure with raised arm, bronze-green
    s.append(f'<path d="M{x - 5:.1f} {yt - 5:.1f}l2 -14a4 4 0 1 1 6 0l2 14z" fill="{COPPER}" {LINE}/>'
             f'<circle cx="{x:.1f}" cy="{yt - 23:.1f}" r="3.6" fill="{COPPER}" {LINE}/>'
             f'<path d="M{x + 3:.1f} {yt - 16:.1f}l7 -9" stroke="{COPPER}" stroke-width="2.4" stroke-linecap="round"/>')
    add(y + 10, '<g class="hw-landmark">' + ''.join(s) + '</g>')


def church(x0, y0):
    """Nave along gx with a west tower and spire, plus a small dome over the crossing."""
    s = []
    w, d, h = 6.0, 3.0, 3.4
    col = '#F2E6CF'
    s.append(poly(face_left(x0, y0 + d, 0, w, 0, h), col))
    s.append(poly(face_right(x0 + w, y0, 0, d, 0, h), shade(col, .86)))
    for i in range(5):    # tall arched windows on the nave
        xa = x0 + .7 + i * 1.05
        a, b = P(xa, y0 + d, .8), P(xa + .42, y0 + d, .8)
        t = P(xa + .21, y0 + d, 2.6)
        s.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{a[0]:.1f} {t[1] + 6:.1f}Q{t[0]:.1f} {t[1] - 4:.1f} {b[0]:.1f} {t[1] + 8:.1f}L{b[0]:.1f} {b[1]:.1f}z" fill="#2E3A5E" stroke-width=".6"/>')
    m = y0 + d / 2
    s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, m, h + 1.5), P(x0, m, h + 1.5)], shade(ROOF_S, .9)))
    s.append(poly([P(x0, y0 + d, h), P(x0 + w, y0 + d, h), P(x0 + w, m, h + 1.5), P(x0, m, h + 1.5)], ROOF_S))
    s.append(poly([P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0 + w, m, h + 1.5)], shade(col, .8)))
    # rose window on the east gable
    cx, cy = P(x0 + w, m, h + .55)
    s.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="5" ry="7" fill="{MUST}" {LINE}/>')
    # dome over the crossing
    dx, dy = P(x0 + 3.6, m, h + 1.4)
    s.append(f'<rect x="{dx - 14:.1f}" y="{dy - 16:.1f}" width="28" height="18" fill="{shade(col, .93)}" {LINE}/>')
    s.append(f'<path d="M{dx - 16:.1f} {dy - 15:.1f}a16 17 0 0 1 32 0z" fill="{COPPER}" {LINE}/>')
    s.append(f'<path d="M{dx - 6:.1f} {dy - 27:.1f}q6 -8 12 0" fill="none" stroke="#FBF6EC" stroke-opacity=".5" stroke-width="1.4"/>')
    s.append(f'<rect x="{dx - 3:.1f}" y="{dy - 41:.1f}" width="6" height="9" fill="{COPPER}" {LINE}/><path d="M{dx:.1f} {dy - 41:.1f}v-8" stroke="#1B2440" stroke-width="1.2"/>')
    # west tower with spire (in front of the nave's west end)
    tx, ty, tw = x0 - 1.7, y0 + .3, 2.2
    th = 6.6
    s.append(poly(face_left(tx, ty + tw, 0, tw, 0, th), '#EFE3C8'))
    s.append(poly(face_right(tx + tw, ty, 0, tw, 0, th), '#DCCAA5'))
    for z in (1.4, 3.2, 5.0):
        s.append(poly(face_left(tx, ty + tw, .72, 1.48, z, z + .9), '#2E3A5E', 'stroke-width=".6"'))
        s.append(poly(face_right(tx + tw, ty, .72, 1.48, z, z + .9), '#3A4670', 'stroke-width=".6"'))
    cxk, cyk = P(tx + tw / 2, ty + tw, th - .55)
    s.append(f'<circle cx="{cxk:.1f}" cy="{cyk:.1f}" r="7.5" fill="#FBF6EC" {LINE}/><path d="M{cxk:.1f} {cyk:.1f}v-5M{cxk:.1f} {cyk:.1f}h4" stroke="#1B2440" stroke-width="1.3" stroke-linecap="round"/>')
    apex = P(tx + tw / 2, ty + tw / 2, th + 3.6)
    s.append(poly([P(tx, ty + tw, th), P(tx + tw, ty + tw, th), apex], shade(ROOF_S, 1.05)))
    s.append(poly([P(tx + tw, ty, th), P(tx + tw, ty + tw, th), apex], shade(ROOF_S, .82)))
    s.append(f'<path d="M{apex[0]:.1f} {apex[1]:.1f}v-10M{apex[0] - 4:.1f} {apex[1] - 6:.1f}h8" stroke="{MUST}" stroke-width="2" stroke-linecap="round"/>')
    add(P(x0 + 2, y0 + 1.5)[1], '<g class="hw-landmark">' + ''.join(s) + '</g>')


def palace(x0, y0, w, d, h):
    """A long civic building with pilasters, central portico and a small cupola."""
    col = '#F4E2BC'
    s = [poly(face_left(x0, y0 + d, 0, w, 0, h), col), poly(face_right(x0 + w, y0, 0, d, 0, h), shade(col, .86))]
    s.append(windows_left(x0, y0 + d, w, h, 3, step=.95))
    s.append(windows_right(x0 + w, y0, d, h, 3, step=.95))
    for i in range(int(w) + 1):
        a, b = P(x0 + i, y0 + d, 0), P(x0 + i, y0 + d, h)
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#1B2440" stroke-opacity=".18" stroke-width="1"/>')
    s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0, y0 + d, h)], shade(col, 1.03)))
    s.append(f'<polyline points="{pts([P(x0, y0 + d, h + .2), P(x0 + w, y0 + d, h + .2), P(x0 + w, y0, h + .2)])}" fill="none" stroke="#1B2440" stroke-opacity=".55" stroke-width="1.4"/>')
    # portico pediment on the long facade
    cx = x0 + w / 2
    s.append(poly([P(cx - 1.4, y0 + d + .02, h - .1), P(cx + 1.4, y0 + d + .02, h - .1), P(cx, y0 + d + .02, h + .9)], '#FBF6EC'))
    for k in range(4):
        a, b = P(cx - 1.1 + k * .73, y0 + d + .02, 0), P(cx - 1.1 + k * .73, y0 + d + .02, h - .15)
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#FBF6EC" stroke-width="3.2"/><line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#1B2440" stroke-opacity=".3" stroke-width="1"/>')
    qx, qy = P(cx, y0 + d / 2, h)
    s.append(f'<rect x="{qx - 10:.1f}" y="{qy - 12:.1f}" width="20" height="12" fill="#FBF6EC" {LINE}/><path d="M{qx - 12:.1f} {qy - 11:.1f}a12 12 0 0 1 24 0z" fill="{COPPER}" {LINE}/><path d="M{qx:.1f} {qy - 23:.1f}v-7" stroke="#1B2440" stroke-width="1.2"/>')
    add(P(x0 + w / 2, y0 + d / 2)[1], '<g class="hw-landmark">' + ''.join(s) + '</g>')


def cafe(x0, y0, w, d, h):
    col = '#F0D6C6'
    s = [poly(face_left(x0, y0 + d, 0, w, 0, h), col), poly(face_right(x0 + w, y0, 0, d, 0, h), shade(col, .86))]
    s.append(windows_left(x0, y0 + d, w, h - 1.2, 1, step=1.0, gz0=1.3))
    s.append(windows_right(x0 + w, y0, d, h - 1.2, 1, step=1.0, gz0=1.3))
    # big shop windows + awning on the left facade
    for i in range(int(w)):
        s.append(poly(face_left(x0, y0 + d, i + .15, i + .85, .1, 1.0), '#3A4670', 'stroke-width=".6"'))
    for i in range(int(w * 2)):
        c = RED if i % 2 == 0 else '#FBF6EC'
        s.append(poly([P(x0 + i * .5, y0 + d, 1.28), P(x0 + i * .5 + .5, y0 + d, 1.28), P(x0 + i * .5 + .5, y0 + d + .7, .95), P(x0 + i * .5, y0 + d + .7, .95)], c, 'stroke-width=".6"'))
    s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0, y0 + d, h)], shade(col, 1.03)))
    add(P(x0 + w / 2, y0 + d / 2)[1], '<g>' + ''.join(s) + '</g>')


def pavilion(gx, gy):
    """A small park bandstand: round base, slim columns, copper roof."""
    guard('bandstand', gx, gy, 1.1, 2.6)
    x, y = P(gx, gy)
    rx, ry = 26, 13
    s = [f'<ellipse cx="{x:.1f}" cy="{y + 2:.1f}" rx="{rx + 4}" ry="{ry + 2}" fill="#1B2440" opacity=".1"/>',
         f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" fill="#E6D7B6" class="l"/>',
         f'<path d="M{x - rx} {y:.1f}v-6a{rx} {ry} 0 0 0 {2 * rx} 0v6a{rx} {ry} 0 0 1 -{2 * rx} 0z" fill="#D9C7A2" class="l"/>',
         f'<ellipse cx="{x:.1f}" cy="{y - 6:.1f}" rx="{rx}" ry="{ry}" fill="#EFE3C8" class="l"/>']
    for k in range(7):
        a = math.pi * (0.05 + k / 6 * 0.9)
        cx, cy = x - rx * .86 * math.cos(a), y - 6 + ry * .86 * math.sin(a)
        s.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 38:.1f}" stroke="#FBF6EC" stroke-width="3"/><line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 38:.1f}" stroke="#1B2440" stroke-opacity=".35" stroke-width=".8"/>')
    s.append(f'<path d="M{x - rx - 4} {y - 44:.1f}Q{x:.1f} {y - 84:.1f} {x + rx + 4} {y - 44:.1f}a{rx + 4} {ry * .7:.1f} 0 0 1 -{2 * rx + 8} 0z" fill="{COPPER}" class="l"/>')
    s.append(f'<path d="M{x - 10:.1f} {y - 62:.1f}q6 -9 14 -6" fill="none" stroke="#FBF6EC" stroke-opacity=".5" stroke-width="1.6"/>')
    s.append(f'<path d="M{x:.1f} {y - 71:.1f}v-9" stroke="#1B2440" stroke-width="1.4"/><circle cx="{x:.1f}" cy="{y - 81:.1f}" r="2.4" fill="{MUST}"/>')
    # two music notes: this is the detour's story
    s.append(f'<g fill="{REDINK}"><path d="M{x + 30:.1f} {y - 70:.1f}v-12l8 -2v12" fill="none" stroke="{REDINK}" stroke-width="1.6"/><ellipse cx="{x + 28.5:.1f}" cy="{y - 70:.1f}" rx="2.6" ry="2"/><ellipse cx="{x + 36.5:.1f}" cy="{y - 72:.1f}" rx="2.6" ry="2"/></g>')
    add(y, '<g class="hw-landmark">' + ''.join(s) + '</g>')


def tower(tx, ty, tw, th, col):
    s = [poly(face_left(tx, ty + tw, 0, tw, 0, th), col), poly(face_right(tx + tw, ty, 0, tw, 0, th), shade(col, .86))]
    for z in (th * .28, th * .52, th * .76):
        s.append(poly(face_left(tx, ty + tw, tw * .3, tw * .7, z, z + .95), '#2E3A5E', 'stroke-width=".6"'))
        s.append(poly(face_right(tx + tw, ty, tw * .3, tw * .7, z, z + .95), '#3A4670', 'stroke-width=".6"'))
    s.append(f'<polyline points="{pts([P(tx, ty + tw, th), P(tx + tw, ty + tw, th), P(tx + tw, ty, th)])}" fill="none" stroke="#1B2440" stroke-opacity=".5" stroke-width="1.6"/>')
    s.append(poly([P(tx, ty, th), P(tx + tw, ty, th), P(tx + tw, ty + tw, th), P(tx, ty + tw, th)], shade(col, 1.04)))
    cx, cy = P(tx + tw / 2, ty + tw / 2, th)
    r = tw * U * .5
    s.append(f'<path d="M{cx - r:.1f} {cy - 2:.1f}C{cx - r:.1f} {cy - r * 1.4:.1f} {cx - 3:.1f} {cy - r * 1.5:.1f} {cx:.1f} {cy - r * 2.3:.1f}C{cx + 3:.1f} {cy - r * 1.5:.1f} {cx + r:.1f} {cy - r * 1.4:.1f} {cx + r:.1f} {cy - 2:.1f}z" fill="{COPPER}" class="l"/>')
    s.append(f'<path d="M{cx:.1f} {cy - r * 2.3:.1f}v-12M{cx - 4:.1f} {cy - r * 2.3 - 7:.1f}h8" stroke="{MUST}" stroke-width="2" stroke-linecap="round"/>')
    return ''.join(s)


def cathedral(x0, y0, w=6.4, d=6.2, h=4.2):
    """The great landmark at the end: a domed cathedral with two front towers, facing the square."""
    col = '#F2E7CF'
    s = [poly(face_left(x0, y0 + d, 0, w, 0, h), col), poly(face_right(x0 + w, y0, 0, d, 0, h), shade(col, .86))]
    for i in range(4):     # tall arched windows on the side
        ya = y0 + .8 + i * 1.3
        a, b, t = P(x0 + w, ya, 1.0), P(x0 + w, ya + .5, 1.0), P(x0 + w, ya + .25, 3.2)
        s.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{a[0]:.1f} {t[1] + 6:.1f}Q{t[0]:.1f} {t[1] - 5:.1f} {b[0]:.1f} {t[1] + 9:.1f}L{b[0]:.1f} {b[1]:.1f}z" fill="#3A4670" stroke-width=".6"/>')
    for i in range(int(w) + 1):     # pilasters on the facade
        a, b = P(x0 + i * w / int(w), y0 + d, 0), P(x0 + i * w / int(w), y0 + d, h)
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#1B2440" stroke-opacity=".16" stroke-width="1.2"/>')
    s.append(poly([P(x0, y0, h), P(x0 + w, y0, h), P(x0 + w, y0 + d, h), P(x0, y0 + d, h)], shade(col, 1.03)))
    s.append(f'<polyline points="{pts([P(x0, y0 + d, h + .2), P(x0 + w, y0 + d, h + .2), P(x0 + w, y0, h + .2)])}" fill="none" stroke="#1B2440" stroke-opacity=".55" stroke-width="1.6"/>')
    # facade: portal, rose window, pediment
    m = x0 + w / 2
    pa, pb, pt = P(m - .75, y0 + d, 0), P(m + .75, y0 + d, 0), P(m, y0 + d, 2.3)
    s.append(f'<path d="M{pa[0]:.1f} {pa[1]:.1f}L{pa[0]:.1f} {pt[1] + 12:.1f}Q{pt[0]:.1f} {pt[1] - 10:.1f} {pb[0]:.1f} {pt[1] + 24:.1f}L{pb[0]:.1f} {pb[1]:.1f}z" fill="#5B3A2E" stroke="#1B2440" stroke-width="1"/>')
    rx_, ry_ = P(m, y0 + d, 3.25)
    s.append(f'<circle cx="{rx_:.1f}" cy="{ry_:.1f}" r="11" fill="{MUST}" stroke="#1B2440" stroke-width="1"/><circle cx="{rx_:.1f}" cy="{ry_:.1f}" r="5" fill="none" stroke="#1B2440" stroke-opacity=".6"/>'
             f'<path d="M{rx_ - 11:.1f} {ry_:.1f}h22M{rx_:.1f} {ry_ - 11:.1f}v22" stroke="#1B2440" stroke-opacity=".45" stroke-width=".8"/>')
    s.append(poly([P(m - 1.7, y0 + d + .02, h), P(m + 1.7, y0 + d + .02, h), P(m, y0 + d + .02, h + 1.4)], '#FBF6EC'))
    # dome on a drum over the crossing
    dx, dy = P(m, y0 + d / 2, h)
    R = 2.1 * U * .9
    drum = 1.5 * U
    s.append(f'<rect x="{dx - R:.1f}" y="{dy - drum:.1f}" width="{2 * R:.1f}" height="{drum:.1f}" fill="{shade(col, .95)}" class="l"/>')
    for k in range(5):
        wx = dx - R + 6 + k * (2 * R - 12) / 4
        s.append(f'<path d="M{wx - 3:.1f} {dy - 8:.1f}v-12a3 3 0 0 1 6 0v12z" fill="#3A4670"/>')
    s.append(f'<ellipse cx="{dx:.1f}" cy="{dy - drum:.1f}" rx="{R + 3:.1f}" ry="5" fill="{shade(col, 1.05)}" class="l"/>')
    s.append(f'<path d="M{dx - R:.1f} {dy - drum:.1f}A{R:.1f} {R * 1.12:.1f} 0 0 1 {dx + R:.1f} {dy - drum:.1f}z" fill="{COPPER}" class="l"/>')
    for k in (-.5, 0, .5):
        s.append(f'<path d="M{dx + k * R:.1f} {dy - drum:.1f}Q{dx + k * R * .55:.1f} {dy - drum - R * .9:.1f} {dx:.1f} {dy - drum - R * 1.1:.1f}" fill="none" stroke="#1B2440" stroke-opacity=".25" stroke-width="1"/>')
    s.append(f'<path d="M{dx - R * .55:.1f} {dy - drum - R * .55:.1f}q{R * .25:.1f} {-R * .35:.1f} {R * .55:.1f} {-R * .42:.1f}" fill="none" stroke="#FBF6EC" stroke-opacity=".5" stroke-width="2.2" stroke-linecap="round"/>')
    ly = dy - drum - R * 1.1
    s.append(f'<rect x="{dx - 6:.1f}" y="{ly - 14:.1f}" width="12" height="14" fill="#FBF6EC" class="l"/><path d="M{dx - 8:.1f} {ly - 13:.1f}a8 7 0 0 1 16 0z" fill="{COPPER}" class="l"/>'
             f'<path d="M{dx:.1f} {ly - 20:.1f}v-12M{dx - 4:.1f} {ly - 27:.1f}h8" stroke="{MUST}" stroke-width="2" stroke-linecap="round"/>')
    # front towers flanking the facade
    s.append(tower(x0 - .3, y0 + d - 1.5, 1.8, 7.0, '#EFE3C8'))
    s.append(tower(x0 + w - 1.5, y0 + d - 1.5, 1.8, 7.0, '#EFE3C8'))
    add(P(m, y0 + d / 2)[1], '<g class="hw-landmark hw-cathedral">' + ''.join(s) + '</g>')


# ------------------------------------------------------------------ the route
WAY = [(-0.6, 3.0), (12.6, 3.0), (12.6, 12.6), (18.4, 12.6), (19.6, 14.4), (22.4, 14.4), (23.6, 12.6), (27.4, 12.6), (27.4, 15.2),
       (24.2, 15.2), (24.2, 19.8), (27.4, 19.8), (27.4, 21.8), (34.4, 21.8), (34.4, 19.4)]
RAD = [0, 2.2, 2.2, 1.1, 1.1, 1.1, 1.1, 1.2, 1.1, 1.1, 1.1, 0.9, 0.9, 1.2, 0]


def route_path():
    s = [P(*w) for w in WAY]
    d = f'M{s[0][0]:.1f} {s[0][1]:.1f}'
    segs = []   # for sampling: ('L', p0, p1) / ('Q', p0, c, p1)
    cur = s[0]
    for i in range(1, len(s) - 1):
        a, b, c = s[i - 1], s[i], s[i + 1]
        r = RAD[i] * U
        def towards(p, q, dist):
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            t = min(.5, dist / L)
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        p1 = towards(b, a, r)
        p2 = towards(b, c, r)
        d += f'L{p1[0]:.1f} {p1[1]:.1f}Q{b[0]:.1f} {b[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
        segs.append(('L', cur, p1)); segs.append(('Q', p1, b, p2)); cur = p2
    d += f'L{s[-1][0]:.1f} {s[-1][1]:.1f}'
    segs.append(('L', cur, s[-1]))
    # sample
    samples = []
    for seg in segs:
        n = 80
        for k in range(n):
            t = k / n
            if seg[0] == 'L':
                p = (seg[1][0] + (seg[2][0] - seg[1][0]) * t, seg[1][1] + (seg[2][1] - seg[1][1]) * t)
            else:
                a, c, b = seg[1], seg[2], seg[3]
                p = ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
            samples.append(p)
    samples.append(s[-1])
    acc = [0.0]
    for i in range(1, len(samples)):
        acc.append(acc[-1] + math.hypot(samples[i][0] - samples[i - 1][0], samples[i][1] - samples[i - 1][1]))
    return d, samples, acc


RD, SAMPLES, ACC = route_path()
TOTAL = ACC[-1]


def at(p):
    target = p * TOTAL
    for i in range(1, len(ACC)):
        if ACC[i] >= target:
            t = (target - ACC[i - 1]) / max(1e-6, ACC[i] - ACC[i - 1])
            a, b = SAMPLES[i - 1], SAMPLES[i]
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return SAMPLES[-1]


def frac(gx, gy):
    x, y = P(gx, gy)
    i = min(range(len(SAMPLES)), key=lambda k: (SAMPLES[k][0] - x) ** 2 + (SAMPLES[k][1] - y) ** 2)
    return ACC[i] / TOTAL


def wpath(seq):
    q = [P(*w) for w in seq]
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q)


# ------------------------------------------------------------------ occlusion guard
CLAMPS = []
RW = [((sx - OX) / (U * C30), (sy - OY) / (U * S30)) for sx, sy in SAMPLES]   # (gx-gy, gx+gy) of each route sample


def max_height(x0, y0, w, d, band=.95, margin=.45):
    """Tallest a box on this footprint can be without covering any route sample behind it.
    A point of height z at ground (gx,gy) lands on the same screen spot as ground point (rx,ry)
    when gx-gy == rx-ry and z == ((gx+gy)-(rx+ry))/2."""
    best = 99.0
    cmin, cmax = x0 - (y0 + d), x0 + w - y0
    for c, rs in RW[::3]:
        if c < cmin - band or c > cmax + band:
            continue
        smin = 99.0
        for k in range(5):
            cc = c - band + k * band / 2
            lo = max(2 * x0 - cc, 2 * y0 + cc)
            hi = min(2 * (x0 + w) - cc, 2 * (y0 + d) + cc)
            if lo <= hi:
                smin = min(smin, lo)
        if smin < 99 and smin > rs - .2:
            best = min(best, (smin - rs) / 2 - margin)
    return best


def occludes(gx, gy, r, h):
    return h > max_height(gx - r * .6, gy - r * .6, r * 1.2, r * 1.2, band=.4 + r * .5, margin=.2)


# ------------------------------------------------------------------ ground
def diamond(x0, y0, w, d, fill, extra=''):
    return poly([P(x0, y0), P(x0 + w, y0), P(x0 + w, y0 + d), P(x0, y0 + d)], fill, extra, line=False)


ground.append(f'<rect width="{W}" height="{H}" fill="{GROUND}"/>')
# secondary streets (grid) and squares
for (x0, y0, w, d) in [(-14, -0.6, 48, 1.6), (11.4, -12, 2.4, 40), (-14, 11.4, 48, 2.4), (26.2, -12, 2.4, 44), (-14, 20.6, 50, 2.4), (5.2, 4.6, 1.6, 22), (19.8, -12, 1.6, 12)]:
    ground.append(diamond(x0, y0, w, d, STREET))
for (x0, y0, w, d, f) in [(-0.8, 4.4, 8.6, 5.8, PLAZA), (14.4, 4.6, 8.2, 5.8, PLAZA), (17.0, 13.8, 7.6, 4.2, PLAZA), (28.6, 17.2, 11.2, 6.8, PLAZA),
                          (19.6, 16.2, 6.0, 5.4, GRASS), (7.4, 14.4, 3.6, 5.2, GRASS)]:
    ground.append(diamond(x0, y0, w, d, f))
# paving lines on squares
for (x0, y0, w, d) in [(-0.8, 4.4, 8.6, 5.8), (14.4, 4.6, 8.2, 5.8), (28.6, 17.2, 11.2, 6.8)]:
    for k in range(1, int(w)):
        a, b = P(x0 + k, y0), P(x0 + k, y0 + d)
        ground.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#1B2440" stroke-opacity=".05"/>')
# the route: curb, cobbles, centre line, completed part
ground.append(f'<path d="{RD}" fill="none" stroke="#C9B48D" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>')
ground.append(f'<path d="{RD}" fill="none" stroke="url(#hw-cobble)" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/>')
ground.append(f'<path id="hw-route" d="{RD}" fill="none" stroke="#9C845C" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="2 7" stroke-linecap="round"/>')
ground.append(f'<path class="hw-progress" d="{RD}" fill="none" stroke="{REDINK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')

# ------------------------------------------------------------------ city
# stage 1: back row + civic building behind the start square
palace(-0.4, -5.2, 9.6, 3.2, 3.0)
row(-6.8, -4.6, 6.0, 2.4, heights=(2.4, 3.2))
row(-7.0, 4.6, 5.2, 2.6, axis='y', heights=(2.2, 3.0))
# stage 1 square (front of leg 1): ad column, bench, lamps, small trees
ad_column(3.2, 6.6)
bench(0.4, 5.0)
lamp(6.2, 5.0)
tree(1.0, 8.6, .9, 1.4)
tree(7.0, 8.8, .8, 1.3, 1)
# blocks south-west (front, away from the route)
row(-0.6, 11.0, 4.6, 2.2, heights=(2.2, 3.0))
row(7.6, 6.2, 3.6, 2.6, axis='y', heights=(2.2, 2.8))
house(7.6, 10.2, 3.2, 1.6, 2.4, '#F2E6CF', 'gable')
row(-0.6, 14.4, 7.4, 2.4, heights=(2.4, 3.4))
row(-0.2, 23.4, 11.0, 2.4, heights=(2.4, 3.4))
row(11.4, 23.4, 7.0, 2.4, heights=(2.4, 3.2))
tree(8.8, 16.4, .9, 1.5)
tree(10.2, 18.6, .8, 1.3, 1)
# stage 2: church behind the corner, monument square right of leg 2
church(15.4, -4.0)
row(21.6, -4.4, 6.4, 2.6, heights=(2.8, 3.8), roofs=('mansard', 'gable'))
column_monument(18.4, 7.4)
tree(21.4, 5.6, .85, 1.4)
lamp(15.4, 9.6)
bench(16.0, 5.0)
row(29.0, -2.0, 7.0, 2.6, axis='y', heights=(2.8, 3.6))
# stage 3: the narrow lane — tight townhouses behind it, details on their facades
LANE = []
x = 15.0
for (w, h, col, roof) in [(1.8, 3.2, '#F4E2BC', 'gable'), (2.2, 3.8, '#E3E6D6', 'mansard'), (1.6, 2.8, '#F0D6C6', 'gable'),
                          (2.4, 3.4, '#FBF6EC', 'gable'), (1.8, 3.0, '#EBD9B8', 'mansard'), (2.0, 3.6, '#F2E6CF', 'gable')]:
    LANE.append((x, w, h))
    house(x, 9.0, w, 2.3, h, col, roof)
    x += w
house(25.0, 9.2, 1.4, 2.1, 2.6, '#F4E2BC', 'gable-y')
fountain(21.0, 12.9, 1.15)
# front of the lane: low wall + trees + a café corner
tree(14.6, 15.6, .8, 1.3, 1)
tree(19.0, 18.0, .85, 1.4)
lamp(17.4, 14.2)
# stage 3: the detour loop through the park, past a bandstand
pavilion(20.8, 18.6)
tree(18.8, 20.8, .9, 1.5)
tree(22.8, 21.0, 1.0, 1.6, 1)
lamp(28.8, 16.6)
# stage 4: the cathedral square at the end
cathedral(32.6, 10.4)
umbrella(37.8, 19.8)
umbrella(39.2, 21.6, TEAL)
lamp(31.0, 23.6)
tree(40.4, 23.8, .9, 1.4)

row(17.6, 23.4, 9.0, 2.4, heights=(2.2, 3.0))
row(28.8, 28.0, 9.0, 2.4, heights=(2.4, 3.0))
# far edges, kept simple (they fade out)
row(-12.0, -4.6, 5.0, 2.4, heights=(2.0, 2.8))
row(-10.0, 4.6, 2.4, 2.6, axis='y')
row(-8.0, 14.4, 6.6, 2.4)
row(36.0, -1.0, 8.0, 2.4, axis='y', heights=(2.6, 3.4))
row(32.0, -10.0, 8.0, 2.4, heights=(2.6, 3.2))
row(4.0, -11.6, 8.0, 2.4, heights=(2.4, 3.2))

# ------------------------------------------------------------------ story markers and points of interest
F02, F03, F04 = frac(12.6, 3.0), frac(26.0, 12.6), frac(27.4, 21.1)
F_JOIN, F_TURN, F_BACK, F_BAND = frac(5.4, 3.0), frac(27.4, 14.6), frac(27.4, 19.8), frac(24.2, 17.4)
STAGES = [0.0, F02, F03, F04]
for i, p in enumerate(STAGES):
    x, y = at(p)
    ground.append(f'<g class="hw-cp" data-at="{p:.4f}" transform="translate({x:.1f} {y:.1f})">'
                  f'<ellipse rx="16" ry="9" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.6"/>'
                  f'<ellipse rx="11" ry="6" fill="none" stroke="#1B2440" stroke-opacity=".4" stroke-dasharray="2 2"/>'
                  f'<text y="3.6" text-anchor="middle" font-family="Courier Prime, monospace" font-weight="700" font-size="10" fill="#1B2440">0{i + 1}</text></g>')


def poi(kind, at_, span, act=''):
    return f'class="hw-poi hw-poi-{kind}" data-at="{at_:.4f}" data-span="{span:.4f}" data-act="{act}"'


def tag(x, y, color, key, text, width=84):
    return (f'<g transform="translate({x:.1f} {y:.1f})"><rect x="{-width / 2:.1f}" y="-11" width="{width}" height="22" rx="11" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.2"/>'
            f'<circle cx="{-width / 2 + 11:.1f}" cy="0" r="4.5" fill="{color}"/>'
            f'<text data-label="{key}" x="{-width / 2 + 21:.1f}" y="3.8" font-family="Courier Prime, monospace" font-weight="700" font-size="10.5" letter-spacing=".6" fill="#1B2440">{text}</text></g>')


# step 1: the companion waits on the route and joins; a free second seat
jx, jy = at(F_JOIN)
overlay.append(f'<g {poi("join", F_JOIN, .05)} transform="translate({jx + 4:.1f} {jy - 96:.1f})"><g class="hw-pop">'
               f'<path d="M-22 -14h44v8a5 5 0 0 0 0 10v8h-44v-8a5 5 0 0 0 0 -10z" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.4"/>'
               f'<path d="M-9 -12v24" stroke="#1B2440" stroke-opacity=".35" stroke-dasharray="2 2"/>'
               f'<text x="7" y="5.5" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-weight="800" font-size="15" fill="{REDINK}">+1</text>'
               f'<path d="M-18 -4l3 3 5 -6" fill="none" stroke="{TEAL}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g></g>')

# step 2: three walks ahead from checkpoint 02: short, balanced (theirs), full
mid2, span2 = (F02 + F03) / 2, (F03 - F02) / 2 + .04
i0 = next(k for k in range(len(ACC)) if ACC[k] / TOTAL >= F02)
bal = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in SAMPLES[i0::5] + [SAMPLES[-1]])
SHORT = [(12.6, 3.0), (11.9, 3.9), (11.9, 22.5), (34.4, 22.5)]
FULL = [(12.6, 3.0), (13.5, 2.3), (27.9, 2.3), (27.9, 9.0), (40.8, 9.0), (40.8, 24.6), (35.2, 24.6), (34.6, 22.6)]
ground.append(f'<g {poi("pace", mid2, span2)} fill="none" stroke-linecap="round" stroke-linejoin="round"><g class="hw-pop">'
              f'<path d="{wpath(FULL)}" stroke="#FBF6EC" stroke-width="9"/><path d="{wpath(FULL)}" stroke="{MUST}" stroke-width="4.5" stroke-dasharray="1 9"/>'
              f'<path d="{wpath(SHORT)}" stroke="#FBF6EC" stroke-width="9"/><path d="{wpath(SHORT)}" stroke="{TEAL}" stroke-width="4.5" stroke-dasharray="1 9"/>'
              f'<path d="{bal}" stroke="{REDINK}" stroke-opacity=".75" stroke-width="4.5" stroke-dasharray="1 9"/></g></g>')
overlay.append(f'<g {poi("pace-tags", mid2, span2)}><g class="hw-pop">'
               + tag(*P(11.9, 17.0, .6), TEAL, 'short', 'SHORT') + tag(*P(16.2, 12.6, 3.6), REDINK, 'balanced', 'BALANCED', 96)
               + tag(*P(21.0, 2.3, 1.2), MUST, 'full', 'FULL') + '</g></g>')

# step 3: the planned line runs straight on; they turn into the park instead
mid3, span3 = (F03 + F_BACK) / 2, (F_BACK - F03) / 2 + .03
ground.append(f'<g {poi("planned", mid3, span3)}><g class="hw-pop"><path d="{wpath([(27.4, 14.2), (27.4, 20.4)])}" fill="none" stroke="#1B2440" stroke-width="3" stroke-dasharray="7 6" stroke-linecap="round"/>'
              f'<g transform="translate({P(27.4, 17.6)[0]:.1f} {P(27.4, 17.6)[1]:.1f})"><circle r="9" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.2"/><path d="M-3.5 -3.5l7 7M3.5 -3.5l-7 7" stroke="#1B2440" stroke-width="1.8" stroke-linecap="round"/></g></g></g>')
tx_, ty_ = P(27.0, 14.9)
overlay.append(f'<g {poi("detour", F_TURN, .045)} transform="translate({tx_:.1f} {ty_ - 30:.1f})"><g class="hw-pop">'
               f'<path d="M0 30v-16" stroke="#1B2440" stroke-width="1.6"/><rect x="-15" y="-12" width="30" height="24" rx="5" fill="{MUST}" stroke="#1B2440" stroke-width="1.3"/>'
               f'<path d="M7 5v-5a4 4 0 0 0 -4 -4h-10M-3 -9l-5 5 5 5" fill="none" stroke="#1B2440" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
overlay.append(f'<g {poi("band", F_BAND, .035, "look-back")}></g>')

# step 4: at the cathedral they look up and ask; the answer comes back
ex, ey = at(1.0)
overlay.append(f'<g {poi("ask-q", 1.0, .07, "look-up point")} transform="translate({ex + 26:.1f} {ey - 104:.1f})"><g class="hw-pop">'
               f'<path d="M-15 -15h30a6 6 0 0 1 6 6v14a6 6 0 0 1 -6 6h-18l-9 8v-8h-3a6 6 0 0 1 -6 -6v-14a6 6 0 0 1 6 -6z" fill="{NAVY}"/>'
               f'<text x="0" y="6.5" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-weight="800" font-size="19" fill="#FBF6EC">?</text></g></g>')
overlay.append(f'<g {poi("ask-a", 1.0, .03)} transform="translate({ex + 96:.1f} {ey - 160:.1f})"><g class="hw-pop">'
               f'<path d="M-46 -22h92a7 7 0 0 1 7 7v28a7 7 0 0 1 -7 7h-60l-16 13 3 -13h-19a7 7 0 0 1 -7 -7v-28a7 7 0 0 1 7 -7z" fill="#FBF6EC" stroke="#1B2440" stroke-width="1.4"/>'
               f'<g fill="{TEAL}">' + ''.join(f'<rect x="{-38 + k * 5}" y="{-2 - hh / 2}" width="3" height="{hh}" rx="1.5"/>' for k, hh in enumerate((6, 12, 18, 10, 22, 14, 8))) + '</g>'
               f'<path d="M0 -9h36M0 -1h30M0 7h22" stroke="#1B2440" stroke-opacity=".45" stroke-width="2.4" stroke-linecap="round"/></g></g>')

# carved details on the lane facades stay as decoration
for (gx, gy, gz), fn in zip([(15.9, 11.3, .45), (19.6, 11.3, 2.2), (24.6, 11.3, 1.25)], [
        lambda x, y: f'<path d="M{x - 6:.1f} {y + 10:.1f}v-12q6 -8 12 0v12z" fill="#7A5236" stroke="#1B2440" stroke-width=".8"/><path d="M{x - 9:.1f} {y - 3:.1f}q9 -12 18 0" fill="none" stroke="{MUST}" stroke-width="2"/>',
        lambda x, y: f'<path d="M{x - 5:.1f} {y + 8:.1f}v-9q5 -7 10 0v9z" fill="#D9C7A2" stroke="#1B2440" stroke-width=".8"/><path d="M{x - 2:.1f} {y + 7:.1f}l1 -8a2 2 0 1 1 2 0l1 8z" fill="{COPPER}"/>',
        lambda x, y: f'<path d="M{x - 8:.1f} {y - 6:.1f}h14" stroke="#1B2440" stroke-width="1.6"/><path d="M{x + 2:.1f} {y - 6:.1f}l-6 4" stroke="#1B2440" stroke-width="1"/><ellipse cx="{x:.1f}" cy="{y + 3:.1f}" rx="6" ry="7" fill="{MUST}" stroke="#1B2440" stroke-width="1"/>']):
    x, y = P(gx, gy, gz)
    add(y + 40, f'<g>{fn(x, y)}</g>')

# passers-by who walk straight past the details (time-based, CSS)
def passerby(cls, col, at):
    x, y = at
    return (f'<g class="hw-passer {cls}" transform="translate({x:.1f} {y:.1f})"><g class="hw-pb"><ellipse cy="1" rx="7" ry="2.4" fill="#1B2440" opacity=".14"/>'
            f'<g class="hw-pl a"><path d="M0 -12v12" stroke="#6E6656" stroke-width="3" stroke-linecap="round"/></g>'
            f'<g class="hw-pl b"><path d="M0 -12v12" stroke="#7D7563" stroke-width="3" stroke-linecap="round"/></g>'
            f'<path d="M-4.5 -11c0-9 2-14 4.5-14s4.5 5 4.5 14z" fill="{col}" stroke="#1B2440" stroke-opacity=".5" stroke-width=".8"/>'
            f'<circle cx="0.5" cy="-29" r="4" fill="#C9AE92"/><path d="M1 -27.5l2.6 2.4" stroke="#1B2440" stroke-width=".8"/><rect x="2.6" y="-26" width="3" height="5" rx="1" fill="#1B2440"/></g></g>')
pa, pb = P(26.0, 12.15), P(14.6, 12.15)
mid = lambda t: (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t)
overlay_pass = (f'<g class="hw-passers" style="--pa-x:{pa[0]:.1f}px;--pa-y:{pa[1]:.1f}px;--pb-x:{pb[0]:.1f}px;--pb-y:{pb[1]:.1f}px">'
                + passerby('p1', '#A59C8A', mid(.3)) + passerby('p2', '#B8AE99', mid(.72)) + '</g>')
add(P(20, 12.2)[1], overlay_pass)


# ------------------------------------------------------------------ the Hermit (feet at 0,0, facing right)
def hermit():
    """Side view, facing right, feet at (0,0), ~66 units tall. Joints (rotated by the component):
    hips (0,-26) -> knees (0,-13.6); shoulders (0,-45) -> elbows (0,-35.5); neck (0,-48.5)."""
    skin, beard, jacket, jacket_d, trousers = '#E3AE88', '#DCD3C2', TEAL, '#23705E', '#26305A'
    def leg(side, col, shoe):
        return (f'<g class="hw-leg hw-leg-{side}">'
                f'<path d="M-3.2 -27 h6.4 l-.5 14 h-5.4z" fill="{col}"/>'
                f'<circle cx="0" cy="-13.6" r="2.75" fill="{col}"/><g class="hw-shin"><path d="M-2.7 -13.8 h5.4 l-.3 10.6 h-4.8z" fill="{col}"/>'
                f'<path d="M-3.2 -3.6 h7.2 q4 .2 4 3.6 h-11.2z" fill="{shoe}"/><path d="M-3.2 -.6h11.2" stroke="#FBF6EC" stroke-width="1"/></g></g>')
    def arm(side, col):
        return (f'<g class="hw-arm hw-arm-{side}">'
                f'<path d="M-2.8 -46 q-.6 5.6 -.4 10.8 h5 q.2 -5.6 .6 -10.8z" fill="{col}"/>'
                f'<circle cx="0" cy="-35.5" r="2.4" fill="{col}"/><g class="hw-fore"><path d="M-2.4 -36 l.2 9 h4.4 l.2 -9z" fill="{col}"/><circle cx="0" cy="-25.4" r="2.7" fill="{skin}"/></g></g>')
    return f'''<g class="hw-hermit" data-d="0" transform="translate(0 0)">
<ellipse class="hw-h-shadow" cx="0" cy="0" rx="13" ry="3.6" fill="#1B2440" opacity=".2"/>
<g class="hw-h-body">
{leg('b', '#1B2440', '#2B2018')}
{arm('b', jacket_d)}
<g class="hw-pack"><rect x="-14.2" y="-46.5" width="10" height="18" rx="3.6" fill="{REDINK}" stroke="#1B2440" stroke-width=".9"/><path d="M-14.2 -40.2h10" stroke="#1B2440" stroke-opacity=".45" stroke-width=".9"/><rect x="-12.2" y="-36.4" width="6" height="5.4" rx="1.4" fill="#A93724"/>
<g class="hw-charm"><path d="M-13.4 -33 v3" stroke="#1B2440" stroke-width=".7"/><rect x="-15.6" y="-30.4" width="4.4" height="6" rx="1.6" fill="{TEAL}" stroke="#1B2440" stroke-width=".6"/><path d="M-14.3 -28.6v2.4M-13.4 -29.2v3.6M-12.5 -28.6v2.4" stroke="{MUST}" stroke-width=".6"/></g></g>
<path class="hw-torso" d="M-6.4 -47.4 Q-8 -36 -6 -24 Q0 -22.8 5.6 -24 Q7 -36 5.6 -47.4 Q0 -50.6 -6.4 -47.4z" fill="{jacket}" stroke="#1B2440" stroke-width=".9"/>
<path d="M-6.2 -46.8 q4.4 4.4 -1 21.6" fill="none" stroke="#8F2C1C" stroke-width="1.7"/>
<path d="M1.6 -46.6 v20.4" stroke="#1B2440" stroke-opacity=".35" stroke-width=".8"/>
<path d="M2.6 -36.6 h2.4" stroke="#1B2440" stroke-opacity=".35" stroke-width=".8"/>
<path class="hw-hood" d="M-7.8 -46.8 q-2.4 -5.4 1.6 -7.4 q3 2.4 5.6 4.6 q-3.4 3.2 -7.2 2.8z" fill="{jacket_d}" stroke="#1B2440" stroke-width=".8"/>
{leg('f', trousers, '#3A2A1E')}
<g class="hw-head">
<path d="M-1.6 -49.4 h4 v3 h-4z" fill="{skin}"/>
<ellipse cx="0.8" cy="-55.6" rx="6.2" ry="6.8" fill="{skin}"/>
<path d="M-4.4 -52.6 q1.8 8 6.4 8 q4.6 0 5.6 -6.2 q-1.6 1.6 -4.8 1.2 q-2.6 -.6 -7.2 -3z" fill="{beard}"/>
<path d="M2.4 -51.2 q1.6 .8 3.2 0" fill="none" stroke="#A99E8B" stroke-width=".7"/>
<path d="M-5.6 -57.6 q-.2 -7.2 6.4 -7.4 q5.8 0 6.6 5.6 q-3.4 -2.6 -6.8 -2.2 q-3.8 .4 -6.2 4z" fill="#A69C8C"/>
<circle cx="4.1" cy="-56.6" r=".95" fill="#1B2440"/><path d="M2.8 -58.8 q1.4 -.9 2.8 0" fill="none" stroke="#6E6656" stroke-width=".7"/>
<path d="M6.7 -55.6 l1.7 1.8 -1.9 .5" fill="{skin}" stroke="#B88660" stroke-width=".6"/>
<g class="hw-phones"><path d="M-2.2 -59.4 Q-2.6 -67.6 2 -67.4 Q7.2 -67 7 -60" fill="none" stroke="{MUST}" stroke-width="2.6" stroke-linecap="round"/>
<rect x="-4.6" y="-59.8" width="5" height="8.4" rx="2.4" fill="{MUST}" stroke="#1B2440" stroke-width=".8"/>
<path d="M-3.1 -57.8v4.4M-1.6 -58.4v5.6M-.1 -57.8v4.4" stroke="#1B2440" stroke-opacity=".4" stroke-width=".6" stroke-linecap="round"/></g>
<g class="hw-waves" fill="none" stroke="{MUST}" stroke-width="1.5" stroke-linecap="round"><path class="w1" d="M11 -61 q3 3.4 0 7"/><path class="w2" d="M14.2 -63.4 q4.8 5.8 0 11.8"/><path class="w3" d="M17.4 -65.8 q6.6 8.2 0 16.6"/></g>
</g>
{arm('f', jacket)}
<g class="hw-cup" opacity="0"><path d="M2.6 -31.6 h5.2 l-.8 6.2 h-3.6z" fill="#FBF6EC" stroke="#1B2440" stroke-width=".8"/><path d="M4.4 -34 q1.4 -1.6 0 -3.4 M6.4 -34 q1.4 -1.6 0 -3.4" fill="none" stroke="#1B2440" stroke-opacity=".5" stroke-width=".7"/></g>
</g>
</g>'''


def companion():
    """The second walker (free seat): blue coat, mustard scarf, tote bag, own headphones. Same joints as the Hermit."""
    skin, coat, coat_d, trousers, hair = '#D9A27E', '#3E5BA6', '#2F4785', '#1B2440', '#4A3426'
    def leg(side, col, shoe):
        return (f'<g class="hw-leg hw-leg-{side}">'
                f'<path d="M-3 -27 h6 l-.5 14 h-5z" fill="{col}"/>'
                f'<circle cx="0" cy="-13.6" r="2.55" fill="{col}"/><g class="hw-shin"><path d="M-2.5 -13.8 h5 l-.3 10.6 h-4.4z" fill="{col}"/>'
                f'<path d="M-3 -3.4 h6.8 q3.6 .2 3.6 3.4 h-10.4z" fill="{shoe}"/><path d="M-3 -.6h10.4" stroke="#FBF6EC" stroke-width="1"/></g></g>')
    def arm(side, col):
        return (f'<g class="hw-arm hw-arm-{side}">'
                f'<path d="M-2.6 -46 q-.6 5.6 -.4 10.8 h4.8 q.2 -5.6 .6 -10.8z" fill="{col}"/>'
                f'<circle cx="0" cy="-35.5" r="2.3" fill="{col}"/><g class="hw-fore"><path d="M-2.3 -36 l.2 9 h4.2 l.2 -9z" fill="{col}"/><circle cx="0" cy="-25.6" r="2.6" fill="{skin}"/></g></g>')
    return f'''<g class="hw-companion" data-d="0" transform="translate(0 0)">
<ellipse cx="0" cy="0" rx="12" ry="3.4" fill="#1B2440" opacity=".2"/>
<g class="hw-h-body">
{leg('b', '#141B33', '#3A2A1E')}
{arm('b', coat_d)}
<g class="hw-tote"><path d="M-12.6 -37 h8 l1 11 h-10z" fill="#F2E6CF" stroke="#1B2440" stroke-width=".8"/><path d="M-10.8 -37 q2.4 -7 6 -9" fill="none" stroke="#1B2440" stroke-width=".9"/><path d="M-10 -32h4" stroke="{REDINK}" stroke-width="1.2"/></g>
<path d="M-6 -47.2 Q-7.6 -36 -6.4 -22.8 Q0 -21.6 5.8 -22.8 Q6.8 -36 5.4 -47.2 Q0 -50.2 -6 -47.2z" fill="{coat}" stroke="#1B2440" stroke-width=".9"/>
<path d="M1.4 -46.6 v23.4" stroke="#1B2440" stroke-opacity=".3" stroke-width=".8"/>
<circle cx="3.2" cy="-41" r=".8" fill="#FBF6EC"/><circle cx="3.2" cy="-36" r=".8" fill="#FBF6EC"/><circle cx="3.2" cy="-31" r=".8" fill="#FBF6EC"/>
<path d="M-5.6 -47.6 q5.4 3 11 .4 l-.6 3.4 q-5 2 -10 -.4z" fill="{MUST}" stroke="#1B2440" stroke-width=".7"/><path d="M-4.4 -45 l-1.4 7 2.6 .4 1 -7z" fill="{MUST}" stroke="#1B2440" stroke-width=".6"/>
{leg('f', trousers, '#2B2018')}
<g class="hw-head">
<path d="M-1.5 -49.6 h3.8 v3 h-3.8z" fill="{skin}"/>
<ellipse cx="0.8" cy="-55.4" rx="5.8" ry="6.4" fill="{skin}"/>
<path d="M-5.2 -54.6 q-1.4 -9.4 6 -10 q6.4 -.2 6.4 6 q-3 -2.6 -6.2 -2.4 q-2.6 .4 -3.4 2.2 q-.4 3.6 -2.8 4.2z" fill="{hair}"/>
<circle cx="-5.6" cy="-60.6" r="3.2" fill="{hair}"/>
<circle cx="4.1" cy="-56" r=".9" fill="#1B2440"/><path d="M3.4 -52.4 q1.4 .9 2.8 0" fill="none" stroke="#8C4A3A" stroke-width=".8" stroke-linecap="round"/>
<path d="M6.4 -55.2 l1.5 1.7 -1.7 .4" fill="{skin}" stroke="#B2785A" stroke-width=".6"/>
<g class="hw-phones"><path d="M-2.2 -59.2 Q-2.6 -66.8 1.8 -66.6 Q6.6 -66.2 6.6 -59.8" fill="none" stroke="{MUST}" stroke-width="2.4" stroke-linecap="round"/>
<rect x="-4.4" y="-59.2" width="4.6" height="7.6" rx="2.2" fill="{MUST}" stroke="#1B2440" stroke-width=".8"/></g>
<g class="hw-waves" fill="none" stroke="{MUST}" stroke-width="1.4" stroke-linecap="round"><path class="w1" d="M10.4 -60.6 q2.8 3.2 0 6.6"/><path class="w2" d="M13.4 -62.8 q4.4 5.4 0 11"/></g>
</g>
{arm('f', coat)}
</g>
</g>'''



# ------------------------------------------------------------------ assemble
x0, y0 = at(0.0)
objects.sort(key=lambda o: o[0])
obj_svg = '\n'.join(f'<g data-d="{d:.1f}">{s}</g>' for d, s in objects)
defs = (f'<defs><style>.hw-svg .l{{stroke:#1B2440;stroke-opacity:.62;stroke-width:1px;stroke-linejoin:round}}.hw-svg .t{{stroke-width:.6px}}</style><pattern id="hw-cobble" width="12" height="8" patternUnits="userSpaceOnUse"><rect width="12" height="8" fill="#DCCAA4"/>'
        f'<rect x="1" y="1" width="5" height="2.6" rx="1.2" fill="#CDB991"/><rect x="7" y="1.4" width="4" height="2.4" rx="1.2" fill="#D3C09A"/>'
        f'<rect x="3.4" y="4.8" width="5" height="2.4" rx="1.2" fill="#CDB991"/><rect x="-1.6" y="5" width="3.6" height="2.4" rx="1.2" fill="#D3C09A"/></pattern>'
        f'<linearGradient id="hw-fade-x" x1="0" x2="1"><stop offset="0" stop-color="{PAPER}"/><stop offset=".09" stop-color="{PAPER}" stop-opacity="0"/>'
        f'<stop offset=".91" stop-color="{PAPER}" stop-opacity="0"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>'
        f'<linearGradient id="hw-fade-y" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{PAPER}"/><stop offset=".08" stop-color="{PAPER}" stop-opacity="0"/>'
        f'<stop offset=".9" stop-color="{PAPER}" stop-opacity="0"/><stop offset="1" stop-color="{PAPER}"/></linearGradient></defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="hw-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="hw-art-t" '
       f'data-w="{W}" data-h="{H}" data-start="{x0:.1f},{y0:.1f}">'
       f'<title id="hw-art-t">Illustration: the Hermit and a companion, both wearing headphones, walk a winding route through an old European town. They choose between a short, a balanced and a full walk, take a detour through a park past a bandstand, and stop in front of a great domed cathedral to ask about it.</title>'
       f'{defs}<g class="hw-ground">{"".join(ground)}</g>'
       f'<g class="hw-objects">{obj_svg}\n{companion()}\n{hermit()}</g>'
       f'<rect class="hw-fade" width="{W}" height="{H}" fill="url(#hw-fade-x)" pointer-events="none"/><rect class="hw-fade" width="{W}" height="{H}" fill="url(#hw-fade-y)" pointer-events="none"/>'
       f'<g class="hw-overlay">{"".join(overlay)}</g></svg>')
# park the Hermit at the start of the route (no-JS state); the component takes over from there
svg = svg.replace('<g class="hw-hermit" data-d="0" transform="translate(0 0)">', f'<g class="hw-hermit" data-d="{y0:.1f}" transform="translate({x0:.1f} {y0:.1f}) scale(1.12)">')
cx_, cy_ = at(F_JOIN)
svg = svg.replace('<g class="hw-companion" data-d="0" transform="translate(0 0)">', f'<g class="hw-companion" data-d="{cy_:.1f}" data-join="{F_JOIN:.4f}" transform="translate({cx_:.1f} {cy_:.1f}) scale(-1.06 1.06)">')
out = Path(__file__).resolve().parent.parent / 'src/components/hermit-walk/hermit-walk.svg'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(svg, encoding='utf-8')
print(f'{out} {len(svg) // 1024} KB, route {TOTAL:.0f}px, {len(objects)} objects')
for c in CLAMPS: print('  ', c)
for nm, (x, y, w, d) in {'church': (13.7, -4.0, 7.7, 3.0), 'palace': (-0.4, -5.2, 9.6, 3.2), 'cathedral': (32.3, 10.4, 6.7, 6.2)}.items(): print('   room above', nm, round(max_height(x, y, w, d), 1))
