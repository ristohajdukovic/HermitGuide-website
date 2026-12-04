"""The Hermit and the companion: articulated side-view figures shared by the walk illustrations
(tools/hermit_walk_art.py, the isometric town; tools/hermit_street_art.py, the street). Feet at (0,0), facing right.
Joints the component rotates: hips (0,-26) -> knees (0,-13.6); shoulders (0,-45) -> elbows (0,-35.5); neck (0,-48.5)."""
MUST, REDINK, TEAL = '#E9B24C', '#C13F29', '#2C8A74'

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
