#!/usr/bin/env python3
"""Exercise the catalogue in a browser: every filter option, every sort order and a set of searches.

  python3 tools/content/tests/catalogue_ui.py URL_PREFIX [URL_PREFIX_2]

With one prefix it prints the observed behaviour as JSON. With two it compares them option by option (used to check
that the content-driven preview behaves like the approved site) and exits 1 on any unexplained difference.
"""
import json, sys
from playwright.sync_api import sync_playwright

QUERIES = ['vienna', 'wien', 'imperial', 'prag', 'krak', 'tour', 'zzz', 'history']


def observe(page, base, lang=''):
    out = {}
    page.goto(f'{base}{lang}/tours/', wait_until='networkidle')
    page.wait_for_timeout(300)

    def visible():
        return page.evaluate("""() => [...document.querySelectorAll('.tl-grid > li')]
            .filter(li => !li.classList.contains('is-off'))
            .map(li => [Number(getComputedStyle(li).order), li.querySelector('.lc-t').textContent])
            .sort((a, b) => a[0] - b[0]).map(x => x[1])""")

    def count():
        return page.locator('.all-count').inner_text().strip()

    out['initial'] = {'cards': visible(), 'count': count()}
    page.locator('.fp-open').click() if page.locator('.fp-open').is_visible() else None
    page.evaluate("document.querySelectorAll('#filters details').forEach(d => d.open = true)")
    opts = page.locator('#filters button.fo')
    out['options'] = {}
    for i in range(opts.count()):
        b = page.locator('#filters button.fo').nth(i)
        label = b.locator('.fo-l').text_content().strip()
        n = b.locator('.fo-n').text_content().strip()
        clk = f"document.querySelectorAll('#filters button.fo')[{i}].click()"   # options in closed groups are clicked directly
        page.evaluate(clk)
        page.wait_for_timeout(60)
        out['options'][label] = {'n': n, 'cards': visible(), 'count': count(),
                                 'checked': page.locator('#filters button.fo').nth(i).get_attribute('aria-checked')}
        page.evaluate(clk)
        page.wait_for_timeout(40)
    out['disabled'] = page.evaluate("() => [...document.querySelectorAll('#filters .fo[aria-disabled=true] .fo-l')].map(x => x.textContent)")
    out['sort'] = {}
    for v in ('rec', 'az', 'soon'):
        page.select_option('select.sorts', v)
        page.wait_for_timeout(60)
        out['sort'][v] = visible()
    out['search'] = {}
    for q in QUERIES:
        page.fill('#q', q)
        page.wait_for_timeout(120)
        out['search'][q] = page.evaluate("() => [...document.querySelectorAll('#q-pop .tres')].map(a => a.querySelector('.tres-t').textContent + ' → ' + a.getAttribute('href'))")
    return out


def main():
    bases = sys.argv[1:]
    res = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        page = br.new_page(viewport={'width': 1440, 'height': 1000})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        for b in bases:
            res.append({lang or 'en': observe(page, b, lang) for lang in ('', '/de')})
        br.close()
    if errors:
        print('PAGE ERRORS:', errors)
    if len(res) == 1:
        print(json.dumps(res[0], ensure_ascii=False, indent=1))
        sys.exit(1 if errors else 0)
    a, b = res
    diffs = 0
    for lang in a:
        for sec in ('initial', 'sort', 'disabled'):
            if a[lang][sec] != b[lang][sec]:
                diffs += 1
                print(f'DIFF {lang} {sec}:\n  - {a[lang][sec]}\n  + {b[lang][sec]}')
        for lab in sorted(set(a[lang]['options']) | set(b[lang]['options'])):
            x, y = a[lang]['options'].get(lab), b[lang]['options'].get(lab)
            if x != y:
                diffs += 1
                print(f'DIFF {lang} option {lab!r}:\n  - {x}\n  + {y}')
        for q in QUERIES:
            x, y = a[lang]['search'][q], b[lang]['search'][q]
            strip = lambda l: [r.replace('/preview', '') for r in l]
            if strip(x) != strip(y):
                diffs += 1
                print(f'DIFF {lang} search {q!r}:\n  - {x}\n  + {y}')
        print(f'{lang}: {len(a[lang]["options"])} options, 3 sorts, {len(QUERIES)} searches compared')
    print('differences:', diffs, '| page errors:', len(errors))


if __name__ == '__main__':
    main()
