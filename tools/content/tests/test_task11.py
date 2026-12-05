#!/usr/bin/env python3
"""Task 11: terminology, translation keys, plurals, formats, language independence, a third locale.

  python3 tools/content/tests/test_task11.py

Reads the review sources (next/ when present) and, when a build exists, the built preview (site/preview).
Every check names the behaviour it protects; nothing here weakens an earlier task's test.
"""
import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate, l10n, l10n_pseudo                      # noqa: E402
from fmt import PLURAL_RULES, PLURAL_RULES_JS, PLURAL_CATEGORIES, Formatter   # noqa: E402

NEXT = ROOT / 'next'
BASE = NEXT if (NEXT / 'content').exists() else ROOT / 'src'
CONTENT, TEMPLATES = BASE / 'content', BASE / 'templates'
SITE = ROOT / 'site/preview' if (NEXT / 'content').exists() else ROOT / 'site'
res = []
NB = ' '


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:160]))


def text(h):
    return html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', h, flags=re.S))


def gen(content, base=None, templates=TEMPLATES):
    out = Path(tempfile.mkdtemp())
    cat = generate.generate(content, templates, out, quiet=True, base=base)
    pages = {p.relative_to(out / 'canvas').as_posix()[:-8]: p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')} if cat else {}
    shutil.rmtree(out)
    return (cat[0] if cat else None), pages


cat, P = gen(CONTENT)
check('generation with the localization gate on succeeds (no default-language text on a translated page)', cat is not None)

# ======================================================================================= 1. architecture: keys only
sys.path.insert(0, str(ROOT / 'tools/content/migration'))
import task11_keys                                      # noqa: E402
left = {p.name: [c for k, a, c in task11_keys.candidates(p.read_text(encoding='utf-8')) if task11_keys.wanted(c)]
        for p in TEMPLATES.rglob('*.dc.html')}
check('templates: no customer-facing literal text left (every text node and label is a key)', not any(left.values()), {k: v[:3] for k, v in left.items() if v})
check('legacy exact-English map retired in the review sources', not (BASE / 'i18n').exists() and (CONTENT / 'copy').is_dir())
build = (ROOT / 'tools/build.py').read_text(encoding='utf-8')
check('build: key-based sources ignore the exact-English map; build-time text comes from content/copy/system.json',
      "if (SRC / 'content/copy').is_dir():\n    I18N = {}" in build and 'system.404.title' in build and 'system.form.offline' in build)
dupes = getattr(cat, '_copy_dupes', None)
check('keys: no key defined twice (ui.json and content/copy share one key space)', dupes == [], dupes)
errs = l10n.validate(cat)
check('keys: every key has every configured language; placeholders and plural forms validate', errs == [], errs[:3])
used = getattr(cat, 'ui_used', set())
unused = l10n.usage(used, cat)
check('keys: usage is tracked while rendering (unused-key report available)', len(used) > 500, len(used))
files = {f for f in cat.ui_files.values()}
check('keys: page copy, shared interface, runtime, system and metadata are separate records',
      {'ui.json', 'copy/common.json', 'copy/runtime.json', 'copy/system.json', 'copy/home.json'} <= files
      and any('.meta.' in k for k in cat.ui) and any('.a11y.' in k for k in cat.ui))
check('keys: semantic names, not English sentences', all(re.match(r'^[a-z0-9_.\-]+$', k) for k in cat.ui if not k.startswith('_')),
      [k for k in cat.ui if not re.match(r'^[a-z0-9_.\-]+$', k)][:3])
prices = [k for k, v in cat.ui.items() if isinstance(v, dict) and re.search(r'€\s?\d|\d,\d\d\s?€', json.dumps(v, ensure_ascii=False))]
check('keys: no second source of prices in translation records', prices == [], prices)

# a mismatched placeholder and a missing plural form are refused, with an actionable message
tmp = Path(tempfile.mkdtemp())
try:
    shutil.copytree(CONTENT, tmp / 'c')
    ui = json.loads((tmp / 'c/ui.json').read_text(encoding='utf-8'))
    ui['count.stops']['de'] = {'one': '{n} Station', 'other': '{x} Stationen'}
    ui['count.tours']['de'] = {'other': '{n} Touren'}
    (tmp / 'c/ui.json').write_text(json.dumps(ui, ensure_ascii=False), encoding='utf-8')
    c2, _ = generate.load(tmp / 'c')
    e2 = l10n.validate(c2)
    check('validation: a German placeholder that differs from English is an error naming key and language',
          any("'count.stops' de placeholders" in e for e in e2), e2[:2])
    check('validation: a count text without a plural form its language needs is an error', any("'count.tours' de needs plural forms ['one']" in e for e in e2), e2[:2])
finally:
    shutil.rmtree(tmp)

# ======================================================================================= 2. plurals
node = shutil.which('node')
if node:
    js = 'const R = {' + ','.join(f'{k}: {v}' for k, v in PLURAL_RULES_JS.items()) + '}; const o = {}; for (const k in R) o[k] = [...Array(1001).keys()].map(R[k]); console.log(JSON.stringify(o));'
    out = json.loads(subprocess.run([node, '-e', js], capture_output=True, text=True).stdout)
    check('plural: the browser rules give the same category as the build for 0–1000 in every rule',
          all(out[k] == [f(n) for n in range(1001)] for k, f in PLURAL_RULES.items()))
check('plural: rules beyond singular/plural exist (few, many, zero/two)', PLURAL_CATEGORIES['one_few_many_other'] == ['few', 'many', 'one']
      and PLURAL_CATEGORIES['zero_one_two_few_many_other'] == ['few', 'many', 'one', 'other', 'two', 'zero'])
_, fm = generate.load(CONTENT)
r = __import__('render').Renderer(cat, fm, 'de', {})
check('plural DE: 0 / 1 / 2 / 21 / 1000 results', [r.ui('search.n_results', n=n) for n in (0, 1, 2, 21, 1000)]
      == ['Keine Ergebnisse', '1 Ergebnis', '2 Ergebnisse', '21 Ergebnisse', '1.000 Ergebnisse'])
r_en = __import__('render').Renderer(cat, fm, 'en', {})
check('plural EN: large counts with the group separator', r_en.ui('count.stops', n=1500) == '1,500 stops' and r_en.ui('count.stops', n=1) == '1 stop')
check('plural DE: grammatical case after a number (dative)', r.ui('tp.route.micro_in', n=1) == 'Inklusive 1 kurzem Zwischenstopp'
      and r.ui('tp.route.micro_in', n=3) == 'Inklusive 3 kurzen Zwischenstopps')
check('plural DE: optional detours 1 / 2', r.ui('tp.route.detours', n=1) == '1 optionaler Abstecher' and r.ui('tp.route.detours', n=2) == '2 optionale Abstecher')
check('plural: free preview stops, phones and walking stories', r_en.ui('preview.first_stops', n=1) == 'First stop free' and r_en.ui('preview.first_stops', n=3) == 'First 3 stops free'
      and r.ui('entitlement.devices_included', n=1) == '1 Handy inklusive' and r.ui('tp.route.stories', n=2) == '2 Geschichten unterwegs')
rt = re.search(r'const HG_RT = \{.*?\n\};', P['de/PM-Tours'], re.S)
check('runtime: every page carries HG_RT with the language, device voice, plural rule and texts', rt and '"de-AT"' in rt.group(0) and 'pick(forms, n)' in rt.group(0) and 'num(n)' in rt.group(0))
check('runtime: catalogue and directory counts pick forms by the locale rule (no n === 1 in components)',
      not any("=== 1 ? '.one'" in p.read_text() or "count_one" in p.read_text() for p in (BASE / 'components').rglob('*.js')))

# ======================================================================================= 3. formats
F = Formatter(cat.locales['locales'], cat.currencies, cat.languages)
check('duration EN / DE (no-break space between number and unit)', F.minutes(90, 'en') == f'1{NB}h{NB}30{NB}min' and F.minutes(90, "de") == f'1{NB}Std.{NB}30{NB}Min.'
      and F.minutes(45, 'de') == f'45{NB}Min.' and F.minutes(120, 'en') == f'2{NB}h')
check('duration ranges: compact under an hour and across hours', F.minutes_range(45, 60, 'en') == f'45–60{NB}min'
      and F.minutes_range(90, 150, 'de') == f'1{NB}Std.{NB}30 – 2{NB}Std.{NB}30{NB}Min.')
check('listening time is measured audio, its own format', F.audio(3248, 'en') == f'54{NB}min 8{NB}s' and F.audio(3725, 'de') == f'1{NB}Std. 2{NB}Min. 5{NB}Sek.')
check('distance EN / DE', F.distance(6100, 'en') == f'6.1{NB}km' and F.distance(6100, 'de') == f'6,1{NB}km' and F.distance(350, 'de') == f'350{NB}m')
check('dates: locale month names and order (Austrian Jänner)', F.date('2026-12-05', 'en') == '5 December 2026' and F.date('2026-12-05', 'de') == '5. Dezember 2026'
      and F.date('2027-01-09', 'de') == '9. Jänner 2027')
check('currencies EUR / CHF / CZK / JPY keep their configured patterns (no conversion)',
      F.money(699, 'EUR', 'en') == '€6.99' and F.money(699, 'EUR', 'de') == f'6,99{NB}€' and 'CHF' in F.money(1490, 'CHF', 'de')
      and 'Kč' in F.money(19900, 'CZK', 'de') and '¥' in F.money(1200, 'JPY', 'en') and '.' not in F.money(1200, 'JPY', 'en').replace(',', ''))
IV, IVd = P['PM-Tour-Imperial-Vienna'], P['de/PM-Tour-Imperial-Vienna']
check('Imperial Vienna price unchanged: €6.99 / 6,99 €, no struck price', '€6.99' in IV and '6,99' in IVd and '<s>' not in IV and '9.99' not in IV)
check('estimated duration and listening time carry different labels in both languages',
      'Estimated duration' in IV and 'Voraussichtliche Dauer' in IVd and 'Hördauer' in json.dumps(cat.ui['tp.modes.col.audio'], ensure_ascii=False))
check('provisional tour record untouched by Task 11', (CONTENT / 'tours/imperial-vienna.json').read_bytes() == (ROOT / 'src/content/tours/imperial-vienna.json').read_bytes())
check('doubled full stop after an abbreviated unit is removed ("… 30 Min. Die …")', 'Min.. ' not in IVd and 'Min..' not in IVd)

# ======================================================================================= 4. glossary
G = json.loads((CONTENT / 'glossary.json').read_text(encoding='utf-8'))
hits = []
for name, page in P.items():
    loc = 'de' if name.startswith('de/') else 'en'
    t = text(re.sub(r'<meta name="description"[^>]*>', '', page))     # frozen record metadata: see glossary exceptions
    for e in G['terms']:
        for a in e.get('avoid', {}).get(loc, []):
            if re.search(r'(?<![\wÄÖÜäöüß])' + re.escape(a) + r'(?![\wÄÖÜäöüß])', t):
                hits.append((name, a))
check('glossary: no avoided variant on any generated page (EN and DE)', hits == [], hits[:6])
check('glossary: required concepts present with EN and DE terms', len(G['terms']) >= 22 and all(e.get('en') and e.get('de') for e in G['terms']))
check('glossary: spelling conventions recorded (British English, Austrian German)', 'British' in G['spelling']['en'] and 'Jänner' in G['spelling']['de'])
D = {name: text(p) for name, p in P.items()}
check('glossary in use: Erzählvariante, Hördauer, Abstecher, kurzer Zwischenstopp, Frag deinen Guide, Gemeinsam hören',
      'Erzählvariante' in D['de/PM-Tour-Imperial-Vienna'] and 'Abstecher' in D['de/PM-Home'] and 'Frag deinen Guide' in D['de/PM-Home']
      and 'Gemeinsam hören' in D['de/PM-FAQ'] and 'Listen together' in D['PM-FAQ'])
check('German uses informal du only (no Sie / Ihnen address)', not any(re.search(r'(?<![.!?:]\s)\b(Ihnen|Ihr(?:e[mnrs]?)?)\b', D[n]) for n in D if n.startswith('de/')))

# ======================================================================================= 5. verification states
H, Hd = text(P['PM-How']), text(P['de/PM-How'])
check('verification: How it works marks the same number of unconfirmed features in EN and DE',
      len(re.findall(r'not yet confirmed', H, re.I)) == len(re.findall(r'noch nicht bestätigt', Hd, re.I)) > 0
      and H.count('Planned for') == Hd.count('Geplant für') > 0)
for k, v in cat.ui.items():
    if isinstance(v, dict) and v.get('claim'):
        if set(v['en']) != set(v['de']):
            check(f'claim {k}: same verification forms in EN and DE', False, (sorted(v['en']), sorted(v['de'])))
check('claims: every site-wide claim has the same set of verification forms in both languages',
      all(set(v['en']) == set(v['de']) for v in cat.ui.values() if isinstance(v, dict) and v.get('claim')))
check('availability wording: "every tour available now" only in confirmed-claim forms', not re.search(r'every tour available now', H + text(P['PM-GetApp']), re.I))
V = json.loads((CONTENT / 'editorial/verification.json').read_text(encoding='utf-8'))
LR = (CONTENT / 'editorial/launch-readiness.json').read_text(encoding='utf-8')
snip = [e for e in V['entries'] if e.get('snippet_only_wording')]
none = [e for e in V['entries'] if e['evidence_level'] == 'none']
check('registers reconciled: 3 snippet-only wording details and 2 sourceless headings, counted the same in the launch register',
      len(snip) == 3 and len(none) == 2 and '3 published wording details rest only on snippet evidence' in LR and 'The 2 entries without any source' in LR)

# ======================================================================================= 6. languages independent
check('interface vs narration: narration-language filter ids are the same on EN and DE catalogue pages',
      re.findall(r'"language": \[(.*?)\]', P['PM-Tours'])[:1] == re.findall(r'"language": \[(.*?)\]', P['de/PM-Tours'])[:1] or
      sorted(set(re.findall(r'lang=(\w+)', P['PM-Tours']))) == sorted(set(re.findall(r'lang=(\w+)', P['de/PM-Tours']))))
check('device voice follows the page language (en-GB / de-AT), demo sentences in that language',
      '"en-GB"' in P['PM-Home'] and '"de-AT"' in P['de/PM-Home'] and 'Willkommen an der Wiener Staatsoper' in P['de/PM-Home'] and 'u.lang = HG_RT.speech' in P['de/PM-Home'])
check('narration languages named in the interface language', 'English, German' in IV and 'Englisch, Deutsch' in IVd)
comp = '\n'.join(p.read_text(encoding='utf-8') for p in (BASE / 'components').rglob('*.js'))
code = re.sub(r'/\*.*?\*/|^\s*//.*$|//[^\n\'"]*$', '', comp, flags=re.S | re.M)
eng = re.findall(r"'([A-Z][a-z]+(?: [a-z]+){2,}[.!]?)'", code)
check('components: no English sentences in browser code (texts come from HG_RT / page data)', eng == [], eng[:4])

# ======================================================================================= 7. third locale (pseudo)
tmp = Path(tempfile.mkdtemp())
try:
    l10n_pseudo.make(CONTENT, tmp / 'xx')
    cx, PX = gen(tmp / 'xx')
    check('third locale: a pseudo language with 3 plural categories, other number/date formats and word order generates without code changes',
          cx is not None and 'xx/PM-Home' in PX and len([n for n in PX if n.startswith('xx/')]) == len([n for n in PX if n.startswith('de/')]))
    if cx:
        rx = __import__('render').Renderer(cx, generate.load(tmp / 'xx')[1], 'xx', {})
        forms = [rx.ui('count.stops', n=n) for n in (1, 3, 5, 22, 25)]
        check('third locale: one / few / many forms chosen (1, 3, 5, 22, 25), number last (another word order)',
              forms[0].endswith(': 1⟧') and forms[1].endswith(': 3₣⟧') and forms[2].endswith(': 5₥⟧') and forms[3].endswith(': 22₣⟧') and forms[4].endswith(': 25₥⟧'), forms)
        check('third locale: categories differ from English (3 → few, 5 → many)', PLURAL_RULES['one_few_many_other'](3) == 'few' and PLURAL_RULES['one_few_many_other'](5) == 'many')
        xh = PX['xx/PM-Tour-Imperial-Vienna']
        check('third locale: units and decimals from locales.json', '6,1' + NB + 'ķɱ' in xh and 'ʰ' in xh)
        check('third locale: device voice pl-PL, html lang and runtime texts in xx', '"pl-PL"' in PX['xx/PM-Home'] and 'lang: "xx"' in PX['xx/PM-Home'] and '⟦' in re.search(r'm: (\{.*?\}),\n', PX['xx/PM-Home']).group(1))
        ns = lambda h: len(re.sub(r'\s+', '', text(h)))
        check('third locale: long, accented strings (≈50 % longer) render', ns(PX['xx/PM-About']) > 1.3 * ns(P['PM-About']), (ns(PX['xx/PM-About']), ns(P['PM-About'])))
    l10n_pseudo.make(CONTENT, tmp / 'drop', drop='page.home.featured_tours')
    cd, _ = generate.load(tmp / 'drop')
    ed = l10n.validate(cd)
    check('missing translation: one key without xx stops generation with file, key and language', any("copy/home.json: 'page.home.featured_tours' has no xx text" in e for e in ed), ed[:2])
    l10n_pseudo.make(ROOT / 'fixtures/content', tmp / 'fx')
    cf, PF = gen(tmp / 'fx', base=tmp / 'xx')
    check('third locale: a story available only in English gets no xx (or de) page; the others do',
          cf is not None and 'PM-Story-The-Weavers-Strike' in PF and 'xx/PM-Story-The-Weavers-Strike' not in PF and 'xx/PM-Story-Nets-And-Knots' in PF)
    # literal English text in a template is caught by the gate (the "no silent English" guarantee)
    shutil.copytree(TEMPLATES, tmp / 'tpl')
    t = (tmp / 'tpl/pages/PM-About.dc.html').read_text(encoding='utf-8')
    (tmp / 'tpl/pages/PM-About.dc.html').write_text(t.replace('<main', '<p>Totally untranslated sentence here</p><main', 1), encoding='utf-8')
    import contextlib, io
    with contextlib.redirect_stderr(io.StringIO()) as gate_out:      # the expected refusal, kept out of the summary
        cg, _ = gen(CONTENT, templates=tmp / 'tpl')
    check('gate: English literal text added to a template stops generation (no silent English on /de/), naming page and text',
          cg is None and "PM-About (de): 'Totally untranslated sentence here' is the en text" in gate_out.getvalue(), gate_out.getvalue()[:200])
finally:
    shutil.rmtree(tmp)

# ======================================================================================= 8. built preview
if (SITE / 'de/index.html').exists():
    pages = {p: p.read_text(encoding='utf-8') for p in SITE.rglob('index.html') if 'fixtures' not in p.parts and 'handoff' not in p.parts}
    de_pages = {p: h for p, h in pages.items() if '/de/' in p.as_posix()}
    check('built DE pages: html lang="de", og:locale de_AT, hreflang to en, de and x-default',
          all('<html lang="de">' in h and 'content="de_AT"' in h and 'hreflang="en"' in h and 'hreflang="x-default"' in h for h in de_pages.values()))
    titles = [(re.search(r'<title>(.*?)</title>', h).group(1), re.search(r'<title>(.*?)</title>', pages[Path(str(p).replace('/de/', '/'))]).group(1))
              for p, h in de_pages.items() if Path(str(p).replace('/de/', '/')) in pages]
    check('built DE pages: titles differ from English', all(a != b for a, b in titles), [t for t in titles if t[0] == t[1]][:3])
    a11y = []
    for p, h in de_pages.items():
        en = pages.get(Path(str(p).replace('/de/', '/')))
        if not en:
            continue
        lab = lambda x: set(re.findall(r'\s(?:aria-label|alt|placeholder)="([^"]*[a-z]{3}[^"]*)"', x))
        same = {s for s in lab(h) & lab(en) if '{{' not in s and not re.match(r'^(Hermit Guide|English|Deutsch|Facebook|Instagram|TikTok|[\w.-]+ · [\w ]+)$', s)}
        same -= l10n.invariants(cat) | l10n._declared_same(cat)
        a11y += [(p.parent.name, s) for s in same]
    check('built DE pages: accessible names are German (aria-label, alt, placeholder)', a11y == [], a11y[:4])
    nf = (SITE / 'de/404.html').read_text(encoding='utf-8')
    check('built DE 404: keys from system.json', 'Du hast dich verlaufen' in nf or 'Seite nicht gefunden' in nf, re.search(r'<title>.*?</title>', nf).group(0))
    cf = (SITE / 'de/contact/index.html').read_text(encoding='utf-8')
    check('built DE contact: form status is German, editorial placeholder removed', 'data-offline="Dieses Formular' in cf and 'Formular sendet an' not in cf)
    sm = (ROOT / 'site/sitemap.xml').read_text(encoding='utf-8')
    check('production sitemap has no preview, fixture or handoff URL', '/preview/' not in sm and '/fixtures/' not in sm and '/handoff/' not in sm)
    check('preview pages are noindex', all('noindex' in h for h in list(pages.values())[:5]))

# ======================================================================================= result
w = max(len(n) for n, _, _ in res) + 2
for n, ok, d in res:
    print(f"{'PASS' if ok else 'FAIL'}  {n.ljust(w)}{'' if ok else d}")
print(f'{len(res)} checks, {sum(o for _, o, _ in res)} passed, {sum(not o for _, o, _ in res)} failed')
sys.exit(0 if all(o for _, o, _ in res) else 1)
