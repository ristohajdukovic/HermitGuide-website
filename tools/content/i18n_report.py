#!/usr/bin/env python3
"""Untranslated static template text: strings that German pages would show in English.

  python3 tools/content/i18n_report.py [--content DIR --templates DIR --i18n FILE]      (npm run i18n:report)

Record and ui.json text is validated by the content build. This report covers the other source of German text: static
template strings translated through i18n/de.json. It lists every text node and translated attribute of a German page that
comes from a template, has no entry in de.json and is not in i18n/same-in-german.json (brand names, proper names and
words that are spelled the same in German). Exit status 0; it is a report, not a gate (full localization is Task 11).
"""
import argparse, html, json, re, sys, tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402

ATTRS = ('aria-label', 'alt', 'placeholder', 'title', 'data-offline', 'data-l')


def strings(page):
    body = re.search(r'<x-dc>(.*)</x-dc>', page, re.S)
    body = body.group(1) if body else page
    body = re.sub(r'<helmet>.*?</helmet>|<style.*?</style>|<script.*?</script>|<svg.*?</svg>', '', body, flags=re.S)
    out = {html.unescape(x).strip() for x in re.findall(r'>([^<>]+)<', body)}
    out |= {html.unescape(v) for _, v in re.findall(r'\s(%s)="([^"]*)"' % '|'.join(ATTRS), body)}
    return {s for s in out if re.search(r'[A-Za-zÄÖÜäöüß]{3,}', s) and '{{' not in s}


def main():
    src = ROOT / ('next' if (ROOT / 'next/content').exists() else 'src')
    ap = argparse.ArgumentParser()
    ap.add_argument('--content', default=str(src / 'content'))
    ap.add_argument('--templates', default=str(src / 'templates'))
    ap.add_argument('--i18n', default=str(src / 'i18n/de.json') if (src / 'i18n/de.json').exists() else str(ROOT / 'src/i18n/de.json'))
    a = ap.parse_args()
    de = json.loads(Path(a.i18n).read_text(encoding='utf-8'))['html']
    same_file = Path(a.i18n).parent / 'same-in-german.json'
    same = set(json.loads(same_file.read_text(encoding='utf-8'))) if same_file.exists() else set()
    record_text = set()                              # text that comes from records or ui.json (validated elsewhere)

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            record_text.add(v.strip())
    for f in Path(a.content).rglob('*.json'):
        walk(json.loads(f.read_text(encoding='utf-8')))
    with tempfile.TemporaryDirectory() as tmp:
        if not generate.generate(a.content, a.templates, tmp, quiet=True):
            sys.exit(1)
        canvas = Path(tmp) / 'canvas'
        missing = defaultdict(set)
        for en_page in sorted(canvas.glob('*.dc.html')):
            en = strings(en_page.read_text(encoding='utf-8'))
            dep = strings((canvas / 'de' / en_page.name).read_text(encoding='utf-8'))
            for s in dep & en:                        # same text in both renderings = it came from the template
                if s not in de and s not in same and s not in record_text:
                    missing[s].add(en_page.name.replace('.dc.html', ''))
    print('# Untranslated static template strings (German)\n')
    print(f'{len(missing)} string(s) on German pages come from templates without a de.json entry '
          f'({len(same)} known same-in-German words excluded).\n')
    if missing:
        print('| English text | Pages |\n|---|---|')
        for s, pages in sorted(missing.items()):
            print(f'| {s.replace("|", "/")} | {", ".join(sorted(pages))} |')


if __name__ == '__main__':
    main()
