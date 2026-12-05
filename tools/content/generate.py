#!/usr/bin/env python3
"""Hermit Guide content build: validate the content records and render the canvas pages from the templates.

  python3 tools/content/generate.py validate  --content DIR
  python3 tools/content/generate.py generate  --content DIR --templates DIR --out SRC_DIR
  python3 tools/content/generate.py report    --content DIR            (fields that still need product verification)
  python3 tools/content/generate.py check     --content DIR --templates DIR --canvas DIR
        (canvas sync: exit 1 if any canvas page in DIR differs from what the records and templates produce)

`generate` writes SRC_DIR/canvas/<Page>.dc.html (English, also the Claude Design canvas source),
SRC_DIR/canvas/<locale>/<Page>.dc.html (other locales) and SRC_DIR/canvas/pages.json (the page registry read by tools/build.py).
Exit status 1 when validation finds an error; nothing is written in that case.
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import Catalog                      # noqa: E402
from fmt import Formatter                      # noqa: E402
from render import Renderer, check_template    # noqa: E402


import l10n


def page_name(prefix, slug):
    return prefix + '-'.join(w.capitalize() for w in slug.split('-'))


def registry(cat):
    """Every public page: static pages listed once in content/pages.json, entity pages derived from the records."""
    pages, issues = {}, []
    for p in cat.pages['static']:
        pages[p['name']] = {'path': p['path'], 'script': p['script'], 'template': p['template'], 'kind': 'static'}
    routes = cat.site['routes']
    for kind, coll in (('destination', cat.destinations), ('tour', cat.tours), ('story', cat.stories)):
        if kind not in routes:          # Task 10: story pages exist only where the content defines their route
            continue
        r = routes[kind]
        for rec in coll:
            if not rec.get('_page'):
                continue
            name = page_name(r['canvas_prefix'], rec['slug'])
            pages[name] = {'path': r['path'].format(slug=rec['slug']), 'script': r['script'].format(slug=rec['slug']),
                           'template': r['template'], 'kind': kind, 'id': rec['id']}
            if rec.get('locales'):          # Task 10: a story written in some languages only has pages in those
                pages[name]['locales'] = rec['locales']
                pages[name]['fallback'] = r.get('fallback', '/')
    seen = {}
    for name, p in pages.items():
        for key in ('path', 'script'):
            v = p[key]
            if (key, v) in seen:
                issues.append(f'[ERROR] page registry: {key} {v!r} of {name} conflicts with {seen[(key, v)]}')
            seen[(key, v)] = name
        if not (p['path'].startswith('/') and p['path'].endswith('/')):
            issues.append(f'[ERROR] page registry: path {p["path"]!r} of {name} must start and end with "/"')
    return pages, issues


def load(content, base=None):
    cat = Catalog(content, base)
    fmt = Formatter(cat.locales['locales'], cat.currencies, cat.languages)
    return cat, fmt


def report_issues(cat, extra=()):
    for i in cat.issues:
        print(i, file=sys.stderr if i.level == 'error' else sys.stdout)
    for e in extra:
        print(e, file=sys.stderr)
    n = len(cat.errors()) + len(extra)
    w = len([i for i in cat.issues if i.level == 'warning'])
    print(f'validation: {n} error(s), {w} warning(s) in {cat.root}')
    return n


def generate(content, templates, out, quiet=False, base=None):
    cat, fmt = load(content, base)
    if cat.errors():
        report_issues(cat)
        return None
    pages, problems = registry(cat)
    cat.links = {}
    for name, p in pages.items():
        if p['kind'] != 'static':
            cat.links[(p['kind'], p['id'])] = f'{name}.dc.html'
    cat.static_link = lambda name: f'{name}.dc.html'
    templates = Path(templates)
    import render as _render
    _render.COMPONENTS = templates.parent / 'components'   # Task 06: [[hg:js:component name=…]]
    for tpl in sorted(templates.rglob('*.dc.html')):
        problems += check_template(tpl.read_text(encoding='utf-8'), tpl.relative_to(templates).as_posix())
    v2 = l10n.is_v2(cat)                                  # Task 11: text under keys; check the key store first
    if v2:
        problems += l10n.validate(cat)
    if report_issues(cat, problems):
        return None
    out = Path(out)
    canvas = out / 'canvas'
    canvas.mkdir(parents=True, exist_ok=True)
    for old in list(canvas.glob('*.dc.html')) + list(canvas.glob('*/*.dc.html')):
        old.unlink()
    rendered = {}
    only = (cat.site.get('demonstration') or {}).get('only_kind')    # Task 09 handoff demo: render its tour page only
    for name, p in pages.items():
        if only and p['kind'] != only:
            continue
        tpl = (templates / p['template']).read_text(encoding='utf-8')
        rec = cat.get(p['kind'], p['id']) if p['kind'] != 'static' else None
        for loc in cat.locs:
            if p.get('locales') and loc not in p['locales']:
                continue
            r = Renderer(cat, fmt, loc, {'kind': p['kind'], 'rec': rec, 'name': name})
            html = r.render(tpl, f'{p["template"]} → {name} ({loc})')
            dest = canvas / f'{name}.dc.html' if loc == cat.default_loc else canvas / loc / f'{name}.dc.html'
            dest.parent.mkdir(exist_ok=True)
            dest.write_text(html, encoding='utf-8')
            rendered.setdefault(name, {})[loc] = html
    if v2:                                                 # Task 11: no default-language text left on a translated page
        gate = l10n.gate(cat, rendered)
        if gate:
            for e in gate:
                print(e, file=sys.stderr)
            print(f'localization: {len(gate)} untranslated text(s); nothing was generated', file=sys.stderr)
            for f in list(canvas.glob('*.dc.html')) + list(canvas.glob('*/*.dc.html')):
                f.unlink()
            return None
    # archived tours: 404 by default; an explicit redirect_to sends the old URL to a relevant replacement
    paths = {(p['kind'], p.get('id')): p['path'] for p in pages.values()}
    redirects = []
    for t in cat.tours:
        if t['publication'] == 'archived' and t.get('redirect_to'):
            old = cat.site['routes']['tour']['path'].format(slug=t['slug'])
            new = paths[(t['redirect_to']['kind'], t['redirect_to']['id'])]
            redirects.append({'from': old, 'to': new})
    reg = {'dataset': cat.dataset, 'locales': cat.locs, 'default_locale': cat.default_loc, 'redirects': redirects,
           'pages': {n: {'path': p['path'], 'script': p['script'], 'kind': p['kind'],
                         **({'locales': p['locales'], 'fallback': p['fallback']} if p.get('locales') else {})}
                     for n, p in pages.items()}}
    (canvas / 'pages.json').write_text(json.dumps(reg, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    if not quiet:
        n = len([p for p in pages.values() if not only or p['kind'] == only])
        print(f'generated {n} pages × {len(cat.locs)} locales into {canvas}' + (f' (only {only} pages: demonstration)' if only else ''))
    return cat, pages


def report(content, base=None):
    """Every fact that is not confirmed, with the value the website shows (formatted from the record, never copied)."""
    from render import Renderer
    cat, fmt = load(content, base)
    if cat.errors():
        report_issues(cat)
        raise SystemExit(1)
    cat.links, cat.static_link = {}, (lambda n: n)
    r = Renderer(cat, fmt, 'en', {})
    shown = lambda v: isinstance(v, dict) and v.get('status') in ('confirmed', 'provisional')

    def value(t, field):
        v = t.get(field) or {}
        try:
            if field == 'commercial':
                if v.get('price_status') != 'announced':
                    return 'price not announced'
                out = r.tour_view(t, 'price') + ' per tour'
                if v.get('reference_price'):
                    ref = v['reference_price']
                    out += f'; reference {fmt.money(ref["amount_minor"], v["currency"], "en")} ({ref["kind"]}, ' + ('shown' if ref.get('display', True) else 'hidden') + ')'
                if v.get('promotion'):
                    pr = v['promotion']
                    out += f'; promotion "{pr.get("label")}" {pr.get("start") or "no start"} – {pr.get("end") or "no end"}' + ('' if pr.get('display', True) else ' (hidden)')
                if v.get('entitlement'):
                    out += '; ' + r.tour_view(t, 'devices_included')
                return out
            if field == 'preview':
                return (r.tour_view(t, 'preview') if v.get('stops') else 'no free preview') if 'stops' in v else ''
            if field == 'narration':
                return fmt.join([fmt.language(x, 'en') for x in v.get('languages', [])], 'en', 'comma')
            if field == 'qa':
                return {True: 'available', False: 'not available'}.get(v.get('available'), '')
            if field == 'durations':
                if 'modes' not in v:
                    return ''
                return ' · '.join(f'{m["id"]} {m["experience_minutes"]} min walk, audio ' +
                                  (f'{m["audio"]["minutes"]} min ({m["audio"]["status"]})' if m.get('audio', {}).get('minutes') else m.get('audio', {}).get('status', 'unknown'))
                                  for m in v['modes'])
            if field == 'distance':
                return fmt.distance(v['metres'], 'en') if 'metres' in v else ''
            if field == 'route':
                if not t.get('_stops'):
                    return ''
                c = t['_counts']
                return (f'{v.get("type")}, {r.tour_view(t, "start_stop")} → {r.tour_view(t, "end_stop")}, {c["stops"]} stops '
                        f'({c["core_stops"]} core, {c["flexible_stops"]} flexible, {c["micro_stops"]} micro), {c["stories_unique"]} stories '
                        f'({c["story_occurrences"]} occurrences), {c["detours"]} detours, {c["alternatives"]} alternatives')
            if field == 'detours':
                return f'{t["_counts"]["detours"]} detour branch(es)' if shown(v) else ''
            if field == 'app_product_id':
                return v.get('value', '')
        except (KeyError, TypeError):
            return ''
        return ''

    def proposed(v, field, t):
        p = (v or {}).get('proposed')
        if not p:
            return ''
        return json.dumps(p, ensure_ascii=False)

    lines = ['# Fields requiring product verification before commercial launch', '',
             f'Generated by `npm run content:report` from the records in `{Path(content).name}`. Do not edit by hand: every value',
             'below is formatted from the record itself. Only confirmed facts are left out.', '',
             'States: **provisional** = current website value · **proposed** = app-handoff value, never shown on the site · '
             '**planned** · **unannounced** · **unknown**.', '',
             '| Record | Field | State | Website value (from the record) | Proposed value | Note |', '|---|---|---|---|---|---|']
    fields = ('commercial', 'preview', 'narration', 'qa', 'durations', 'distance', 'detours', 'route', 'app_product_id')
    for t in cat.tours:
        if t['publication'] == 'archived':
            continue
        notes = t.get('verify_notes', {})
        if t['availability'] == 'coming_soon':
            unknown = [f for f in fields if (t.get(f) or {}).get('status') not in ('confirmed', None)]
            lines.append(f'| tour `{t["id"]}` ({t["availability"]}) | {", ".join(unknown)} | not established | — | — | {notes.get("all", "")} |')
            continue
        for f in fields:
            v = t.get(f)
            if v is None or v.get('status') == 'confirmed':
                continue
            lines.append(f'| tour `{t["id"]}` | `{f}` | {v["status"]} | {value(t, f)} | {proposed(v, f, t)} | {notes.get(f, "")} |')
            if f == 'durations':
                for m in v.get('modes', []):
                    au = m.get('audio') or {}
                    if au.get('status') not in ('confirmed', None) and au.get('proposed'):
                        lines.append(f'| tour `{t["id"]}` | `durations.{m["id"]}.audio` | {au["status"]} | — | {json.dumps(au["proposed"])} | |')
        feats = [f'{x["id"]} ({x["status"]})' for x in t.get('features', []) if x.get('status') != 'confirmed']
        if feats:
            states = {f.get('status', 'confirmed') for f in t.get('features', []) if isinstance(f, dict)}
            label = states.pop() if len(states) == 1 else 'mixed'
            lines.append(f'| tour `{t["id"]}` | `features` | {label} | {", ".join(feats)} | | {notes.get("features", "")} |')
        unk = [s for s in t.get('_stops', []) if cat.get('stop', s).get('coordinates', {}).get('status') == 'unknown']
        if unk:
            lines.append(f'| tour `{t["id"]}` | `stops[].coordinates` | unknown | {len(unk)} of {len(t["_stops"])} stops without coordinates | | never invented |')
    lines += ['', '## Site-wide copy', '', '| Claim | Catalogue state | Rendered form |', '|---|---|---|']
    for name, c in cat.claims.items():
        lines.append(f'| {name} | {c["state"]} (value {c["value"]}, min {c["min"]}) | the "{c["state"]}" text of every UI string with `"claim": "{name}"` |')
    for rule in cat.site.get('editorial_claims', []):
        st = cat.claims[rule['claim']]['state']
        if st not in ('uniform', 'all'):
            lines.append(f'| editorial: {rule["claim"]} | {st} | **review** {", ".join(rule["pages"])}: {rule["note"]} |')
    # Task 08.1: destination copy claims without a recorded source (content/editorial/verification.json)
    reg = next((d / 'editorial/verification.json' for d in (Path(content), Path(base) if base else None) if d and (d / 'editorial/verification.json').exists()), None)
    if reg:
        entries = json.loads(reg.read_text(encoding='utf-8')).get('entries', [])
        lines += ['', '## Editorial claims (destination copy)', '', '| Destination | Record · field | Claim | Kind | Status | Source | Review |', '|---|---|---|---|---|---|---|']
        for e in entries:
            lines.append(f'| {e["destination"]} | `{e["record"]}` · `{e["field"]}` | {e["claim"]} | {e["kind"]} | **{e["status"]}** | {e.get("source") or "—"} | {e["review"]} |')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('validate', 'generate', 'report', 'check'))
    ap.add_argument('--canvas', help='check: a folder of canvas pages (e.g. src/canvas or files downloaded from the canvas)')
    ap.add_argument('--content', required=True)
    ap.add_argument('--templates')
    ap.add_argument('--out')
    ap.add_argument('--base', help='content directory whose configuration and media a fixture set inherits')
    a = ap.parse_args()
    if a.cmd == 'validate':
        cat, _ = load(a.content, a.base)
        sys.exit(1 if report_issues(cat, l10n.validate(cat) if l10n.is_v2(cat) else ()) else 0)
    if a.cmd == 'report':
        sys.stdout.write(report(a.content, a.base))
        return
    if a.cmd == 'check':
        import tempfile, filecmp
        tmp = Path(tempfile.mkdtemp())
        if not generate(a.content, a.templates, tmp, quiet=True, base=a.base):
            sys.exit(1)
        a.canvas = a.canvas or str(Path(a.templates).parent / 'canvas')     # `npm run canvas:check` passes no --canvas
        want = {p.name for p in (tmp / 'canvas').glob('*.dc.html')}
        have = {p.name for p in Path(a.canvas).glob('PM-*.dc.html')}
        drift = sorted(n for n in want & have if not filecmp.cmp(tmp / 'canvas' / n, Path(a.canvas) / n, shallow=False))
        for n in drift:
            print(f'[DRIFT] {n}: differs from the generated page (edit the record or template, then regenerate; never edit the page)')
        for n in sorted(want - have):
            print(f'[MISSING] {n}: generated but not in {a.canvas}')
        for n in sorted(have - want):
            print(f'[EXTRA] {n}: in {a.canvas} but no longer generated (unpublished or renamed)')
        print(f'canvas check: {len(want)} generated pages, {len(drift)} drifted, {len(want - have)} missing, {len(have - want)} extra')
        sys.exit(1 if drift or want - have or have - want else 0)
    sys.exit(0 if generate(a.content, a.templates, a.out, base=a.base) else 1)


if __name__ == '__main__':
    main()
