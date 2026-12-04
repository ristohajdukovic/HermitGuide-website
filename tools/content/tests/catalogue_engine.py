"""Task 07 test helper: run the catalogue engine (components/catalogue/*.js, the only implementation of the catalogue
rules) against the data a generated Tours page carries (HG_CATDATA), with Node. Tests use it instead of reading counts
from the markup, because the counts are computed in the page from the same engine.

  data(html)                 -> HG_CATDATA as a dict
  options(html)              -> {label: (available, coming soon)} for every option of every family, nothing selected
  run(html, script)          -> JSON printed by a Node script that can use HG_TEXT, HG_CATDATA and HG_CAT
"""
import json, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def components():
    for d in (ROOT / 'next/components/catalogue', ROOT / 'src/components/catalogue'):
        if (d / 'catalogue.js').exists():
            return d
    raise FileNotFoundError('components/catalogue/catalogue.js')


def has_engine(html):
    return 'const HG_CATDATA = ' in html


def data(html):
    m = re.search(r'const HG_CATDATA = (.*?);\n', html, re.S)
    return json.loads(m.group(1))


def run(html, script):
    return run_data(data(html), script)


def run_data(catdata, script):
    d = components()
    src = (f'const HG_CATDATA = {json.dumps(catdata, ensure_ascii=False)};\n'
           + (d / 'text.js').read_text(encoding='utf-8') + '\n' + (d / 'catalogue.js').read_text(encoding='utf-8') + '\n' + script)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(src)
    try:
        r = subprocess.run(['node', f.name], capture_output=True, text=True, check=True)
    finally:
        Path(f.name).unlink()
    return json.loads(r.stdout)


_cache = {}


def options(html):
    key = hash(html)
    if key not in _cache:
        _cache[key] = {k: tuple(v) for k, v in run(html, r'''
const out = {};
const AVS = ['available', 'coming_soon'];
HG_CAT.FAMS.forEach((f) => (HG_CATDATA.fam[f] || []).forEach((o) => {
  const st = HG_CAT.empty(); st.f[f] = [o.id];
  const hit = HG_CATDATA.tours.filter((t) => HG_CAT.matches(t, st));
  out[o.label] = AVS.map((a) => hit.filter((t) => t.av === a).length);
}));
console.log(JSON.stringify(out));''').items()}
    return _cache[key]
