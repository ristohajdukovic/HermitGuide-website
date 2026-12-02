#!/usr/bin/env python3
"""Bake the first render of every page into its HTML (for search engines and visitors without JavaScript).
Needs: pip install playwright && playwright install chromium   (run after tools/build.py)"""
import asyncio, re, sys, threading, functools, http.server, os
from pathlib import Path
from playwright.async_api import async_playwright

SITE = Path(os.environ.get('HG_OUT', Path(__file__).resolve().parent.parent / 'site'))
PORT = 8765

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=str(SITE))
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), h).serve_forever()

async def main():
    threading.Thread(target=serve, daemon=True).start()
    pages = sorted(SITE.rglob('index.html')) + sorted(SITE.rglob('404.html'))
    exe = os.environ.get('CHROME')
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        for f in pages:
            url = '/' + str(f.relative_to(SITE)).replace('index.html', '')
            pg = await b.new_page(viewport={'width': 1440, 'height': 900})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'http://127.0.0.1:{PORT}{url}')
            await pg.wait_for_function('window.__dcReady === true', timeout=10000)
            inner = await pg.evaluate("document.getElementById('dc-root').innerHTML")
            src = f.read_text(encoding='utf-8')
            src = re.sub(r'(<div id="dc-root">).*?(</div>\n<template id="dc-tpl">)', lambda m: m.group(1) + inner + m.group(2), src, count=1, flags=re.S)
            f.write_text(src, encoding='utf-8')
            print(('ERR ' + '; '.join(errs)) if errs else 'ok ', url)
            await pg.close()
        await b.close()

asyncio.run(main())
