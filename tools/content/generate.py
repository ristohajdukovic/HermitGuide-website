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


def page_name(prefix, slug):
    return prefix + '-'.join(w.capitalize() for w in slug.split('-'))


def registry(cat):
    """Every public page: static pages listed once in content/pages.json, entity pages derived from the records."""
    pages, issues = {}, []
    for p in cat.pages['static']:
        pages[p['name']] = {'path': p['path'], 'script': p['script'], 'template': p['template'], 'kind': 'static'}
    routes = cat.site['routes']
    for kind, coll in (('destination', cat.destinations), ('tour', cat.tours)):
        r = routes[kind]
        for rec in coll:
            if not rec.get('_page'):
                continue
            name = page_name(r['canvas_prefix'], rec['slug'])
            pages[name] = {'path': r['path'].format(slug=rec['slug']), 'script': r['script'].format(slug=rec['slug']),
                           'template': r['template'], 'kind': kind, 'id': rec['id']}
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
    for tpl in sorted(templates.rglob('*.dc.html')):
        problems += check_template(tpl.read_text(encoding='utf-8'), tpl.relative_to(templates).as_posix())
    if report_issues(cat, problems):
        return None
    out = Path(out)
    canvas = out / 'canvas'
    canvas.mkdir(parents=True, exist_ok=True)
    for old in list(canvas.glob('*.dc.html')) + list(canvas.glob('*/*.dc.html')):
        old.unlink()
    for name, p in pages.items():
        tpl = (templates / p['template']).read_text(encoding='utf-8')
        rec = cat.get(p['kind'], p['id']) if p['kind'] != 'static' else None
        for loc in cat.locs:
            r = Renderer(cat, fmt, loc, {'kind': p['kind'], 'rec': rec, 'name': name})
            html = r.render(tpl, f'{p["template"]} → {name} ({loc})')
            dest = canvas / f'{name}.dc.html' if loc == cat.locs[0] else canvas / loc / f'{name}.dc.html'
            dest.parent.mkdir(exist_ok=True)
            dest.write_text(html, encoding='utf-8')
    reg = {'dataset': cat.dataset, 'locales': cat.locs,
           'pages': {n: {'path': p['path'], 'script': p['script'], 'kind': p['kind']} for n, p in pages.items()}}
    (canvas / 'pages.json').write_text(json.dumps(reg, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    if not quiet:
        print(f'generated {len(pages)} pages × {len(cat.locs)} locales into {canvas}')
    return cat, pages


def report(content):
    cat, _ = load(content)
    lines = ['# Fields requiring product verification before commercial launch', '',
             f'Generated by `python3 tools/content/generate.py report` from `{content}`. Do not edit by hand.', '',
             '| Record | Field | Current website value | Note |', '|---|---|---|---|']
    for coll in (cat.tours, cat.destinations, cat.stops, cat.stories):
        for rec in coll:
            for v in rec.get('verify', []):
                lines.append(f'| {rec.kind} `{rec["id"]}` | `{v["field"]}` | {v.get("value", "")} | {v.get("note", "")} |')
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
        sys.exit(1 if report_issues(cat) else 0)
    if a.cmd == 'report':
        sys.stdout.write(report(a.content))
        return
    if a.cmd == 'check':
        import tempfile, filecmp
        tmp = Path(tempfile.mkdtemp())
        if not generate(a.content, a.templates, tmp, quiet=True, base=a.base):
            sys.exit(1)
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
