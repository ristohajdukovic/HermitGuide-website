"""Record a scroll through the walk section (and the top of the page for the board) as mp4.
Usage: python3 record.py BASE OUTDIR TAG"""
import glob, os, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

BASE, OUT, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, name in ((1440, 900, 'desktop'), (390, 844, 'mobile')):
        vd = f'/tmp/rec_{TAG}_{name}'
        shutil.rmtree(vd, ignore_errors=True)
        ctx = br.new_context(viewport={'width': w, 'height': h}, record_video_dir=vd, record_video_size={'width': w if w < 800 else 960, 'height': h if w < 800 else 600})
        pg = ctx.new_page()
        pg.goto(BASE + '/', wait_until='networkidle'); pg.wait_for_timeout(5500)   # the board's first flip
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
        hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        pg.evaluate(f"scrollTo(0,{top - h * .6})"); pg.wait_for_timeout(600)
        # forward at a reading pace, then a quick reverse to the middle
        pg.evaluate(f"""async () => {{ let y = {top - h * .6}; const end = {top + hgt - h * .4};
            await new Promise(res => {{ function f() {{ y += 6; scrollTo(0, y); if (y < end) requestAnimationFrame(f); else res(); }} requestAnimationFrame(f); }}); }}""")
        pg.wait_for_timeout(800)
        pg.evaluate(f"""async () => {{ let y = scrollY; const end = {top + hgt * .35};
            await new Promise(res => {{ function f() {{ y -= 30; scrollTo(0, y); if (y > end) requestAnimationFrame(f); else res(); }} requestAnimationFrame(f); }}); }}""")
        pg.wait_for_timeout(1500)
        ctx.close()
        src = glob.glob(vd + '/*.webm')[0]
        dst = f'{OUT}/{TAG}_{name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
        print(dst, os.path.getsize(dst) // 1024, 'KB')
    br.close()
