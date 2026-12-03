#!/usr/bin/env python3
"""One-off Task 03 migration, part 2: canvas pages -> next/templates (product data replaced by directives)."""
import re, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/t3')
R = Path('/home/claude/hermitguide-website')
SRC, T = R / 'src/canvas', R / 'next/templates'
ART = r'<svg class="art[\s\S]*?</svg>'
CANCEL = r'<svg class="cancel"[\s\S]*?</svg>'


def sub(text, old, new, n=1, regex=False):
    cnt = len(re.findall(old, text, re.S)) if regex else text.count(old)
    if n is not None and cnt != n:
        raise AssertionError(f'expected {n} match(es) of {old[:100]!r}, found {cnt}')
    return re.sub(old, lambda m: new, text, flags=re.S) if regex else text.replace(old, new)


def common(s):
    s = sub(s, '<li><a href="PM-Tour-Imperial-Vienna.dc.html">Imperial Vienna</a></li>', '[[hg:footer_tours]]')
    s = sub(s, r'const HG_INDEX = \[.*?\];', '[[hg:js:search_index]]', regex=True)
    s = sub(s, r'const SENT = \[.*?\];', '[[hg:js:demo]]', regex=True)
    s = sub(s, "'Play the story of stop 1, Vienna State Opera'", '[[hg:js:text:phone.play]]', n=None)
    s = sub(s, "'That was stop 1. In the app, the story of stop 2 starts when you reach the Secession.'", '[[hg:js:text:phone.caption_end]]', n=None)
    if 'tpop-empty' in s:
        s = sub(s, '<p class="tpop-empty">No tour for “{{q}}” yet. Vienna is available today; more cities are coming soon.</p>',
                '<p class="tpop-empty">[[hg:t:search.empty n=all.n_available_destinations]]</p>')
    return s


def phone(s):
    s = sub(s, '<span class="mono" style="font-size: 11px;">Imperial Vienna</span>', '<span class="mono" style="font-size: 11px;">[[hg:phone part=tour]]</span>')
    s = sub(s, '<span class="pill" style="font-size: 11px; padding: 3px 9px;">Stop 01 of 12</span>', '<span class="pill" style="font-size: 11px; padding: 3px 9px;">[[hg:phone part=stop_of]]</span>')
    s = sub(s, r'(<div class="np-art"><div class="stamp"><div class="stamp-in"><div class="stamp-art">)' + ART + CANCEL, None, regex=True) if False else s
    s = re.sub(r'(<div class="np-art"><div class="stamp"><div class="stamp-in"><div class="stamp-art">)' + ART + CANCEL,
               lambda m: m.group(1) + '[[hg:phone part=art]]', s, count=1, flags=re.S)
    assert '[[hg:phone part=art]]' in s
    s = sub(s, '<span class="stamp-name">Staatsoper</span>', '<span class="stamp-name">[[hg:phone part=stamp_name]]</span>')
    s = sub(s, '<span class="stamp-iss">Stop 01 of 12 · free</span>', '<span class="stamp-iss">[[hg:phone part=stamp_iss]]</span>')
    s = sub(s, '<p class="serif" style="font-size: 28px; line-height: 1;">Vienna State Opera</p>', '<p class="serif" style="font-size: 28px; line-height: 1;">[[hg:phone part=stop_name]]</p>')
    s = sub(s, '<span class="mono" style="font-size: 10px;">Opernring · you are here</span>', '<span class="mono" style="font-size: 10px;">[[hg:phone part=here]]</span>')
    return s


def board(s):
    return sub(s, r'(<div class="depb-grid">\n).*?(\n</div>\n</div>\n</section>)', None, regex=True) if False else \
        re.sub(r'(<div class="depb-grid">\n)(<a class="depb-e live".*?</a>)(\n</div>)', lambda m: m.group(1) + '[[hg:board]]' + m.group(3), s, count=1, flags=re.S)


def faqs(s, directive):
    return sub(s, r'(<div class="faq">)<details.*?</details>(</div>)', None, regex=True) if False else \
        re.sub(r'<div class="faq">(?:<details.*?</details>)+</div>', lambda m: f'<div class="faq">{directive}</div>', s, count=1, flags=re.S)


out = {}
for f in sorted(SRC.glob('PM-*.dc.html')):
    out[f.stem.replace('.dc', '')] = common(f.read_text(encoding='utf-8'))

# ---------------------------------------------------------------------------------------------------- Home
s = out['PM-Home']
s = phone(s)
s = board(s)
s = sub(s, r'<div class="tour-grid one">\n<article class="tourcard feat-tour".*?</article>\n</div>', '[[hg:featured list=home.featured variant=home]]', regex=True)
s = sub(s, '<p>Buy once, keep it for life. 2 phones included: a companion walks with you on their own phone.</p>', '<p>[[hg:t:home.bring]]</p>')
s = sub(s, '<p>Short 1 h 30 · Balanced 2 h · Full 2 h 30. Pick what fits your day.</p>', '<p>[[hg:t:home.pace tour=@home.featured]]</p>')
s = sub(s, r'<ul class="pmc-grid">.*?</ul>', '<ul class="pmc-grid">[[hg:stories list=home.stories]]</ul>', regex=True)
s = faqs(s, '[[hg:faq list=home.faq]]')
out['PM-Home'] = s

# ---------------------------------------------------------------------------------------------------- Tours
s = out['PM-Tours']
s = sub(s, r'<div class="tour-grid">\n<article class="tourcard".*?</article>\n</div>', '[[hg:featured list=tours.featured]]', regex=True)
for g in ('ct', 'ci', 'th', 'av', 'du', 'pr', 'la'):
    pass
s = re.sub(r'(<ul class="fo-list" role="group" aria-label="([^"]+)">)(.*?)(</ul>)',
           lambda m: m.group(1) + '[[hg:filter group=' + {'Country': 'ct', 'City': 'ci', 'Theme': 'th', 'Availability': 'av', 'Duration': 'du',
                                                         'Price': 'pr', 'Narration language': 'la'}[m.group(2)] + ']]' + m.group(4), s, flags=re.S)
assert s.count('[[hg:filter group=') == 7
s = sub(s, r'<ul class="lc-grid tl-grid">.*?</ul>', '<ul class="lc-grid tl-grid">[[hg:catalogue]]</ul>', regex=True)
s = sub(s, r'const TOUR_F = \[.*?\];\nconst F_GROUPS = .*?;\nconst TOUR_META = .*?;\nconst TH_KEYS = .*?;', '[[hg:js:filters]]', regex=True)
s = sub(s, "const on = F_GROUPS[g].filter((v) => sel[g + '_' + v]);", "const on = F_GROUPS[g].filter((v) => sel[F_KEYS[g][v]]);")
s = sub(s, "const nSoon = TOUR_F.filter((t, i) => show[i] && !t.live).length;", "const nSoon = TOUR_F.filter((t, i) => show[i] && t.av.indexOf('soon') !== -1).length;")
s = sub(s, r"\n      c_ct_austria:.*?t_la_de: \(\) => this\.setState\(\{ sel: \{ \.\.\.this\.state\.sel, 'la_de': !this\.state\.sel\['la_de'\] \} \}\),", '', regex=True)
s = sub(s, r"\n      tc0: .*?tc5: [^\n]*\n", '\n', regex=True)
s = sub(s, '    return {\n      menuOpen: s.menuOpen,', '    const v = {\n      menuOpen: s.menuOpen,')
s = sub(s, "      openF: () => this.setState({ fOpen: true }), closeF: () => this.setState({ fOpen: false })\n    };\n  }\n}",
        "      openF: () => this.setState({ fOpen: true }), closeF: () => this.setState({ fOpen: false })\n    };\n"
        "    // one checkbox binding per filter option and one class/order binding per catalogue card, generated from the content records\n"
        "    Object.keys(F_KEYS).forEach((g) => Object.keys(F_KEYS[g]).forEach((o) => { const k = F_KEYS[g][o]; v['c_' + k] = sel[k] ? 'true' : 'false'; "
        "v['t_' + k] = () => this.setState({ sel: { ...this.state.sel, [k]: !this.state.sel[k] } }); }));\n"
        "    TOUR_F.forEach((x, i) => { v['tc' + i] = show[i] ? 'lc-li' : 'lc-li is-off'; v['to' + i] = 'order:' + ord[i]; });\n"
        "    return v;\n  }\n}")
out['PM-Tours'] = s

# ---------------------------------------------------------------------------------------------------- Cities, Stories, FAQ, How, Press, About, GetApp, Terms
s = board(out['PM-Cities'])
out['PM-Cities'] = sub(s, r'<ul class="lc-grid cities-grid">.*?</ul>', '<ul class="lc-grid cities-grid">[[hg:city_cards]]</ul>', regex=True)
s = out['PM-Stories']
s = sub(s, '<span class="hand st-title">How Mozart made a living</span>', '<span class="hand st-title">[[hg:story_hero part=title]]</span>')
s = sub(s, r'(<span class="hand st-title">\[\[hg:story_hero part=title\]\]</span>)<p>.*?</p>', r'\1<p>[[hg:story_hero part=excerpt]]</p>'.replace('\\1', '<span class="hand st-title">[[hg:story_hero part=title]]</span>'), regex=True)
s = sub(s, '<span class="mono st-tour">Imperial Vienna · between stops 01 and 02</span>', '<span class="mono st-tour">[[hg:story_hero part=position]]</span>')
s = sub(s, '<p class="lead">Picked from Imperial Vienna and the tours coming next.</p>', '<p class="lead">[[hg:t:stories.picked tour=@stories.from]]</p>')
s = sub(s, r'<ul class="pmc-grid st-grid">.*?</ul>', '<ul class="pmc-grid st-grid">[[hg:stories list=stories.index]]</ul>', regex=True)
out['PM-Stories'] = s
s = out['PM-FAQ']
start = 1
for g, n in (('vienna', 6), ('audio', 5), ('tours', 2), ('price', 3), ('app', 4), ('walk', 3)):
    s = sub(s, r'(<section id="%s" class="faqp-g"[^>]*><h2[^>]*>[^<]*</h2><div class="faq">)(?:<details.*?</details>)+(</div></section>)' % g,
            None, regex=True) if False else re.sub(
        r'(<section id="%s" class="faqp-g"[^>]*><h2[^>]*>[^<]*</h2><div class="faq">)(?:<details.*?</details>)+(</div></section>)' % g,
        lambda m: m.group(1) + f'[[hg:faq list=help.{g} start=next open=none]]' + m.group(2), s, count=1, flags=re.S)
    assert f'list=help.{g} ' in s
    start += n
out['PM-FAQ'] = s
s = phone(out['PM-How'])
s = sub(s, '<p>First 2 stops free. Buy the tour when you are hooked, and download it on wifi before you go.</p>', '<p>[[hg:t:how.step1]]</p>')
s = sub(s, '<p>2 phones included with every tour. Your companion listens on their own phone.</p>', '<p>[[hg:t:how.bring]]</p>')
s = sub(s, '<p class="lead">Three short samples from Imperial Vienna.</p>', '<p class="lead">[[hg:t:how.samples tour=@demo]]</p>')
out['PM-How'] = s
s = out['PM-Press']
s = sub(s, '<dd>Vienna today. Prague, Bratislava, Budapest, Ljubljana, Zagreb and Kraków coming</dd>', '<dd>[[hg:t:press.cities]]</dd>')
s = sub(s, '<dd>Imperial Vienna: 12 stops, 1 h 30 – 2 h 30</dd>', '<dd>[[hg:t:press.first_tour tour=@press.first_tour]]</dd>')
s = sub(s, '<dt>Languages</dt><dd>English, German</dd>', '<dt>Languages</dt><dd>[[hg:t:press.languages tour=@press.first_tour]]</dd>')
s = sub(s, '<dd>First 2 stops free, then <span class="ph">', '<dd>[[hg:t:press.price_lead]] <span class="ph">')
s = sub(s, 'Vienna first. Six more Central European cities are on the way.', '[[hg:t:press.cities_lead n=all.n_soon_destinations]]')
s = re.sub(r'(<p class="pr-boiler">)Hermit Guide is a GPS[^<]*(</p>)', lambda m: m.group(1) + '[[hg:t:press.boilerplate tour=@press.first_tour]]' + m.group(2), s, count=1)
assert 'press.boilerplate' in s
out['PM-Press'] = s
out['PM-About'] = sub(out['PM-About'], 'Every tour: 2 phones included.', '[[hg:t:claim.every_tour_devices]]')
s = out['PM-GetApp']
s = sub(s, 'Free to download. First 2 stops free on every tour.', '[[hg:t:getapp.lead]]')
s = sub(s, '<meta name="description" content="Download Hermit Guide for iPhone or Android: self-guided GPS audio walking tours. First 2 stops free on every tour.">', '<meta name="description" content="[[hg:t:getapp.meta]]">')
s = sub(s, '>First 2 stops free<', '>[[hg:t:claim.preview]]<')
s = sub(s, 'Every tour: 2 phones included.', '[[hg:t:claim.every_tour_devices]]')
out['PM-GetApp'] = s
s = out['PM-Terms']
s = sub(s, 'First 2 stops free: you can try them before you buy. To unlock the full tour, you buy it in the app through the App Store or Google Play.', '[[hg:t:terms.preview]]')
s = sub(s, '2 phones included with each tour, for a companion on their own phone.', '[[hg:t:terms.devices]]')
out['PM-Terms'] = s

# ---------------------------------------------------------------------------------------------------- destination template
s = out.pop('PM-City-Vienna')
s = sub(s, '<title>Vienna audio walking tours — Hermit Guide</title>', '<title>[[hg:t:seo.destination.title]]</title>')
s = sub(s, '<meta name="description" content="Self-guided GPS audio walking tours in Vienna. Stories where they happened, a guide you can ask, at your own pace.">',
        '<meta name="description" content="[[hg:t:seo.destination.description]]">')
s = sub(s, '<span aria-hidden="true">/</span><span>Vienna</span></nav>', '<span aria-hidden="true">/</span><span>[[hg:v field=name]]</span></nav>')
s = sub(s, '<h1 id="city-h" class="serif d1">Vienna, story by story.</h1>', '<h1 id="city-h" class="serif d1">[[hg:text field=page.hero_title]]</h1>')
s = sub(s, r'(<h1 id="city-h"[^\n]*\n)<p class="lead">[^<]*</p>', None, regex=True) if False else s
s = re.sub(r'(<h1 id="city-h"[^\n]*\n)<p class="lead">[^<]*</p>', lambda m: m.group(1) + '<p class="lead">[[hg:text field=page.hero_lead]]</p>', s, count=1)
s = re.sub(r'(<div class="stamp city-stamp"><div class="stamp-in"><div class="stamp-art">)' + ART + r'(</div><div class="stamp-row"><span class="stamp-name">)Wien(</span></div><span class="stamp-iss">)Issued 2026(</span>)',
           lambda m: m.group(1) + '[[hg:stamp_art]]' + m.group(2) + '[[hg:v field=local_name]]' + m.group(3) + '[[hg:issued]]' + m.group(4), s, count=1, flags=re.S)
assert '[[hg:issued]]' in s
s = sub(s, '<span class="mono">Tours in Vienna</span><h2 id="tours-h" class="serif d2">Pick your walk.</h2><p class="lead">One tour today, five more on the way.</p>',
        '<span class="mono">[[hg:t:dest.tours_kicker]]</span><h2 id="tours-h" class="serif d2">[[hg:text field=page.tours_heading]]</h2><p class="lead">[[hg:tours_lead]]</p>')
s = sub(s, r'<div class="tour-grid" style="margin-top: 40px;">\n<article.*?</article>\n</div>', '[[hg:featured variant=destination]]', regex=True)
s = sub(s, r'(<section id="stories" class="sec")', r'[[hg:if:stories]]\n\1', regex=True) if False else s.replace('<section id="stories" class="sec"', '[[hg:if:stories]]\n<section id="stories" class="sec"', 1)
s = sub(s, '<h2 id="stories-h" class="serif d2">The Vienna most visitors walk past.</h2><p class="lead">Six of the stories you hear on the way, between the landmarks.</p>',
        '<h2 id="stories-h" class="serif d2">[[hg:text field=page.stories_heading]]</h2><p class="lead">[[hg:stories_lead]]</p>')
s = sub(s, r'<ul class="pmc-grid">.*?</ul>\n</div>\n</section>\n', '<ul class="pmc-grid">[[hg:stories]]</ul>\n</div>\n</section>\n[[hg:endif]]\n', regex=True)
s = s.replace('<section id="local" class="sec"', '[[hg:if:local]]\n<section id="local" class="sec"', 1)
s = sub(s, '<span class="mono">Know Vienna like a local</span><h2 id="local-h" class="serif d2">Six things most visitors miss.</h2><p class="lead">Small habits and odd facts that make the city easier, and more fun.</p>',
        '<span class="mono">[[hg:text field=page.local.kicker]]</span><h2 id="local-h" class="serif d2">[[hg:text field=page.local.heading]]</h2><p class="lead">[[hg:text field=page.local.lead]]</p>')
s = sub(s, r'<ul class="hw-grid">.*?</ul>\n</div>\n</section>\n', '[[hg:local_tips]]\n</div>\n</section>\n[[hg:endif]]\n', regex=True)
s = s.replace('<section id="plan" class="sec band"', '[[hg:if:plan]]\n<section id="plan" class="sec band"', 1)
s = sub(s, r'<dl class="know">.*?</dl>\n</div>\n</section>\n', '[[hg:plan]]\n</div>\n</section>\n[[hg:endif]]\n', regex=True)
s = s.replace('<section id="faq" class="sec band"', '[[hg:if:faqs]]\n<section id="faq" class="sec band"', 1)
s = sub(s, '<p class="lead">The questions we hear most about walking Vienna.</p>', '<p class="lead">[[hg:t:dest.faq_lead]]</p>')
s = faqs(s, '[[hg:faq]]')
s = s.replace('</div>\n</section>\n\n<section id="get-app"', '</div>\n</section>\n[[hg:endif]]\n\n<section id="get-app"', 1)
assert s.count('[[hg:if:') == s.count('[[hg:endif]]') == 4, (s.count('[[hg:if:'), s.count('[[hg:endif]]'))
(T / 'destination.dc.html').write_text(s, encoding='utf-8')

# ---------------------------------------------------------------------------------------------------- tour template
s = out.pop('PM-Tour-Imperial-Vienna')
s = sub(s, '<title>Imperial Vienna audio walking tour — Hermit Guide</title>', '<title>[[hg:t:seo.tour.title]]</title>')
s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="[[hg:text field=seo_description]]">', s, count=1)
s = sub(s, '<span aria-hidden="true">/</span><span>Imperial Vienna</span></nav>', '<span aria-hidden="true">/</span><span>[[hg:v field=title]]</span></nav>')
s = sub(s, '<h1 id="tour-h" class="serif d1">Imperial Vienna</h1>\n<p class="lead">Court, culture and city life, from the State Opera to Heldenplatz.</p>',
        '<h1 id="tour-h" class="serif d1">[[hg:v field=title]]</h1>\n<p class="lead">[[hg:v field=summary]]</p>')
s = sub(s, r'<dl class="tc-facts hero-facts">.*?</dl>', '[[hg:facts]]', regex=True)
s = sub(s, r'<div class="hero-buy">.*?</div>\n', '<div class="hero-buy">[[hg:price]][[hg:tour_cta]]</div>\n', regex=True)
s = phone(s)
s = s.replace('<div class="hero-media">', '[[hg:if:demo]]\n<div class="hero-media">', 1)
s = sub(s, '<p class="np-ask-cap">In the app, you can ask about this stop.</p>\n</div>\n</div></div></div>\n',
        '<p class="np-ask-cap">In the app, you can ask about this stop.</p>\n</div>\n</div></div></div>\n[[hg:endif]]\n')
s = sub(s, '<h2 id="route-h" class="serif d2">12 stops. A story between most of them.</h2>', '<h2 id="route-h" class="serif d2">[[hg:route_heading]]</h2>')
s = re.sub(r'(<h2 id="route-h"[^>]*>\[\[hg:route_heading\]\]</h2>)<p class="lead">[^<]*</p>', lambda m: m.group(1) + '<p class="lead">[[hg:route_lead]]</p>', s, count=1)
s = sub(s, r'<div class="rt">.*?</ol></div>', '[[hg:route]]', regex=True)
s = sub(s, r'<ul class="inc">.*?</ul>', '[[hg:included]]', regex=True)
s = s.replace('<section id="faq" class="sec band"', '[[hg:if:faqs]]\n<section id="faq" class="sec band"', 1)
s = faqs(s, '[[hg:faq]]')
s = s.replace('</div>\n</section>\n\n<section id="get-app"', '</div>\n</section>\n[[hg:endif]]\n\n<section id="get-app"', 1)
assert s.count('[[hg:if:') == s.count('[[hg:endif]]') == 2
(T / 'tour.dc.html').write_text(s, encoding='utf-8')

for name, s in out.items():
    (T / 'pages' / f'{name}.dc.html').write_text(s, encoding='utf-8')
print('templates:', sorted(p.name for p in (T / 'pages').glob('*')), '+ destination, tour')
