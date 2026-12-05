"""Shared renderers: one implementation per component, fed by content records.

Templates call renderers with directives:  [[hg:NAME key=value ...]]
A directive must be the whole text node (or attribute value, or script expression) it sits in, so a German page never
mixes German data with an English sentence around it. Renderers return escaped HTML, or JavaScript for js:* directives.
"""
from urllib.parse import quote
import html, json, random, re
from pathlib import Path

from tour_page import TourPage
from story_page import StoryPage
from fmt import PLURAL_RULES_JS
from info_pages import InfoPages

DIRECTIVE = re.compile(r'\[\[hg:([\w.:-]+)((?:\s+[\w-]+=[^\s\]]+)*)\s*\]\]')
TOKEN = re.compile(r'(?<!\{)\{([a-z][\w.:|-]*)\}(?!\})')


def esc(s):
    """Escape text the way the canvas writes it: < and > always, & only where it would start an entity."""
    s = re.sub(r'&(?=#?\w+;)', '&amp;', str(s))
    return s.replace('<', '&lt;').replace('>', '&gt;')


def esc_attr(s):
    return esc(s).replace('"', '&quot;')


def js(value):
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/')


def media(cat, ref):
    return cat.media_path(ref).read_text(encoding='utf-8').strip()


CANCEL = ('<svg class="cancel" width="96" height="96" viewBox="0 0 100 100" aria-hidden="true" '
          'style="right:-14px;bottom:-14px;transform:rotate(-14deg)"><circle cx="50" cy="50" r="40" fill="none" stroke="#33458A" '
          'stroke-width="2.4"></circle><circle cx="50" cy="50" r="34" fill="none" stroke="#33458A" stroke-width="1.2"></circle>'
          '<text x="50" y="47" text-anchor="middle" font-family="Courier Prime, monospace" font-weight="700" font-size="12" '
          'fill="#33458A" letter-spacing="1.5">{top}</text><text x="50" y="62" text-anchor="middle" font-family="Courier Prime, '
          'monospace" font-weight="700" font-size="10" fill="#33458A" letter-spacing="1">{bottom}</text><path d="M-40 38 q8 -6 16 0 '
          't16 0 t16 0 M-40 50 q8 -6 16 0 t16 0 t16 0 M-40 62 q8 -6 16 0 t16 0 t16 0" fill="none" stroke="#33458A" stroke-width="2" '
          'transform="translate(30 0)" opacity=".85"></path></svg>')


COMPONENTS = None   # src/components (or the preview's overlay): set by generate.py next to the templates


class Renderer(TourPage, StoryPage, InfoPages):
    def __init__(self, cat, fmt, loc, page=None):
        self.cat, self.f, self.loc = cat, fmt, loc
        self.page = page or {}          # {'kind': 'tour'|'destination'|'static', 'rec': record, 'name': canvas name}
        self.links = cat.links           # record id -> canvas file name (for link_map)

    # ------------------------------------------------------------------------------------------------ text
    def L(self, value):
        """Pick the current locale from a localized field."""
        return value[self.loc] if isinstance(value, dict) else value

    def ui(self, key, n=None, **bind):
        if key not in self.cat.ui:
            raise KeyError(f'missing UI string {key!r} in content/ui.json')
        entry = self.cat.ui[key]
        self.cat.__dict__.setdefault('ui_used', set()).add(key)       # Task 11: unused-key report
        if self.loc not in entry:
            raise KeyError(f'UI string {key!r} has no {self.loc} text')
        val = entry[self.loc]
        if n is None and entry.get('count'):                 # the count that picks the plural form comes from the catalogue
            n = int(self.fill('{' + entry['count'] + '}', **bind))
        if isinstance(val, dict) and entry.get('claim'):      # site-wide copy: one text per catalogue state
            claim = self.cat.claims[entry['claim']]
            # Task 10: exactly one tour available and a "single" form exists: name the tour, never "every tour"
            # Task 10.1: provisional record states use the "*_provisional" forms where the string has them
            conf = claim.get('confirmed', True)
            if claim.get('single') and 'single' in val:
                val = val['single_provisional'] if not conf and 'single_provisional' in val else val['single']
            elif claim['state'] in ('uniform', 'all') and not conf and 'provisional' in val:
                val = val['provisional']
            else:
                val = val[claim['state']]
            if n is None and isinstance(claim['value'], int) and not isinstance(claim['value'], bool):
                n = claim['value']
        if isinstance(val, dict):
            val = self.f.plural(n, val, self.loc)
        return self.fill(val, n=n, **bind)

    def fill(self, text, **bind):
        def rep(m):
            name, *filters = m.group(1).split('|')
            v = self.resolve(name, bind)
            if name == 'n' and not filters and isinstance(v, int) and abs(v) >= 1000 and self.f.U(self.loc):
                v = self.f.number(v, self.loc)        # Task 11: large counts with the locale's group separator
            for flt in filters:
                if flt in ('word', 'Word'):
                    v = self.f.word(int(v), self.loc, cap=flt == 'Word')
                elif flt == 'upper':
                    v = str(v).upper()
                elif flt == 'pad':
                    v = f'{int(v):02d}'
            return str(v)
        out = TOKEN.sub(rep, text)
        if self.f.U(self.loc):   # Task 11: a value ending in an abbreviation ("30 Min.") before the sentence's full stop
            out = re.sub(r'(\u00a0[^\s\u00a0.]{1,4}\.)\.(?=\s|$|<)', r'\1', out)   # units follow a no-break space
        return out

    # ------------------------------------------------------------------------------------- Task 11: runtime text
    def stamp_word(self, kind, num=None):
        """The word on a postmark stamp ("LIVE", "STOP 01"); Task 11 sources keep it under art.stamp.*. The stamp's town
        is the destination's own local name in every language (Wien), like a real postmark."""
        if f'art.stamp.{kind}' not in self.cat.ui:
            return 'LIVE' if kind == 'live' else f'STOP {num:02d}'
        return esc(self.ui(f'art.stamp.{kind}', num=num) if num is not None else self.ui(f'art.stamp.{kind}'))

    def meta_join(self, parts):
        """Short facts on one line ("1 h 30 · 12 stops"). Task 11 sources keep each fact unbroken (no-break spaces inside a
        fact), so a longer language wraps between facts, never inside "12 Stationen"."""
        if self.f.U(self.loc):
            parts = [re.sub(r'(\d) (?=[^\W\d_])', '\\1\u00a0', str(x)) for x in parts]
        return ' · '.join(parts)

    def L_cfg(self):
        return self.cat.locales['locales'][self.loc]

    def faq_no(self, i):
        """Question number in FAQ lists ("Q.05" / "F.05"); Task 11 sources keep the pattern under faq.number."""
        return esc(self.ui('faq.number', num=i)) if 'faq.number' in self.cat.ui else f'Q.{i:02d}'

    def l10n2(self):
        """Task 11 sources (content/copy, runtime.* strings, plural count texts for the browser)."""
        return 'runtime.demo.pause' in self.cat.ui

    def forms(self, key):
        """The plural forms of a count text in this locale, placeholders kept for the browser ({n} or [n])."""
        v = self.cat.ui[key][self.loc]
        self.cat.__dict__.setdefault('ui_used', set()).add(key)
        return v if isinstance(v, dict) else {'other': v}

    def js_runtime(self):
        """HG_RT: the page's runtime texts (content/copy/runtime.json, this locale only), the locale's plural rule and the
        device-voice language, for every script on the page. JS never carries English literals or a two-form plural."""
        cfg = self.cat.locales['locales'][self.loc]
        msgs = {k[len('runtime.'):]: self.cat.ui[k][self.loc] for k in sorted(self.cat.ui) if k.startswith('runtime.')}
        self.cat.__dict__.setdefault('ui_used', set()).update('runtime.' + k for k in msgs)
        return ('const HG_RT = {\n'
                f'  lang: {js(self.loc)}, speech: {js(cfg.get("speech", self.loc))},\n'
                f'  rule: {PLURAL_RULES_JS[cfg.get("plural_rule", "one_other")]},\n'
                f'  m: {js(msgs)},\n'
                "  num(n) { return String(Math.trunc(Number(n) || 0)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, " + js(cfg['group']) + "); },\n"
                '  plural(n) { return this.rule(Math.abs(Math.trunc(Number(n) || 0))); },\n'
                "  pick(forms, n) { if (typeof forms === 'string') return forms; if (Number(n) === 0 && 'zero' in forms) return forms.zero; const c = this.plural(n); "
                "if (c in forms) return forms[c]; console.error('[HG_RT] plural form ' + c + ' missing'); return forms.other || Object.values(forms)[0]; },\n"
                "  t(k, v) { const s = this.m[k]; if (s == null) { console.error('[HG_RT] missing text ' + k); return ''; } "
                "return String(typeof s === 'object' ? this.pick(s, v && v.n) : s).replace(/\\{(\\w+)\\}/g, (m, x) => (v && x in v ? String(v[x]) : m)); }\n"
                '};\n')

    def resolve(self, name, bind):
        if name in bind and not isinstance(bind[name], dict):
            return bind[name]
        if name.startswith('ui:'):                          # a UI string (e.g. a site-wide claim) inside record text
            return self.ui(name[3:], **{k: v for k, v in bind.items() if k != 'n'})
        if ':' in name:                                   # tour:imperial-vienna.title
            kind_id, field = name.split('.', 1)
            kind, rid = kind_id.split(':')
            rec = self.cat.get(kind, rid)
            if rec is None:
                raise KeyError(f'token {{{name}}} refers to a missing {kind} {rid!r}')
            return self.view(rec, field)
        head, _, field = name.partition('.')
        if head == 'all':
            return self.all_view(field)
        rec = bind.get(head) if isinstance(bind.get(head), dict) else (self.page.get('rec') if self.page.get('kind') == head else None)
        if rec is None:
            raise KeyError(f'token {{{name}}} has no {head} in this context')
        return self.view(rec, field)

    def all_view(self, field):
        cat = self.cat
        # only reached from the 'uniform' (or 'all', for *_min) form of a claim, so the value holds for every available tour
        if field in ('preview', 'devices_included'):
            claim = cat.claims['preview' if field == 'preview' else 'devices']
            if claim['state'] != 'uniform':      # {all.*} values exist only where every available tour shares them
                raise KeyError(f'{{all.{field}}} used outside the "uniform" form of a claim (state is {claim["state"]})')
            return self.ui('preview.first_stops' if field == 'preview' else 'entitlement.devices_included', n=claim['value'])
        if field in ('preview_min', 'devices_min'):
            return cat.claims[field[:-4]]['min']
        if field == 'tour':                     # Task 10: the one tour on sale ("single" claim forms only)
            if not getattr(cat, 'single_tour', None):
                raise KeyError('{all.tour} used while more or fewer than one tour is available')
            return self.L(cat.single_tour['title'])
        live = [d for d in cat.destinations if d['publication'] == 'published' and d['_status'] == 'available']
        soon = [d for d in cat.destinations if d['publication'] == 'published' and d['_status'] == 'coming_soon']
        if field == 'available_destinations':
            return self.f.join([self.L(d['name']) for d in live], self.loc)
        if field == 'n_available_destinations':
            return len(live)
        if field == 'soon_destinations':
            return self.f.join([self.L(d['name']) for d in soon], self.loc)
        if field == 'n_soon_destinations':
            return len(soon)
        raise KeyError(f'unknown site-wide token all.{field}')

    # ----------------------------------------------------------------------------------------------- views
    def view(self, rec, field):
        if rec.kind == 'tour':
            return self.tour_view(rec, field)
        if rec.kind == 'destination':
            return self.dest_view(rec, field)
        if rec.kind == 'stop':
            return self.L(rec['name']) if field == 'name' else self.L(rec.get(field))
        if rec.kind == 'story' and field == 'title':
            return self.L(rec['title'])
        raise KeyError(f'no view for {rec.kind}.{field}')

    def tour_view(self, t, field):
        f, loc = self.f, self.loc
        if field in ('title', 'subtitle', 'summary'):
            return self.L(t[field])
        if field == 'description':      # optional: cards fall back to the summary
            return self.fill(self.L(t['description']), tour=t) if t.get('description') else self.L(t['summary'])
        if field == 'full_title':
            return self.ui('tour.full_title', title=self.L(t['title']), subtitle=self.L(t['subtitle'])) if t.get('subtitle') else self.L(t['title'])
        if field == 'stops':
            return t['_counts']['stops']
        if field == 'stories':
            return len(t['_stories'])
        if field in t.get('_counts', {}):
            return t['_counts'][field]
        if field == 'stops_label':
            return self.ui('count.stops', n=t['_counts']['stops'])
        if field == 'duration_range':
            m = self.tp_minutes(t)
            return f.minutes_range(min(m), max(m), loc)
        if field == 'duration_modes':
            if not all(x.get('experience_minutes') for x in t['durations']['modes']):
                return f.minutes(t['durations']['experience_minutes'], loc)
            return ' · '.join(f'{self.tp_mode_name(x)} {f.minutes(x["experience_minutes"], loc)}' for x in t['durations']['modes'])
        if field == 'distance':
            return f.distance(t['distance']['metres'], loc)
        com = t['commercial']
        if field == 'price':
            return f.money(com['price']['amount_minor'], com['currency'], loc)
        if field == 'reference_price':
            return f.money(com['reference_price']['amount_minor'], com['currency'], loc)
        if field == 'preview_stops':
            return t['preview']['stops']
        if field == 'preview':
            return self.ui('preview.first_stops', n=t['preview']['stops'])
        if field == 'devices':
            return com['entitlement']['devices']
        if field == 'devices_included':
            return self.ui('entitlement.devices_included', n=com['entitlement']['devices'])
        if field == 'languages':
            return f.join([f.language(x, loc) for x in t['narration']['languages']], loc, 'comma')
        if field == 'languages_and':
            return f.join([f.language(x, loc) for x in t['narration']['languages']], loc)
        if field == 'destination':
            return self.L(t['_dest']['name'])
        if field == 'country':
            return self.L(self.cat.get('country', t['_dest']['country'])['name'])
        if field == 'themes':
            return ' · '.join(self.L(self.cat.get('theme', x)['name']) for x in t['themes'])
        if field == 'tickets':
            return self.L(t['practical']['tickets'])
        if field in ('start_stop', 'end_stop'):
            return self.L(self.end_stop(t, field == 'end_stop')['name'])
        if field == 'start':                    # derived from the first and last stop: never typed twice
            a, b = self.end_stop(t, False), self.end_stop(t, True)
            loc_of = lambda s: self.L(s['location']) if s.get('location') else self.ui('route.at', name=self.L(s['name']))
            circ = t['route']['type'] == 'circular'
            key = 'route.start_end' + ('.circular' if circ else '') + ('.access' if a.get('access') else '')
            return self.ui(key, start=loc_of(a), end=loc_of(b), access=self.L(a['access']) if a.get('access') else '')
        if field == 'end':
            note = (t.get('practical') or {}).get('end_note')
            name = self.L(self.end_stop(t, True)['name'])
            return self.ui('route.end_note', name=name, note=self.L(note)) if note else self.ui('route.end', name=name)
        if field == 'preview_stop_names':       # "the State Opera and the Secession"
            first = [self.cat.get('stop', s) for s in t['_stops'][:t['preview']['stops']]]
            return f.join([self.L(s.get('name_in_sentence') or s['name']) for s in first], loc)
        if field == 'url':
            return self.links[('tour', t['id'])]
        raise KeyError(f'unknown tour field {field!r}')

    def dest_view(self, d, field):
        if field == 'name':
            return self.L(d['name'])
        if field == 'country':
            return self.L(self.cat.get('country', d['country'])['name'])
        if field == 'local_name':
            return d.get('local_name') or self.L(d['name'])
        if field == 'n_available':
            return len(d['_available'])
        if field == 'n_soon':
            return len(d['_soon'])
        if field == 'walk_today':        # Task 10 §14: "which tour can I walk today", from the catalogue state
            return self.dest_walk_today(d)
        raise KeyError(f'unknown destination field {field!r}')

    def dest_walk_today(self, d):
        av, soon, paused = d['_available'], d['_soon'], d['_paused']
        names = lambda ts: self.f.join([self.L(t['title']) for t in ts], self.loc)
        if not (av or soon or paused):
            return self.ui('dest.today.none', name=self.L(d['name']))
        out = []
        if len(av) == 1:
            out.append(self.ui('dest.today.one', tour=self.L(av[0]['title']), summary=self.L(av[0]['summary'])))
        elif av:
            out.append(self.ui('dest.today.many', n=len(av), tours=names(av)))
        elif soon:
            out.append(self.ui('dest.today.soon_only', n=len(soon)))
        else:
            out.append(self.ui('dest.today.none_now'))
        if paused:
            out.append(self.ui('dest.today.paused', n=len(paused), tours=names(paused)))
        if av and soon:
            out.append(self.ui('dest.today.soon', n=len(soon)))
        return ' '.join(out)

    # ------------------------------------------------------------------------------------------- utilities
    def end_stop(self, t, last):
        entries = [e for e in t['route']['entries'] if 'stop' in e and e.get('role', 'core') != 'micro']
        return self.cat.get('stop', (entries[-1] if last else entries[0])['stop'])

    def shown(self, v):
        return isinstance(v, dict) and v.get('status') in self.cat.shown_states     # + proposed in the handoff demo only

    def has_preview(self, t):
        return self.shown(t.get('preview')) and t['preview'].get('stops', 0) > 0

    def known(self, t, key):
        v = t.get(key) or {}
        return v.get('status') in self.cat.shown_states

    def href(self, kind, rid, anchor=''):
        return self.links[(kind, rid)] + anchor

    def placement(self, key):
        spec = self.cat.placements[key]
        ids = spec['ids'] if 'ids' in spec else [spec['id']]
        recs = [self.cat.get(spec['kind'], i) for i in ids]
        return [r for r in recs if r is not None and r.get('publication', 'published') == 'published']

    def home_cfg(self, key, default):
        return (self.cat.site.get('homepage') or {}).get(key, default)

    def featured_tours(self, key):
        """Featured tours on the homepage: the placement's order, only tours on sale with a page (never coming soon or
        paused), at most homepage.featured_max (site.json)."""
        tours = [t for t in self.placement(key) if t.get('_page') and t['availability'] == 'available']
        return tours[:self.home_cfg('featured_max', 6)]

    def interest_themes(self):
        """Themes with tours on sale (with a page), in themes.json order. Empty unless at least homepage.interest.min_themes
        themes qualify, so the section only appears with a real choice."""
        cfg = self.home_cfg('interest', {})
        sell = [t for t in self.cat.listed_tours if t.get('_page') and t['availability'] == 'available']
        out = [(th, [t for t in sell if th['id'] in t['themes']]) for th in self.cat.themes]
        out = [(th, ts) for th, ts in out if ts]
        return out if len(out) >= cfg.get('min_themes', 3) else []

    def interest_cards(self, args=None):
        cfg = self.home_cfg('interest', {})
        per = cfg.get('tours_per_theme', 3)
        items = []
        for th, ts in self.interest_themes():
            links = ''.join(f'<li><a href="{self.href("tour", t["id"])}">{esc(self.tour_view(t, "title"))}</a>'
                            f'<span class="mono">{esc(self.tour_view(t, "destination"))}</span></li>' for t in ts[:per])
            more = ''
            if args and args.get('link') == 'filter':      # Task 07: the theme opens the Tours catalogue filtered by it
                more = (f'<a class="int-all" href="{self.cat.static_link("PM-Tours")}?theme={th["id"]}">'
                        f'{esc(self.ui("cat.theme_all", theme=self.L(th["name"])))}<span aria-hidden="true"> →</span></a>')
            items.append(f'<li class="int-card"><h3 class="serif int-t">{esc(self.L(th["name"]))}</h3>'
                         f'<p class="mono int-n">{esc(self.ui("home.interest.count", n=len(ts)))}</p>'
                         f'<ul class="int-tours">{links}</ul>{more}</li>')
        return '<ul class="int-grid">' + ''.join(items) + '</ul>'

    # ------------------------------------------------------------------------------------------------ search
    # Task 05.1: one destination/tour search for Home and Tours (markup here, behaviour in js:search = HG_SEARCH, data in
    # js:search_index). Results open on click and on Enter, stay open while focus moves inside the search, close on
    # Escape and when focus or a pointer leaves it.
    SEARCH_ICON = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
                   'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>')

    def search(self, args):
        ui = self.ui
        cls = 'tsearch' + (' ' + args['class'] if args.get('class') else '')
        more = (f'<a class="tpop-all" href="{self.cat.static_link("PM-Tours")}" onClick="{{{{closePop}}}}" onBlur="{{{{onBlur}}}}">'
                f'{esc(ui("search.all"))}</a>') if args.get('all') == 'yes' else ''
        return (f'<div class="{cls}" role="search">\n<label class="sr" for="q">{esc(ui("search.label"))}</label>\n'
                f'<input id="q" type="search" autocomplete="off" placeholder="{esc_attr(ui(args.get("placeholder", "search.placeholder")))}" role="combobox" '
                f'aria-autocomplete="list" aria-controls="q-pop" aria-expanded="{{{{showPopStr}}}}" value="{{{{q}}}}" onChange="{{{{onQ}}}}" '
                f'onFocus="{{{{onFocus}}}}" onBlur="{{{{onBlur}}}}" onKeyDown="{{{{onKey}}}}">\n'
                f'<button type="button" class="go" aria-label="{esc_attr(ui("search.button"))}" onClick="{{{{onFocus}}}}" onBlur="{{{{onBlur}}}}">{self.SEARCH_ICON}</button>\n'
                f'<sc-if value="{{{{showPop}}}}" hint-placeholder-val="{{{{ false }}}}">\n'
                f'<div id="q-pop" class="tpop" role="listbox" aria-label="{esc_attr(ui("search.results"))}">\n<span class="tpop-l">{{{{popLabel}}}}</span>\n'
                f'<sc-for list="{{{{results}}}}" as="r" hint-placeholder-count="3">\n'
                f'<a class="tres" role="option" href="{{{{r.href}}}}" onClick="{{{{r.go}}}}" onBlur="{{{{onBlur}}}}"><span class="tres-b">{{{{r.badge}}}}</span>'
                f'<span class="tres-txt"><span class="tres-t">{{{{r.title}}}}</span><span class="mono tres-s">{{{{r.sub}}}}</span></span></a>\n</sc-for>\n'
                f'<sc-if value="{{{{noResults}}}}" hint-placeholder-val="{{{{ false }}}}"><p class="tpop-empty">{self.directive("t:search.empty", {})}</p>{more}</sc-if>\n'
                f'</div>\n</sc-if>\n</div>')

    def js_search(self):
        labels = {'popular': self.ui('search.popular'), 'one': self.ui('search.n_results', n=1).replace('1', '{n}', 1),
                  'other': self.ui('search.n_results', n=2).replace('2', '{n}', 1)}
        if self.l10n2():
            labels = {'popular': self.ui('search.popular'), 'results': self.forms('search.n_results')}
        return ('const HG_SEARCH = {\n'
                f'  labels: {js(labels)},\n'
                '  vals(c) {\n'
                "    const s = c.state, q = s.q || '', t = q.trim().toLowerCase();\n"
                "    const raw = t ? HG_INDEX.filter((it) => t.split(/\\s+/).every((w) => (it.title + ' ' + it.sub + ' ' + it.keys).toLowerCase().indexOf(w) !== -1)) : HG_INDEX.slice(0, 3);\n"
                '    const close = () => { clearTimeout(c._bt); c.setState({ focus: false }); };\n'
                '    return {\n'
                '      q: q,\n'
                '      onQ: (e) => c.setState({ q: e.target.value, focus: true }),\n'
                '      onFocus: () => { clearTimeout(c._bt); c.setState({ focus: true }); },\n'
                "      // focus moving inside the search (field, button, results) keeps the results open; leaving closes them\n"
                "      onBlur: (e) => { const n = e && e.relatedTarget; if (n && n.closest && n.closest('.tsearch')) return; clearTimeout(c._bt); c._bt = setTimeout(() => c.setState({ focus: false }), 180); },\n"
                "      onKey: (e) => { if (e.key === 'Escape' && c.state.focus) { e.preventDefault(); close(); } },\n"
                '      closePop: close,\n'
                '      showPop: s.focus,\n'
                "      showPopStr: s.focus ? 'true' : 'false',\n"
                "      popLabel: t ? " + ("HG_RT.pick(HG_SEARCH.labels.results, raw.length).replace('{n}', HG_RT.num(raw.length))" if self.l10n2() else "HG_SEARCH.labels[raw.length === 1 ? 'one' : 'other'].replace('{n}', raw.length)") + " : HG_SEARCH.labels.popular,\n"
                '      results: raw.map((r) => ({ ...r, go: close })),\n'
                '      noResults: !!t && raw.length === 0,\n'
                '    };\n'
                '  },\n'
                '};')

    # Task 07 search (v2): the same field, now a form that submits to the Tours catalogue (?q=), so the term also works
    # without JavaScript. Suggestions use HG_TEXT (accent-, case- and whitespace-insensitive) and include coming-soon
    # tours, which lead to the catalogue filtered by their title (they have no page). Enter submits: on Tours the
    # catalogue filters in place (the page's onSearch), elsewhere the browser opens the Tours catalogue.
    def search_v2(self, args):
        ui = self.ui
        cls = 'tsearch' + (' ' + args['class'] if args.get('class') else '')
        tours = self.cat.static_link('PM-Tours')
        return (f'<form class="{cls}" role="search" action="{tours}" method="get" onKeyDown="{{{{onFormKey}}}}">\n'
                f'<label class="sr" for="q">{esc(ui("search.label"))}</label>\n'
                f'<input id="q" name="q" type="search" autocomplete="off" enterkeyhint="search" maxlength="120" placeholder="{esc_attr(ui(args.get("placeholder", "search.placeholder")))}" role="combobox" '
                f'aria-autocomplete="list" aria-controls="q-pop" aria-expanded="{{{{showPopStr}}}}" value="{{{{q}}}}" onChange="{{{{onQ}}}}" '
                f'onFocus="{{{{onFocus}}}}" onBlur="{{{{onBlur}}}}" onKeyDown="{{{{onKey}}}}">\n'
                f'<button type="submit" class="go" aria-label="{esc_attr(ui("search.button"))}" onClick="{{{{onGo}}}}" onBlur="{{{{onBlur}}}}">{self.SEARCH_ICON}</button>\n'
                f'<sc-if value="{{{{showPop}}}}" hint-placeholder-val="{{{{ false }}}}">\n'
                f'<div id="q-pop" class="tpop" role="listbox" aria-label="{esc_attr(ui("search.results"))}">\n<span class="tpop-l">{{{{popLabel}}}}</span>\n'
                f'<sc-for list="{{{{results}}}}" as="r" hint-placeholder-count="3">\n'
                f'<a class="tres" role="option" href="{{{{r.href}}}}" onClick="{{{{r.go}}}}" onBlur="{{{{onBlur}}}}"><span class="tres-b">{{{{r.badge}}}}</span>'
                f'<span class="tres-txt"><span class="tres-t">{{{{r.title}}}}</span><span class="mono tres-s">{{{{r.sub}}}}</span></span></a>\n</sc-for>\n'
                f'<sc-if value="{{{{noResults}}}}" hint-placeholder-val="{{{{ false }}}}"><p class="tpop-empty">{self.directive("t:search.empty", {})}</p></sc-if>\n'
                f'<sc-if value="{{{{hasTerm}}}}" hint-placeholder-val="{{{{ false }}}}"><a class="tpop-all" href="{{{{allHref}}}}" onClick="{{{{onAll}}}}" onBlur="{{{{onBlur}}}}">{{{{allLabel}}}}</a></sc-if>\n'
                f'</div>\n</sc-if>\n</form>')

    def search_index_v2(self):
        f, items = self.f, []
        tours_href = self.cat.static_link('PM-Tours')
        for i, t in enumerate(self.cat_tours()):
            if not t['_page'] and t['availability'] != 'coming_soon':
                continue
            parts = [self.ui('search.kind.tour'), self.tour_view(t, 'destination')]
            if t['availability'] == 'coming_soon':
                parts.append(self.ui('status.coming_soon'))
            elif t['availability'] == 'temporarily_unavailable':
                parts.append(self.ui('status.temporarily_unavailable'))
            else:
                if self.known(t, 'durations'):
                    parts.append(self.tour_view(t, 'duration_range'))
                if t['commercial'].get('price_status') == 'announced':
                    parts.append(self.tour_view(t, 'price'))
            href = self.href('tour', t['id']) if t['_page'] else f'{tours_href}?q={quote(self.L(t["title"]))}#tour-{t["slug"]}'
            items.append({'badge': t.get('code') or t['_dest']['code'], 'title': self.L(t['title']), 'sub': ' · '.join(parts), 'href': href,
                          'keys': self.cat_row(t, i)['text'], 'soon': t['availability'] == 'coming_soon'})
        for d in self.cat.destinations:
            if d['publication'] != 'published':
                continue
            status = self.ui('search.status.available' if d['_status'] == 'available' else 'search.status.coming_soon')
            href = self.href('destination', d['id']) if d['_page'] else self.cat.static_link('PM-Cities') + '#' + d['slug']
            names = ' '.join(sorted({v for v in d['name'].values() if isinstance(v, str)}))
            country = self.cat.get('country', d['country'])
            cn = ' '.join(sorted({v for v in country['name'].values() if isinstance(v, str)}))
            items.append({'badge': d['code'], 'title': self.L(d['name']),
                          'sub': ' · '.join([self.ui('search.kind.city'), self.dest_view(d, 'country'), status]),
                          'href': href, 'keys': ' '.join([names, d.get('local_name') or '', cn, self.L(d['search_keywords'])])})
        return f'const HG_INDEX = {js(items)};'

    def js_search_v2(self, args):
        labels = {'popular': self.ui('search.popular'), 'one': self.ui('search.n_results', n=1).replace('1', '{n}', 1),
                  'other': self.ui('search.n_results', n=2).replace('2', '{n}', 1), 'all': self.ui('cat.search_for')}
        if self.l10n2():
            labels = {'popular': self.ui('search.popular'), 'results': self.forms('search.n_results'), 'all': self.ui('cat.search_for')}
        return ('const HG_SEARCH = {\n'
                f'  labels: {js(labels)},\n'
                f'  tours: {js(self.cat.static_link("PM-Tours"))},\n'
                '  index: HG_INDEX.map((it) => ({ it: it, n: HG_TEXT.norm(it.title + \' \' + it.sub + \' \' + it.keys) })),\n'
                '  vals(c) {\n'
                "    const s = c.state, q = s.q || '', t = HG_TEXT.norm(q);\n"
                '    const raw = t ? HG_SEARCH.index.filter((x) => HG_TEXT.match(x.n, t)).map((x) => x.it) : HG_INDEX.filter((x) => !x.soon).slice(0, 3);\n'
                '    const close = () => { clearTimeout(c._bt); c.setState({ focus: false }); };\n'
                "    const term = q.replace(/\\s+/g, ' ').trim();\n"
                "    const allHref = HG_SEARCH.tours + (term ? '?q=' + encodeURIComponent(term) : '') + (location.search.indexOf('font=one') !== -1 ? (term ? '&' : '?') + 'font=one' : '');\n"
                '    // submit: the Tours page filters its catalogue in place (onSearch); any other page opens the catalogue\n'
                '    const submit = () => { close(); if (typeof c.onSearch === \'function\') c.onSearch(term); else location.href = allHref; };\n'
                '    return {\n'
                '      q: q,\n'
                '      onQ: (e) => c.setState({ q: e.target.value, focus: true }),\n'
                '      onFocus: () => { clearTimeout(c._bt); c.setState({ focus: true }); },\n'
                "      onBlur: (e) => { const n = e && e.relatedTarget; if (n && n.closest && n.closest('.tsearch')) return; clearTimeout(c._bt); c._bt = setTimeout(() => c.setState({ focus: false }), 180); },\n"
                "      onKey: (e) => { if (e.key === 'Escape' && c.state.focus) { e.preventDefault(); close(); } },\n"
                "      onFormKey: (e) => { if (e.key === 'Enter' && e.target && e.target.id === 'q') { e.preventDefault(); submit(); } },\n"
                '      onGo: (e) => { e.preventDefault(); submit(); },\n'
                '      onAll: (e) => { if (typeof c.onSearch === \'function\') { e.preventDefault(); submit(); } else close(); },\n'
                '      closePop: close,\n'
                '      showPop: s.focus,\n'
                "      showPopStr: s.focus ? 'true' : 'false',\n"
                "      popLabel: t ? " + ("HG_RT.pick(HG_SEARCH.labels.results, raw.length).replace('{n}', HG_RT.num(raw.length))" if self.l10n2() else "HG_SEARCH.labels[raw.length === 1 ? 'one' : 'other'].replace('{n}', raw.length)") + " : HG_SEARCH.labels.popular,\n"
                '      results: raw.slice(0, 8).map((r) => ({ ...r, go: close })),\n'
                '      noResults: !!t && raw.length === 0,\n'
                '      hasTerm: !!t, allHref: allHref, allLabel: HG_TEXT.fill(HG_SEARCH.labels.all, { q: term }),\n'
                '    };\n'
                '  },\n'
                '};')

    def demo_tour(self):
        if self.page.get('kind') == 'tour':
            return self.page['rec']
        return self.placement('demo')[0]

    ART_FALLBACK = 'fallback/destination.svg'      # Task 08.1: the generic Hermit Guide artwork (content/media)

    def dest_art(self, d, kind='card'):
        """A destination's artwork: its own file when it has one; the stamp falls back to the card art; both fall back to
        the generic artwork when absent or in preparation (CONTENT.md "Optional artwork")."""
        card = d.get('card_art') if isinstance(d.get('card_art'), str) else None
        if kind == 'stamp':
            st = (d.get('stamp') or {}).get('art')
            return st if isinstance(st, str) else (card or self.ART_FALLBACK)
        return card or self.ART_FALLBACK

    def art(self, t):
        """Media fallback: a tour without its own stamp art uses its destination's card art."""
        return t.get('art') or self.dest_art(t['_dest'])

    def stamp_art(self, ref):
        return media(self.cat, ref)

    # ============================================================================================ COMPONENTS
    def price(self, t, foot=False):
        com = t['commercial']
        if com.get('price_status') != 'announced':
            return ''
        out = f'<span class="price"><b>{esc(self.tour_view(t, "price"))}</b>'
        ref = com.get('reference_price')
        if ref and ref.get('display', True):        # the data stays; display: false hides the comparison price
            out += (f'<s><span class="sr">{esc(self.ui("price.reference." + ref["kind"]))}</span>'
                    f'{esc(self.tour_view(t, "reference_price"))}</s>')
        if foot:
            tiny = []
            promo = com.get('promotion') or {}
            if promo.get('label') and promo.get('display', True):
                tiny.append(self.cat.ui['price.promotion'][promo['label']][self.loc])
            if com.get('entitlement'):
                tiny.append(self.tour_view(t, 'devices_included'))
            if tiny:
                out += f'<span class="tiny">{esc(" · ".join(tiny))}</span>'
        return out + '</span>'

    def facts(self, t, hero=False):
        rows = []
        if self.known(t, 'durations'):
            rows.append(('fact.duration', self.tour_view(t, 'duration_range')))
        if self.known(t, 'distance'):
            rows.append(('fact.distance', self.tour_view(t, 'distance')))
        if t['_stops']:
            rows.append(('fact.stops', str(t['_counts']['stops'])))
        if self.shown(t['narration']):
            rows.append(('fact.audio', self.tour_view(t, 'languages')))
        if not hero:
            if self.has_preview(t):
                rows.append(('fact.preview', self.tour_view(t, 'preview')))
            if t['commercial'].get('entitlement'):
                rows.append(('fact.companion', self.tour_view(t, 'devices_included')))
        cls = 'tc-facts hero-facts' if hero else 'tc-facts'
        return (f'<dl class="{cls}">\n' + ''.join(f'<div><dt>{esc(self.ui(k))}</dt><dd>{esc(v)}</dd></div>\n' for k, v in rows) + '</dl>')

    def tour_stamp(self, t, cancel=True):
        d = t['_dest']
        art = self.stamp_art(self.art(t))
        if cancel and t['availability'] == 'available':
            art += CANCEL.format(top=esc((d.get('local_name') or d['name']['en']).upper()), bottom=self.stamp_word('live'))
        return (f'<div class="tc-stamp"><div class="stamp"><div class="stamp-in"><div class="stamp-art">{art}</div>'
                f'<div class="stamp-row"><span class="stamp-name">{esc(self.L(t["title"]))}</span></div>'
                f'<span class="stamp-iss">{esc(self.ui("stamp.issued", year=t["issued"]))}</span></div></div></div>')

    def tour_card(self, t, i, variant='plain'):
        kicker = self.ui('card.kicker', destination=self.tour_view(t, 'destination'), country=self.tour_view(t, 'country'),
                         themes=self.tour_view(t, 'themes'))
        link = self.href('tour', t['id'])
        cls = 'tourcard feat-tour' if variant == 'home' else 'tourcard'
        kick = (f'<div class="tc-kick"><span class="pill pill-solid">{esc(self.ui("card.featured"))}</span><span class="mono">{esc(kicker)}</span></div>'
                if variant == 'home' else f'<span class="mono">{esc(kicker)}</span>')
        return (f'<article class="{cls}" aria-labelledby="t{i}-h">\n{self.tour_stamp(t)}\n<div class="tc-info">\n{kick}\n'
                f'<h3 id="t{i}-h" class="serif d3"><a class="tc-link" href="{link}">{esc(self.tour_view(t, "full_title"))}</a></h3>\n'
                f'<p>{esc(self.tour_view(t, "description"))}</p>\n{self.facts(t)}\n'
                f'<div class="tc-foot">{self.price(t, foot=True)}<a class="btn btn-red" href="{link}">{esc(self.ui("card.explore"))}</a></div>\n'
                f'</div>\n</article>')

    def tour_cards(self, tours, variant='plain'):
        tours = [t for t in tours if t['_page']]
        if not tours:
            return ''
        grid = 'tour-grid one' if variant == 'home' and len(tours) == 1 else 'tour-grid'
        style = ' style="margin-top: 40px;"' if variant == 'destination' else ''
        return f'<div class="{grid}"{style}>\n' + '\n'.join(self.tour_card(t, i + 1, variant) for i, t in enumerate(tours)) + '\n</div>'

    def lc_card(self, t, i, bound=True):
        """Catalogue stamp card; in the catalogue the class/order bindings come from the generic catalogue script."""
        tags = esc(self.ui('card.tags', destination=self.tour_view(t, 'destination'), themes=self.tour_view(t, 'themes')))
        art = self.stamp_art(self.art(t))
        title, summ = esc(self.L(t['title'])), esc(self.L(t['summary']))
        li = f'<li class="{{{{tc{i}}}}}" style="{{{{to{i}}}}}">' if bound else '<li class="lc-li">'
        if t['availability'] == 'coming_soon' or not t['_page']:
            soon = esc(self.ui('status.coming_soon'))
            return (f'{li}<div class="stamp lc lc-soon-card" aria-label="{esc_attr(self.ui("card.soon_label", name=self.L(t["title"])))}">'
                    f'<div class="stamp-in"><div class="stamp-art">{art}<span class="stamp-badge soonb">{soon}</span></div>'
                    f'<span class="mono lc-tags">{tags}</span><h3 class="lc-t">{title}</h3><p class="lc-p">{summ}</p>'
                    f'<div class="lc-foot"><span class="mono lc-soon">{soon}</span></div></div></div></li>')
        badge = (f'<span class="stamp-badge soonb">{esc(self.ui("status.temporarily_unavailable"))}</span>'
                 if t['availability'] == 'temporarily_unavailable' else '')
        length = [self.tour_view(t, 'duration_range')] if self.known(t, 'durations') else []
        length.append(self.ui('count.stops', n=t['_counts']['stops']))
        return (f'{li}<a class="stamp lc" href="{self.href("tour", t["id"])}"><div class="stamp-in"><div class="stamp-art">{art}{badge}</div>'
                f'<span class="mono lc-tags">{tags}</span><h3 class="lc-t">{title}</h3><p class="lc-p">{summ}</p>'
                f'<div class="lc-foot"><span class="mono lc-len">{esc(self.meta_join(length))}</span>{self.price(t)}</div></div></a></li>')

    def catalogue(self):
        return ''.join(self.lc_card(t, i) for i, t in enumerate(self.cat.listed_tours))

    def city_card(self, d):
        art = self.stamp_art(self.dest_art(d))
        name, country = esc(self.L(d['name'])), esc(self.dest_view(d, 'country'))
        if d['_page']:            # a destination page links its card, with or without tours (Task 03.1)
            parts = [self.ui('count.tours', n=len(d['_available']))] if d['_available'] or not d['_soon'] else []
            if d['_soon']:
                parts.append(self.ui('count.coming', n=len(d['_soon'])))
            return (f'<li class="lc-li"><a class="stamp lc" href="{self.href("destination", d["id"])}"><div class="stamp-in"><div class="stamp-art">{art}</div>'
                    f'<span class="mono lc-tags">{country}</span><h3 class="lc-t">{name}</h3><div class="lc-foot">'
                    f'<span class="mono lc-len">{esc(self.meta_join(parts))}</span><span class="cc-go">{esc(self.ui("city.explore", name=self.L(d["name"])))} '
                    f'<span aria-hidden="true">→</span></span></div></div></a></li>')
        soon = esc(self.ui('status.coming_soon'))
        return (f'<li class="lc-li" id="{d["slug"]}"><div class="stamp lc lc-soon-card" aria-label="{esc_attr(self.ui("card.soon_label", name=self.L(d["name"])))}">'
                f'<div class="stamp-in"><div class="stamp-art">{art}<span class="stamp-badge soonb">{soon}</span></div>'
                f'<span class="mono lc-tags">{country}</span><h3 class="lc-t">{name}</h3><div class="lc-foot"><span class="mono lc-soon">{soon}</span></div></div></div></li>')

    def city_cards(self):
        return ''.join(self.city_card(d) for d in self.cat.destinations if d['publication'] == 'published')

    # ------------------------------------------------------------------------------- destinations v2 (Task 08)
    # Directory and destination pages. States, counts, ordering, related destinations and filtered catalogue links are
    # derived here from the records; CONTENT.md "Destinations" documents the rules. v1 renderers above stay unchanged.
    def dest_state(self, d):
        """available (tours on sale) · soon (upcoming tours only) · paused (only temporarily unavailable tours) ·
        editorial (a published page, no listed tours) · announced (published, no page, no tours: an announced place)"""
        if d['_available']:
            return 'available'
        if d['_soon']:
            return 'soon'
        if d['_paused']:
            return 'paused'
        return 'editorial' if d['_page'] else 'announced'

    def dest_sorted(self, dests):
        """editorial priority (record order) first, then the localized name (case- and accent-insensitive)"""
        import unicodedata
        key = lambda x: unicodedata.normalize('NFD', x).encode('ascii', 'ignore').decode().lower()
        return sorted(dests, key=lambda d: (d.get('order', 10 ** 6), key(self.L(d['name'])), d['id']))

    def dest_list(self):
        return self.dest_sorted([d for d in self.cat.destinations if d['publication'] == 'published'])

    def dest_catalogue_href(self, d, theme=None):
        """the Tours catalogue filtered by this destination (and a theme): the Task 07 URL contract, stable ids"""
        q = f'?city={d["slug"]}' + (f'&theme={theme}' if theme else '')
        return self.cat.static_link('PM-Tours') + q

    def dest_counts(self, d):
        parts = []
        if d['_available']:
            parts.append(self.ui('city.count.available', n=len(d['_available'])))
        if d['_soon']:
            parts.append(self.ui('city.count.soon', n=len(d['_soon'])))
        if d['_paused']:
            parts.append(self.ui('city.count.paused', n=len(d['_paused'])))
        return parts

    def city_card_v2(self, d, i=None):
        """Destination stamp card: country, name, artwork, availability, counts, one action. A destination with a page
        links to it; one without a page but with tours opens the filtered catalogue; otherwise no link."""
        art = self.stamp_art(self.dest_art(d))
        name, country = esc(self.L(d['name'])), esc(self.dest_view(d, 'country'))
        state = self.dest_state(d)
        # the card id is the slug, as before: search results link to PM-Cities#<slug> for destinations without a page
        li = f'<li class="{{{{d{i}}}}}" id="{d["slug"]}">' if i is not None else '<li class="lc-li">'
        badge = {'soon': 'status.coming_soon', 'announced': 'status.coming_soon', 'paused': 'status.temporarily_unavailable'}.get(state)
        badge = f'<span class="stamp-badge soonb">{esc(self.ui(badge))}</span>' if badge else ''
        art_box = f'<div class="stamp-art">{art}{badge}</div>' if art else (f'<div class="dc-noart">{badge}</div>' if badge else '')
        counts = self.dest_counts(d)
        if state == 'editorial':
            counts = [self.ui('city.count.none')]
        lines = ''.join(f'<span class="dc-n dc-{k}">{esc(x)}</span>' for k, x in zip(
            [k for k in ('available', 'soon', 'paused') if d['_' + k]] if state != 'editorial' else ['none'], counts))
        lines = f'<div class="dc-lines">{lines}</div>' if lines else ''
        head = f'<span class="mono lc-tags">{country}</span><h3 class="lc-t">{name}</h3>'
        if d['_page'] or d['_tours']:
            href = self.href('destination', d['id']) if d['_page'] else self.dest_catalogue_href(d)
            go = self.ui('city.explore', name=self.L(d['name'])) if d['_page'] else self.ui('city.browse', name=self.L(d['name']))
            return (f'{li}<a class="stamp lc dc-card dc-{state}" href="{href}"><div class="stamp-in">{art_box}{head}{lines}'
                    f'<div class="lc-foot"><span class="cc-go">{esc(go)} <span aria-hidden="true">→</span></span></div></div></a></li>')
        soon = esc(self.ui('status.coming_soon'))
        return (f'{li}<div class="stamp lc lc-soon-card dc-card dc-{state}" role="group" aria-label="{esc_attr(self.ui("card.soon_label", name=self.L(d["name"])))}">'
                f'<div class="stamp-in">{art_box}{head}<div class="lc-foot"><span class="mono lc-soon">{soon}</span></div></div></div></li>')

    def dest_grouped(self):
        """Group by country only when it helps: several countries and at least one with several destinations."""
        ds = self.dest_list()
        by = {}
        for d in ds:
            by.setdefault(d['country'], []).append(d)
        return len(by) > 1 and any(len(v) > 1 for v in by.values()), by, ds

    def city_directory(self):
        grouped, by, ds = self.dest_grouped()
        idx = {d['id']: i for i, d in enumerate(ds)}
        if not grouped:
            return '<ul class="lc-grid cities-grid dir-grid">' + ''.join(self.city_card_v2(d, idx[d['id']]) for d in ds) + '</ul>'
        out = []
        for gi, (cid, items) in enumerate(by.items()):       # countries in the order of their first destination
            c = self.cat.get('country', cid)
            out.append(f'<section class="dir-group" hidden="{{{{gh{gi}}}}}" aria-labelledby="dir-c-{cid}"><h2 id="dir-c-{cid}" class="dir-ch">'
                       f'<span>{esc(self.L(c["name"]))}</span><span class="dir-cn">{{{{gn{gi}}}}}</span></h2>'
                       f'<ul class="lc-grid cities-grid dir-grid">' + ''.join(self.city_card_v2(d, idx[d['id']]) for d in items) + '</ul></section>')
        return ''.join(out)

    def js_destinations(self):
        grouped, by, ds = self.dest_grouped()
        names = lambda rec: ' '.join(sorted({v for v in (rec.get('name') or {}).values() if isinstance(v, str)}))
        rows = []
        for i, d in enumerate(ds):
            c = self.cat.get('country', d['country'])
            text = ' '.join(x for x in [names(d), d.get('local_name') or '', names(c), c.get('code') or '', d.get('code') or '',
                                         ' '.join(v for v in (d.get('search_keywords') or {}).values() if isinstance(v, str))] if x)
            rows.append({'i': i, 'id': d['id'], 'slug': d['slug'], 'state': self.dest_state(d), 'country': d['country'],
                         'g': list(by).index(d['country']) if grouped else -1, 'text': text})
        states = {r['state'] for r in rows}
        # availability choices (CONTENT.md 18.1): each shown only when destinations of that kind exist and the directory
        # holds more than one kind; a choice named in the address is shown while it is selected, even when hidden
        kinds = [('available', 'dir.filter.available', bool(states & {'available'})),
                 ('coming-soon', 'dir.filter.soon', bool(states & {'soon', 'announced'})),
                 ('unavailable', 'dir.filter.unavailable', bool(states & {'paused'}))]
        useful = sum(1 for _, _, on in kinds if on) >= 2
        avail = [{'id': '', 'label': self.ui('dir.filter.all'), 'show': useful}] + [
            {'id': k, 'label': self.ui(lbl), 'show': useful and on} for k, lbl, on in kinds]
        labels = {k.replace('.', '_').replace('-', '_'): self.forms('dir.' + k) if k == 'count' else self.ui('dir.' + k) for k in (
            ('count',) if self.l10n2() else ('count.one', 'count.other')) + (
            'none_q', 'none_filter', 'none_both', 'none_av.available', 'none_av.coming-soon', 'none_av.unavailable',
            'reset', 'reset_all', 'reset_filters', 'filter.label')}
        labels['placeholder'] = self.ui('dir.search.placeholder')
        data = {'dests': rows, 'groups': len(by) if grouped else 0, 'avail': avail, 'labels': labels}
        return f'const HG_DESTDATA = {js(data)};'

    # destination page ----------------------------------------------------------------------------------------
    def dest_status_line(self, d):
        parts = [self.dest_view(d, 'country')] + self.dest_counts(d)
        if self.dest_state(d) == 'editorial':
            parts.append(self.ui('city.count.none'))
        if self.dest_state(d) == 'announced':
            parts.append(self.ui('status.coming_soon'))
        return ' · '.join(parts)

    def dest_discover(self, d):
        """the destination's own editorial content, for the secondary hero action (none: no action)"""
        page = d.get('page') or {}
        if page.get('local'):
            return '#local'
        if self.dest_story_list(d):
            return '#stories'
        return None

    def dest_hero_ctas(self, d):
        """Task 08.1: one primary action to the local tours, an optional secondary one to the destination's own content;
        the filtered catalogue link sits with the tour listing"""
        name, st = self.L(d['name']), self.dest_state(d)
        disc = self.dest_discover(d)
        second = f'<a class="btn btn-line" href="{disc}">{esc(self.ui("dest.cta.discover", name=name))}</a>' if disc else ''
        if st == 'available':
            return f'<a class="btn btn-red" href="#tours">{esc(self.ui("dest.cta.explore_short"))}</a>{second}'
        if st == 'soon':
            return f'<a class="btn btn-red" href="#tours">{esc(self.ui("dest.cta.upcoming"))}</a>{second}'
        if st == 'paused':
            return f'<a class="btn btn-line" href="#tours">{esc(self.ui("dest.cta.paused"))}</a>{second}'
        return second or f'<a class="btn btn-line" href="{self.cat.static_link("PM-Cities")}">{esc(self.ui("dest.cta.destinations"))}</a>'

    AV_PARAM = {'available': 'available', 'paused': 'unavailable', 'soon': 'coming-soon'}     # Task 07 URL values

    def dest_tour_sections(self, d):
        """Available now → temporarily unavailable → coming soon. One available tour: the stronger tour card; several: the
        catalogue card grid. At most site.json destination.tours_max cards per group; a longer group links to the
        catalogue filtered by destination and that availability. Below the groups: the catalogue for the destination,
        and, when page.plan_tour names one of its tours, one pointer to that tour's route and practical information
        (the facts themselves stay on the tour page)."""
        cap = int((self.cat.site.get('destination') or {}).get('tours_max', 6))
        name = self.L(d['name'])
        out = []
        for key, head, items in (('available', 'filter.available_now', d['_available']), ('paused', 'status.temporarily_unavailable', d['_paused']),
                                 ('soon', 'status.coming_soon', d['_soon'])):
            if not items:
                continue
            shown = items[:cap]
            if key == 'available' and len(items) == 1 and items[0]['_page']:
                body = self.tour_cards(shown, 'destination')
            else:
                body = '<ul class="lc-grid cx-grid dt-grid">' + ''.join(self.lc_card_v2(t, 0, bound=False) for t in shown) + '</ul>'
            more = ''
            if len(items) > len(shown):
                more = (f'<p class="dt-more"><a class="btn btn-line" href="{esc_attr(self.dest_catalogue_href(d) + "&availability=" + self.AV_PARAM[key])}">'
                        f'{esc(self.ui("dest.more." + key, n=len(items), name=name))}</a></p>')
            out.append(f'<div class="dt-sec dt-{key}"><h3 class="cx-sec-h"><span>{esc(self.ui(head))}</span><span class="cx-sec-n">{len(items)}</span></h3>{body}{more}</div>')
        foot = f'<a class="btn btn-line" href="{self.dest_catalogue_href(d)}">{esc(self.ui("dest.cta.browse_all", name=name))}</a>'
        t = self.dest_plan_tour(d)
        if t:
            foot += (f'<a class="dt-practical" href="{self.href("tour", t["id"], "#route")}">'
                     f'{esc(self.ui("dest.practical", tour=self.L(t["title"])))}</a>')
        return ''.join(out) + f'<div class="dt-foot">{foot}</div>'

    def dest_theme_list(self, d):
        """Themes of the destination's listed tours (each tour counted once per theme: the count is what the filtered
        catalogue link shows); empty unless the destination has at least destination.themes_min_tours tours available
        now and its tours span two themes."""
        cfg = self.cat.site.get('destination') or {}
        ts = d['_tours']
        if len(d['_available']) < int(cfg.get('themes_min_tours', 3)):
            return []
        out = []
        for th in self.cat.themes:
            n = len({t['id'] for t in ts if th['id'] in t['themes']})
            if n:
                out.append((th, n))
        return out if len(out) >= 2 else []

    def dest_themes(self, d):
        return '<ul class="cx-themes-l">' + ''.join(
            f'<li><a class="cx-theme" href="{esc_attr(self.dest_catalogue_href(d, th["id"]))}" aria-label="{esc_attr(self.L(th["name"]) + ", " + self.ui("count.tours", n=n))}">'
            f'<span class="cx-theme-l">{esc(self.L(th["name"]))}</span><span class="cx-theme-n">{n}</span></a></li>' for th, n in self.dest_theme_list(d)) + '</ul>'

    def dest_story_list(self, d):
        """the page's editorial selection when it has one; otherwise published stories of this destination (at most 6)"""
        page = d.get('page') or {}
        if page.get('stories'):
            return [self.cat.get('story', s) for s in page['stories']]
        cap = int((self.cat.site.get('destination') or {}).get('stories_max', 6))
        return [s for s in self.cat.stories if s.get('destination') == d['id'] and s.get('publication', 'published') == 'published'
                and self.story_shown_here(s)][:cap]

    def tip_source(self, x):
        """Task 10.1: a practical detail that changes (opening hours) names where to check it and when we last did."""
        src = x.get('source')
        if not src:
            return ''
        if 'date_pattern' in self.L_cfg():             # Task 11: month names and order come from locales.json
            return (f'<p class="tip-src mono">{esc(self.ui("tip.checked", date=self.f.date(src["checked"], self.loc)))} · '
                    f'<a href="{esc_attr(src["url"])}" rel="noopener">{esc(self.L(src["label"]))}</a></p>')
        from datetime import date as _d
        d = _d.fromisoformat(src['checked'])
        months = {'en': 'January February March April May June July August September October November December',
                  'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'}
        m = months.get(self.loc, months['en']).split()[d.month - 1]
        when = f'{d.day}. {m} {d.year}' if self.loc == 'de' else f'{d.day} {m} {d.year}'
        return (f'<p class="tip-src mono">{esc(self.ui("tip.checked", date=when))} · '
                f'<a href="{esc_attr(src["url"])}" rel="noopener">{esc(self.L(src["label"]))}</a></p>')

    def story_label(self, s):
        """Task 10.1: the name a story shows inside a tour route. Public stories: their title. A private story shows its
        title only when the record explicitly permits it as a public label (label_public: true); otherwise a neutral label."""
        if s.get('visibility') == 'private' and s.get('label_public') is not True:
            return self.ui('story.label.private')
        return self.L(s['title'])

    def story_shown_here(self, s):
        """Task 10: private narration never appears; a story written in some languages only appears in those."""
        return s.get('visibility', 'excerpt') != 'private' and (not s.get('locales') or self.loc in s['locales'])

    def dest_plan_tour(self, d):
        t = self.cat.get('tour', (d.get('page') or {}).get('plan_tour')) if (d.get('page') or {}).get('plan_tour') else None
        return t if t and t.get('_page') and t['destination'] == d['id'] else None

    def dest_related(self, d):
        """page.related (explicit, in its order) first, then destinations in the same country, then destinations with tours
        available now; each group in directory order; never the current one, never twice, published only, at most
        site.json destination.related_max (3). No proximity is claimed."""
        cap = int((self.cat.site.get('destination') or {}).get('related_max', 3))
        pub = [x for x in self.dest_list() if x['id'] != d['id']]
        by = {x['id']: x for x in pub}
        explicit = [by[r] for r in ((d.get('page') or {}).get('related') or []) if r in by]
        same = [x for x in pub if x['country'] == d['country']]
        avail = [x for x in pub if x['_available']]
        out, seen = [], set()
        for x in explicit + same + avail:
            if x['id'] not in seen:
                seen.add(x['id']); out.append(x)
        return out[:cap]

    def dest_final(self, d):
        name, st = self.L(d['name']), self.dest_state(d)
        app = f'<a class="btn btn-line" href="{self.cat.static_link("PM-GetApp")}">{esc(self.ui("dest.final.app"))}</a>'
        dirs = f'<a class="btn btn-line" href="{self.cat.static_link("PM-Cities")}">{esc(self.ui("dest.cta.destinations"))}</a>'
        if st == 'available':
            btns = f'<a class="btn btn-red" href="{self.dest_catalogue_href(d)}">{esc(self.ui("dest.cta.browse_all", name=name))}</a>{app}'
        elif st in ('soon', 'paused'):
            btns = f'<a class="btn btn-red" href="{self.cat.static_link("PM-Tours")}?availability=available">{esc(self.ui("dest.final.available_elsewhere"))}</a>{dirs}'
        else:
            btns = dirs
        return (f'<h2 id="final-h" class="serif d2">{esc(self.ui("dest.final.h." + st, name=name))}</h2>'
                f'<p class="lead">{esc(self.ui("dest.final.lead." + st, name=name))}</p><div class="btn-row">{btns}</div>')

    def dest_meta(self, d, part):
        st = self.dest_state(d)
        key = 'available' if st == 'available' else st
        return self.ui(f'seo.dest.{part}.{key}', name=self.L(d['name']), country=self.dest_view(d, 'country'))

    def story_link(self, s):
        """A story links to the route anchor of the first tour that tells it and can be walked today (none: no link).
        Task 10.1: never to a coming-soon or paused tour."""
        walk = [x for x in s['_tours'] if x[0].get('availability') == 'available']
        if not walk:
            return None
        t, a, b = walk[0]
        return self.href('tour', t['id'], f'#story-{a:02d}-{b:02d}')

    def story_card(self, s):
        icon = media(self.cat, 'icons/story.svg')
        title = esc(self.L(s['title']))
        tag = esc(self.L(self.cat.get('destination', s['destination'])['name']))
        if s.get('availability') == 'coming_soon':
            return (f'<li><div class="stamp pmc pmc-later"><div class="stamp-in">{icon}<span class="pmc-txt"><span class="hand pmc-t">{title}</span>'
                    f'<span class="pmc-tags"><span class="pmc-tag">{tag}</span><span class="pmc-soon">{esc(self.ui("status.coming_soon"))}</span></span></span></div></div></li>')
        link = self.story_link(s)
        inner = f'<div class="stamp-in">{icon}<span class="pmc-txt"><span class="hand pmc-t">{title}</span><span class="pmc-tag">{tag}</span></span></div>'
        if link:
            return f'<li><a class="stamp pmc" href="{link}">{inner}</a></li>'
        return f'<li><div class="stamp pmc pmc-later">{inner}</div></li>'

    def story_cards(self, stories):
        return ''.join(self.story_card(s) for s in stories if self.story_shown_here(s))

    def faq_tagged(self, items, start):
        out = []
        for i, q in enumerate(items):
            sc = q.get('scope') or {}
            tag = ''
            if sc.get('type') in ('tour', 'destination'):
                rec = self.cat.get(sc['type'], sc['id'])
                name = self.L(rec['title'] if sc['type'] == 'tour' else rec['name'])
                if rec.get('_page'):
                    name = f'<a href="{self.href(sc["type"], rec["id"])}">{esc(name)}</a>'
                else:
                    name = esc(name)
                tag = f'<span class="faq-scope mono">{esc(self.ui("faq.scope." + sc["type"]))} {name}</span>'
            out.append(f'<details><summary><span class="qn">{self.faq_no(start + i)}</span><span class="qt">{esc(self.fill(self.L(q["q"])))}</span>'
                       f'<span class="pm-i" aria-hidden="true"></span></summary>{tag}<p>{esc(self.fill(self.L(q["a"])))}</p></details>')
        return ''.join(out)

    def faq(self, items, start=1, open_first=True):
        out = []
        for i, q in enumerate(items):
            o = ' open' if open_first and i == 0 else ''
            out.append(f'<details{o}><summary><span class="qn">{self.faq_no(start + i)}</span><span class="qt">{esc(self.fill(self.L(q["q"])))}</span>'
                       f'<span class="pm-i" aria-hidden="true"></span></summary><p>{esc(self.fill(self.L(q["a"])))}</p></details>')
        return ''.join(out)

    def faqs_for(self, kind, rid):
        return [q for q in self.cat.faqs if q['scope'].get('type') == kind and q['scope'].get('id') == rid
                and q.get('publication', 'published') == 'published' and q.get('on_tour_page', True)]

    # ---------------------------------------------------------------------------------------------- route
    def route(self, t):
        n = t['_counts']['stops']
        free = t['preview'].get('stops', 0) if self.has_preview(t) else 0
        detours = {}
        for b in t['route'].get('branches') or []:     # optional detours are listed after the stop where they leave
            if b['kind'] == 'detour':
                detours.setdefault(b['leaves'], []).append(b)
        split = (n + 1) // 2
        cols, cur, pos = [[], []], 0, 0
        entries = t['route']['entries']
        if t['route']['type'] == 'circular' and len(entries) > 1 and entries[-1].get('stop') == entries[0].get('stop'):
            entries = entries[:-1]
        prev_stop = False
        for e in entries:
            if 'stop' in e and e.get('role', 'core') == 'micro':
                continue                                # micro-stops are app data, not numbered website stops
            if 'stop' in e:
                if prev_stop and pos != split:
                    cols[cur].append('<li class="rt-gap" aria-hidden="true"></li>')
                pos += 1
                if pos == split + 1:
                    cur = 1
                s = self.cat.get('stop', e['stop'])
                tag = f'<span class="rt-free">{esc(self.ui("route.free"))}</span>' if pos <= free else ''
                cols[cur].append(f'<li class="rt-stop" id="stop-{pos:02d}"><span class="rt-n">{pos:02d}</span>'
                                 f'<span class="rt-name">{esc(self.L(s["name"]))}</span>{tag}</li>')
                prev_stop = True
                for b in detours.get(e.get('id'), []):
                    cols[cur].append(f'<li class="rt-story"><span class="sr">{esc(self.ui("route.detour_sr"))}</span>'
                                     f'<span class="hand">{esc(self.L(b["title"]))}</span></li>')
                    prev_stop = False
            elif 'story' in e:
                s = self.cat.get('story', e['story'])
                cols[cur].append(f'<li class="rt-story" id="story-{pos:02d}-{pos + 1:02d}"><span class="sr">{esc(self.ui("route.story_sr"))}</span>'
                                 f'<span class="hand">{esc(self.story_label(s))}</span></li>')
                prev_stop = False
        out = f'<ol class="rt-col" start="1">{"".join(cols[0])}</ol>'
        if cols[1]:
            out += f'<ol class="rt-col" start="{split + 1}">{"".join(cols[1])}</ol>'
        return f'<div class="rt">{out}</div>'

    def route_heading(self, t):
        n, k = t['_counts']['stops'], len(t['_stories'])
        key = 'route.heading.none' if k == 0 else ('route.heading.all' if k >= n - 1 else 'route.heading.most')
        return self.ui(key, n=n)

    def included(self, t):
        items = []
        for fo in t.get('features', []):
            fid = fo['id']
            feat = self.cat.get('feature', fid)
            need = feat.get('requires')
            if not self.shown(fo) or feat.get('included') is False:
                continue
            if need == 'confirmed_detours' and not (self.shown(t.get('detours')) and t['_counts']['detours']):
                continue
            if need == 'durations' and not self.known(t, 'durations'):
                continue
            icon = media(self.cat, feat['icon'])
            if fid == 'stops-stories':
                title = self.ui('feature.stops_stories.title', stops=self.ui('count.stops', n=t['_counts']['stops']),
                                stories=self.ui('count.stories', n=len(t['_stories'])))
            elif fid == 'detours':
                title = self.ui('count.detours', n=t['_counts']['detours'])
            else:
                title = self.ui(f'feature.{fid}.title')
            text = self.tour_view(t, 'duration_modes') if fid == 'pace' else self.ui(f'feature.{fid}.text')
            items.append(f'<li>{icon}<h3>{esc(title)}</h3><p>{esc(text)}</p></li>')
        return '<ul class="inc">' + ''.join(items) + '</ul>'

    # -------------------------------------------------------------------------------------------- filters
    def filter_model(self):
        """Filter options, counts and the per-tour TOUR_F rows, all from the listed tour records."""
        cat, f = self.cat, self.f
        tours = cat.listed_tours
        buckets, prices = cat.site['duration_buckets'], cat.site['price_filters']

        def balanced(t):
            if not self.known(t, 'durations'):
                return None
            modes = {m['id']: m.get('experience_minutes') or t['durations']['experience_minutes'] for m in t['durations']['modes']}
            return modes.get('balanced', list(modes.values())[len(modes) // 2])

        def in_bucket(m, b):
            return m is not None and b.get('min', 0) <= m <= b.get('max', 10 ** 6)

        rows = []
        for t in tours:
            com = t['commercial']
            pr = []
            if self.has_preview(t):
                pr.append('free')
            for p in prices:
                if p['id'] != 'free' and com.get('price_status') == 'announced' and com['currency'] == p['currency'] \
                        and com['price']['amount_minor'] < p['below_minor']:
                    pr.append(p['id'])
            rows.append({'name': self.L(t['title']), 'live': t['availability'] == 'available',
                         'ct': [t['_dest']['country']], 'ci': [t['destination']], 'th': list(t['themes']),
                         'av': ['now' if t['availability'] == 'available' else 'soon' if t['availability'] == 'coming_soon' else 'paused'],
                         'du': [b['id'] for b in buckets if in_bucket(balanced(t), b)], 'pr': pr,
                         'la': list(t['narration']['languages']) if self.shown(t['narration']) else []})
        groups = {}

        def count(g, v):
            a = sum(1 for r in rows if v in r[g] and r['live'])
            s = sum(1 for r in rows if v in r[g] and not r['live'] and 'soon' in r['av'])
            return a, s

        opts = {}
        countries = [c for c in cat.countries if c['_destinations']]
        opts['ct'] = [(c['id'], self.L(c['name']), any(r['ct'] == [c['id']] for r in rows)) for c in countries]
        opts['ci'] = [(d['id'], self.L(d['name']), any(r['ci'] == [d['id']] for r in rows)) for d in cat.destinations if d['publication'] == 'published']
        used = {th for r in rows for th in r['th']}
        opts['th'] = [(th['id'], self.L(th['name']), True) for th in cat.themes if th['id'] in used]
        opts['av'] = [('now', self.ui('filter.available_now'), True), ('soon', self.ui('status.coming_soon'), True)]
        any_mode = lambda b: any(in_bucket(m.get('experience_minutes') or t['durations']['experience_minutes'], b) for t in tours if self.known(t, 'durations') for m in t['durations']['modes'])
        opts['du'] = [(b['id'], self.ui(b['label']), any_mode(b)) for b in buckets]
        pr_opts = []
        for p in prices:
            if p['id'] == 'free':
                ns = {t['preview']['stops'] for t in tours if self.has_preview(t)}
                label = self.ui('preview.first_stops', n=ns.pop()) if len(ns) == 1 else self.ui('filter.free_preview')
            else:
                label = self.ui(p['label'], amount=f.money(p['below_minor'], p['currency'], self.loc, trim=True))
            pr_opts.append((p['id'], label, None))
        opts['pr'] = pr_opts
        langs = [l for l in cat.languages if any(l in r['la'] for r in rows)]
        opts['la'] = [(l, f.language(l, self.loc), True) for l in langs]
        for g, lst in opts.items():
            out = []
            for v, label, enabled in lst:
                a, s = count(g, v)
                if enabled is None:
                    enabled = a + s > 0
                out.append({'v': v, 'label': label, 'enabled': enabled, 'a': a, 's': s})
            groups[g] = out
        return rows, groups

    @staticmethod
    def key(g, v):
        return g + '_' + re.sub(r'[^a-z0-9]', '_', v)

    def filter_options(self, group):
        _, groups = self.filter_model()
        out = []
        for o in groups[group]:
            k = self.key(group, o['v'])
            label = esc(o['label'])
            if o['enabled'] and group == 'av':   # availability options count every tour they match
                out.append(f'<li><button type="button" role="checkbox" class="fo" aria-checked="{{{{c_{k}}}}}" onClick="{{{{t_{k}}}}}">'
                           f'<span class="fo-box" aria-hidden="true"></span><span class="fo-l">{label}</span><span class="fo-n">{o["a"] + o["s"]}</span></button></li>')
            elif o['enabled']:
                soon = f'<span class="fo-s"><b>{o["s"]}</b><span>{esc(self.ui("status.coming_soon"))}</span></span>' if o['s'] and group not in ('av',) else ''
                out.append(f'<li><button type="button" role="checkbox" class="fo" aria-checked="{{{{c_{k}}}}}" onClick="{{{{t_{k}}}}}">'
                           f'<span class="fo-box" aria-hidden="true"></span><span class="fo-l">{label}</span><span class="fo-n">{o["a"]}</span>{soon}</button></li>')
            elif group in ('ct', 'ci'):
                out.append(f'<li><span class="fo is-soon" aria-disabled="true"><span class="fo-box" aria-hidden="true"></span><span class="fo-l">{label}</span>'
                           f'<span class="pmc-soon">{esc(self.ui("status.coming_soon"))}</span></span></li>')
            else:
                out.append(f'<li><span class="fo is-zero" aria-disabled="true"><span class="fo-box" aria-hidden="true"></span><span class="fo-l">{label}</span>'
                           f'<span class="fo-n">{o["a"]}</span></span></li>')
        return ''.join(out)

    def js_filters(self):
        rows, groups = self.filter_model()
        fg = {g: [o['v'] for o in lst if o['enabled']] for g, lst in groups.items()}
        for r in rows:
            for g in fg:
                r[g] = [v for v in r[g] if v in fg[g]]
        keys = {g: {v: self.key(g, v) for v in vs} for g, vs in fg.items()}
        return f'const TOUR_F = {js(rows)};\nconst F_GROUPS = {js(fg)};\nconst F_KEYS = {js(keys)};'

    # ------------------------------------------------------------------------------------ catalogue v2 (Task 07)
    # One data set for the Tours page: every listed tour (published; available, coming soon or temporarily unavailable)
    # with the fields the catalogue filters, sorts and searches on, plus the option lists. All matching, counting and
    # sorting happens in components/catalogue/catalogue.js (one engine for results, facet counts and search).
    # CONTENT.md "Catalogue" documents the contract.
    def cat_cfg(self):
        return self.cat.site.get('catalogue') or {}

    def cat_buckets(self):
        return [b for b in self.cat.site['duration_buckets']]

    def cat_bands(self, cur):
        """price bands of one currency from site.json catalogue.price_bands (thresholds in minor units, ascending)"""
        th = (self.cat_cfg().get('price_bands') or {}).get(cur) or []
        f, loc, digits = self.f, self.loc, self.f.currencies[cur]['minor_digits']
        major = lambda m: (str(m // 10 ** digits) if m % 10 ** digits == 0 else str(m / 10 ** digits).replace('.', '_'))
        money = lambda m: f.money(m, cur, loc, trim=True)
        out, lo = [], 0
        for i, hi in enumerate(th):
            if i == 0:
                out.append({'id': f'{cur.lower()}-lt{major(hi)}', 'lo': 0, 'hi': hi, 'label': self.ui('filter.price.under', amount=money(hi))})
            else:
                out.append({'id': f'{cur.lower()}-{major(lo)}-{major(hi)}', 'lo': lo, 'hi': hi,     # both ends exact: €10.00 – €19.99
                            'label': self.ui('filter.price.between', a=f.money(lo, cur, loc), b=f.money(hi - 1, cur, loc))})
            lo = hi
        if th:
            out.append({'id': f'{cur.lower()}-gte{major(lo)}', 'lo': lo, 'hi': None, 'label': self.ui('filter.price.from', amount=money(lo))})
        return out

    def cat_tours(self):
        return [t for t in self.cat.listed_tours if t['_dest']['publication'] == 'published']

    def cat_row(self, t, i):
        L, cat = self.L, self.cat
        names = lambda rec, key='name': ' '.join(sorted({v for v in (rec.get(key) or {}).values() if isinstance(v, str)}))
        d, c = t['_dest'], cat.get('country', t['_dest']['country'])
        com = t['commercial']
        if com.get('price_status') == 'announced' and com.get('free'):
            price = {'k': 'free', 'cur': com.get('currency'), 'minor': 0}
        elif com.get('price_status') == 'announced':
            price = {'k': 'announced', 'cur': com['currency'], 'minor': com['price']['amount_minor']}
        else:
            price = {'k': 'unannounced'}
        text = ' '.join(x for x in [
            L(t['title']), L(t['subtitle']) if t.get('subtitle') else '', L(t['summary']), L(t['description']) if t.get('description') else '',
            names(d), d.get('local_name') or '', names(c), ' '.join(names(cat.get('theme', th)) for th in t['themes']),
            L(t['search_keywords']) if t.get('search_keywords') else '', L(d['search_keywords']) if d.get('search_keywords') else ''] if x)
        return {'id': t['id'], 'slug': t['slug'], 'i': i, 'av': t['availability'], 'ord': i, 'title': L(t['title']),
                'country': d['country'], 'city': d['slug'], 'themes': list(t['themes']),
                'modes': [[m['id'], m.get('experience_minutes') or t['durations']['experience_minutes']] for m in t['durations']['modes']] if self.known(t, 'durations') else [],
                'langs': list(t['narration']['languages']) if self.shown(t['narration']) else [],
                'price': price, 'preview': bool(self.has_preview(t)), 'page': bool(t['_page']), 'text': text}

    def js_catalogue(self):
        cat, f, loc = self.cat, self.f, self.loc
        tours = self.cat_tours()
        rows = [self.cat_row(t, i) for i, t in enumerate(tours)]
        used = lambda key: {v for r in rows for v in (r[key] if isinstance(r[key], list) else [r[key]])}
        fam = {}
        fam['country'] = [{'id': c['id'], 'label': self.L(c['name'])} for c in cat.countries if c['id'] in used('country')]
        fam['city'] = [{'id': d['slug'], 'label': self.L(d['name']), 'country': d['country']} for d in cat.destinations
                       if d['publication'] == 'published' and d['slug'] in used('city')]
        fam['theme'] = [{'id': th['id'], 'label': self.L(th['name'])} for th in cat.themes if th['id'] in used('themes')]
        fam['duration'] = [{'id': b.get('slug', b['id']), 'label': self.ui(b['label']), 'min': b.get('min', 0), 'max': b.get('max')} for b in self.cat_buckets()]
        fam['language'] = [{'id': l, 'label': f.language(l, loc)} for l in cat.languages if l in used('langs')]
        kinds = {r['price']['k'] for r in rows}
        fam['price'] = ([{'id': 'free', 'label': self.ui('filter.price.free'), 'kind': 'free'}] if 'free' in kinds else []) + \
                       ([{'id': 'preview', 'label': self.ui('filter.price.preview'), 'kind': 'preview'}] if any(r['preview'] and r['price']['k'] == 'announced' for r in rows) else []) + \
                       ([{'id': 'unannounced', 'label': self.ui('filter.price.unannounced'), 'kind': 'unannounced'}] if 'unannounced' in kinds else [])
        fam['availability'] = [{'id': 'available', 'label': self.ui('filter.available_now')},
                               {'id': 'coming-soon', 'label': self.ui('status.coming_soon')},
                               {'id': 'unavailable', 'label': self.ui('status.temporarily_unavailable')}]
        currencies = sorted({r['price']['cur'] for r in rows if r['price']['k'] == 'announced'}, key=lambda c: list(cat.currencies).index(c) if c in cat.currencies else 99)
        cur = {c: {'label': c if f.currencies[c]['symbol'] == c else self.ui('filter.currency.option', code=c, symbol=f.currencies[c]['symbol']),
                   'digits': f.currencies[c]['minor_digits'],
                   'bands': self.cat_bands(c)} for c in currencies}
        mode_names = {m: self.ui('mode.' + m) for m in sorted({m for r in rows for m, _ in r['modes']}) if 'mode.' + m in cat.ui}
        for t in self.cat_tours():         # Task 09: a mode with its own name (not short / balanced / full)
            for m in ((t.get('durations') or {}).get('modes') or []) if self.known(t, 'durations') else []:
                if m.get('label'):
                    mode_names.setdefault(m['id'], self.tp_mode_name(m))
        v2 = self.l10n2()       # Task 11: one plural text per count (older sources: separate .one / .other strings)
        labels = {k: self.forms('cat.' + k) if k in ('results', 'apply') else self.ui('cat.' + k) for k in (
            ('results',) if v2 else ('results.one', 'results.other')) + (
            'available', 'soon', 'paused', 'none', 'search_for', 'chip.remove', 'chip.search', 'chip.sort',
            'clear_all', 'clear_family', 'empty.catalogue', 'empty.search', 'empty.filters', 'invalid', 'conflict',
            'remove', 'more', 'match', 'match.join', 'sort.needs_currency') + (('apply',) if v2 else ('apply.one', 'apply.other')) + ('apply.none', 'summary.only_soon',
            'active', 'cancel', 'sort.cur_first', 'or_hint', 'cur_any', 'themes_label', 'clear_search', 'clear_filters', 'dismiss', 'clear_family_aria', 'cur_hint')}
        fams = {k: self.ui('cat.fam.' + k) for k in ('country', 'city', 'theme', 'duration', 'language', 'price', 'availability', 'currency')}
        sorts = {k: self.ui('cat.sort.' + k) for k in ('rec', 'price-asc', 'price-desc', 'short', 'long')}
        data = {'tours': rows, 'fam': fam, 'cur': cur, 'modes': mode_names, 'labels': labels, 'fams': fams, 'sorts': sorts,
                'minutes': {str(m): f.minutes(m, loc) for m in sorted({x for r in rows for _, x in r['modes']})},
                'page': int(self.cat_cfg().get('page_size', 12)), 'soonPage': int(self.cat_cfg().get('soon_page_size', 6)),
                'pausedPage': int(self.cat_cfg().get('paused_page_size', 6)),
                'tours_href': cat.static_link('PM-Tours'), 'cities_href': cat.static_link('PM-Cities')}
        return f'const HG_CATDATA = {js(data)};'

    def lc_card_v2(self, t, i, bound=True):
        """Catalogue stamp card (Task 07): destination · themes, title, summary, duration, languages, availability, price,
        free preview; the whole stamp is one link (no nested controls). Coming soon: no link, no price, no invented facts."""
        L = self.L
        tags = esc(self.ui('card.tags', destination=self.tour_view(t, 'destination'), themes=self.tour_view(t, 'themes')))
        art = self.stamp_art(self.art(t))
        title, summ = esc(L(t['title'])), esc(L(t['summary']))
        li = (f'<li class="{{{{c{i}}}}}" style="{{{{o{i}}}}}" id="tour-{t["slug"]}">' if bound else '<li class="lc-li">')
        meta = []
        if self.known(t, 'durations'):
            meta.append(self.tour_view(t, 'duration_range'))
        if t['_page'] and t['_counts'].get('stops'):
            meta.append(self.ui('count.stops', n=t['_counts']['stops']))
        lines = f'<span class="mono lc-len">{esc(self.meta_join(meta))}</span>' if meta else ''
        if self.shown(t['narration']):
            lines += f'<span class="cx-lang">{esc(self.ui("cat.card.audio", langs=self.tour_view(t, "languages")))}</span>'
        match = f'<span class="cx-match">{{{{m{i}}}}}</span>' if bound else ''
        if t['availability'] == 'coming_soon' or not t['_page']:
            soon = esc(self.ui('status.coming_soon'))
            return (f'{li}<div class="stamp lc cx-card lc-soon-card" role="group"{' tabindex="-1"' if bound else ''} aria-label="{esc_attr(self.ui("card.soon_label", name=L(t["title"])))}">'
                    f'<div class="stamp-in"><div class="stamp-art">{art}<span class="stamp-badge soonb">{soon}</span></div>'
                    f'<span class="mono lc-tags">{tags}</span><h3 class="lc-t">{title}</h3><p class="lc-p">{summ}</p>'
                    f'<div class="cx-lines">{lines}{match}</div>'
                    f'<div class="lc-foot"><span class="mono lc-soon">{soon}</span></div></div></div></li>')
        paused = t['availability'] == 'temporarily_unavailable'
        badge = f'<span class="stamp-badge soonb">{esc(self.ui("status.temporarily_unavailable"))}</span>' if paused else ''
        if self.has_preview(t) and not paused:
            lines += f'<span class="cx-prev">{esc(self.tour_view(t, "preview"))}</span>'
        # temporarily unavailable: the page stays (and its price, for reference); the card says why nothing can be bought
        go = (f'<span class="mono lc-soon">{esc(self.ui("status.temporarily_unavailable"))}</span>' if paused else
              f'<span class="cx-go">{esc(self.ui("cat.card.view"))}<span aria-hidden="true"> →</span></span>')
        return (f'{li}<a class="stamp lc cx-card" href="{self.href("tour", t["id"])}"><div class="stamp-in"><div class="stamp-art">{art}{badge}</div>'
                f'<span class="mono lc-tags">{tags}</span><h3 class="lc-t">{title}</h3><p class="lc-p">{summ}</p>'
                f'<div class="cx-lines">{lines}{match}</div>'
                f'<div class="lc-foot">{self.price(t)}{go}</div></div></a></li>')

    def catalogue_v2(self, section):
        want = {'available': ('available',), 'paused': ('temporarily_unavailable',), 'soon': ('coming_soon',)}[section]
        return ''.join(self.lc_card_v2(t, i) for i, t in enumerate(self.cat_tours())
                       if t['availability'] in want and (t['_page'] or t['availability'] == 'coming_soon'))

    def cat_has(self, section):
        want = {'available': 'available', 'paused': 'temporarily_unavailable', 'soon': 'coming_soon'}[section]
        return any(t['availability'] == want for t in self.cat_tours())

    # --------------------------------------------------------------------------------------------- search
    def search_index(self):
        f, items = self.f, []
        for t in self.cat.listed_tours:
            if not t['_page']:
                continue
            parts = [self.ui('search.kind.tour'), self.tour_view(t, 'destination')]
            if self.known(t, 'durations'):
                parts.append(self.tour_view(t, 'duration_range'))
            if t['commercial'].get('price_status') == 'announced':
                parts.append(self.tour_view(t, 'price'))
            kw = self.L(t.get('search_keywords')) if t.get('search_keywords') else ' '.join(
                [self.L(t['title']).lower(), self.tour_view(t, 'destination').lower()] + [self.L(self.cat.get('theme', x)['name']).lower() for x in t['themes']])
            items.append({'badge': t['code'], 'title': self.L(t['title']), 'sub': ' · '.join(parts), 'href': self.href('tour', t['id']), 'keys': kw})
        for d in self.cat.destinations:
            if d['publication'] != 'published':
                continue
            status = self.ui('search.status.available' if d['_status'] == 'available' else 'search.status.coming_soon')
            href = self.href('destination', d['id']) if d['_page'] else self.cat.static_link('PM-Cities') + '#' + d['slug']
            items.append({'badge': d['code'], 'title': self.L(d['name']),
                          'sub': ' · '.join([self.ui('search.kind.city'), self.dest_view(d, 'country'), status]),
                          'href': href, 'keys': self.L(d['search_keywords'])})
        return f'const HG_INDEX = {js(items)};'

    # ---------------------------------------------------------------------------------------------- board
    def board(self):
        live = [d for d in self.placement('board.live') if d['_status'] == 'available' and d['_page']]   # "explore now" only when true
        soon = [d for d in self.cat.destinations if d['publication'] == 'published' and d['_status'] == 'coming_soon']
        out = ''
        for d in live:
            name = self.L(d['name'])
            city = name.upper()
            rnd = random.Random(7)
            abc = 'ABCDEFGHIKLMNOPRSTUVWZ'
            tiles = ''
            for i, ch in enumerate(city):
                a, b, c = rnd.sample([x for x in abc if x != ch], 3)
                tiles += (f'<span class="sf sf-xl fx" style="--i:{i}"><span class="h t"><b>{esc(ch)}</b></span><span class="h u"><b>{esc(ch)}</b></span>'
                          + ''.join(f'<span class="h t ft ft{k}"><b>{x}</b></span>' for k, x in enumerate([ch, a, b, c]))
                          + ''.join(f'<span class="h u fb fb{k}"><b>{x}</b></span>' for k, x in enumerate([a, b, c, ch])) + '</span>')
            word = lambda w: '<span class="sfw">' + ''.join(f'<span class="sf sf-m"><b>{c}</b></span>' for c in w) + '</span>'
            cta = self.ui('board.cta').split(' ')
            out += (f'<a class="depb-e live" href="{self.href("destination", d["id"])}" aria-label="{esc_attr(self.ui("board.live_label", name=name))}">\n'
                    f'<span class="depb-row" aria-hidden="true"><span class="sfl"><span class="sfw">{tiles}</span></span>'
                    f'<span class="sfl">{"".join(word(w) for w in cta)}</span></span>\n</a>\n')
        if soon:
            names = [self.L(d['name']) for d in soon]
            out += (f'<a class="depb-e next" href="{self.cat.static_link("PM-Cities")}" aria-label="{esc_attr(self.ui("board.soon_label", list=self.f.join(names, self.loc)))}">'
                    f'<span class="depb-soon"><span class="mono depb-k">{esc(self.ui("status.coming_soon"))}</span>'
                    f'<span class="depb-c">{esc(" · ".join(names))}</span></span></a>')
        return out.rstrip('\n')

    # ------------------------------------------------------------------------------------------- board v2
    # Task 06: the same split-flap board with several live destinations, long names that wrap between words, and a flip
    # that runs once when the board comes into view (site.js adds .is-go). Accessible names stay on the links; the tiles
    # are decorative (aria-hidden). Upcoming destinations are never links to a destination page: they lead to the city
    # list, labelled "coming soon".
    def board_live(self):
        cap = int(((self.cat.site.get('homepage') or {}).get('board') or {}).get('live_max', 4))
        return [d for d in self.placement('board.live') if d['_status'] == 'available' and d['_page']][:cap]

    def board_soon(self):
        return [d for d in self.cat.destinations if d['publication'] == 'published' and d['_status'] == 'coming_soon']

    def board_available(self):
        """every available destination with a page, in catalogue order (the count behind All destinations)"""
        return [d for d in self.cat.destinations if d['publication'] == 'published' and d['_status'] == 'available' and d['_page']]

    def board_v2(self):
        """Task 06.1: up to live_max entries on desktop (default 4), the first two on phones (CSS); an All destinations
        link whenever available destinations are not shown; long names as one line of board type instead of five rows
        of tiles; at most soon_max upcoming names, then +N more (the link leads to the city list)."""
        hp = (self.cat.site.get('homepage') or {}).get('board') or {}
        live, soon, avail = self.board_live(), self.board_soon(), self.board_available()
        long_at = int(hp.get('long_name', 16))
        soon_max = int(hp.get('soon_max', 6))
        mobile_max = int(hp.get('live_max_mobile', 2))
        abc = 'ABCDEFGHIKLMNOPRSTUVWZ'
        out = ''
        for idx, d in enumerate(live):
            name = self.L(d['name'])
            rnd = random.Random(7)
            word = lambda w: '<span class="sfw">' + ''.join(f'<span class="sf sf-m"><b>{c}</b></span>' for c in w) + '</span>'
            cta = self.ui('board.cta').split(' ')
            cls = 'depb-e live'
            if idx >= mobile_max:
                cls += ' depb-wide'                                    # shown from 721px up
            if len(name) > long_at:                                    # compact: one line of board type, wraps naturally
                cls += ' depb-long'
                tiles = f'<span class="depb-name-txt">{esc(name.upper())}</span>'
            else:
                words = re.findall(r'[^\s-]+-?', name.upper())       # wrap between words and after hyphens
                i, tiles = 0, ''
                for w in words:
                    t = ''
                    for ch in w:
                        a, b, c = rnd.sample([x for x in abc if x != ch], 3)
                        t += (f'<span class="sf sf-xl fx" style="--i:{min(i, 14)}"><span class="h t"><b>{esc(ch)}</b></span><span class="h u"><b>{esc(ch)}</b></span>'
                              + ''.join(f'<span class="h t ft ft{k}"><b>{x}</b></span>' for k, x in enumerate([ch, a, b, c]))
                              + ''.join(f'<span class="h u fb fb{k}"><b>{x}</b></span>' for k, x in enumerate([a, b, c, ch])) + '</span>')
                        i += 1
                    tiles += f'<span class="sfw">{t}</span>'
            out += (f'<a class="{cls}" href="{self.href("destination", d["id"])}" aria-label="{esc_attr(self.ui("board.live_label", name=name))}">\n'
                    f'<span class="depb-row" aria-hidden="true"><span class="sfl depb-name">{tiles}</span>'
                    f'<span class="sfl depb-cta">{"".join(word(w) for w in cta)}</span></span>\n</a>\n')
        hidden_desk, hidden_phone = len(avail) > len(live), len(avail) > min(len(live), mobile_max)
        if hidden_phone:
            n = len(avail)
            out += (f'<a class="depb-all{"" if hidden_desk else " depb-all-phone"}" href="{self.cat.static_link("PM-Cities")}" aria-label="{esc_attr(self.ui("board.all_label", n=n))}">'
                    f'<span class="depb-all-t">{esc(self.ui("board.all"))}</span><span class="mono depb-all-n" aria-hidden="true">{esc(self.ui("board.all_count", n=n))}</span>'
                    f'<span class="depb-all-a" aria-hidden="true">→</span></a>\n')
        if out:
            out = f'<div class="depb-lives">\n{out}</div>\n'
        if soon:
            names = [self.L(d['name']) for d in soon]
            shown = names[:soon_max]
            more = f' <span class="depb-more">{esc(self.ui("board.soon_more", n=len(names) - len(shown)))}</span>' if len(names) > len(shown) else ''
            out += (f'<a class="depb-e next" href="{self.cat.static_link("PM-Cities")}" aria-label="{esc_attr(self.ui("board.soon_label", list=self.f.join(names, self.loc)))}">'
                    f'<span class="depb-soon"><span class="mono depb-k">{esc(self.ui("status.coming_soon"))}</span>'
                    f'<span class="depb-c">{esc(" · ".join(shown))}{more}</span></span></a>')
        return out.rstrip('\n')

    # ---------------------------------------------------------------------------------------------- phone
    def phone(self, part):
        t = self.demo_tour()
        first = self.cat.get('stop', t['_stops'][0])
        n = t['_counts']['stops']
        free = self.has_preview(t)
        if part == 'tour':
            return esc(self.L(t['title']))
        if part == 'stop_of':
            return esc(self.ui('phone.stop_of', i='01', n=n))
        if part == 'stamp_iss':
            return esc(self.ui('phone.stop_of_free' if free else 'phone.stop_of', i='01', n=n))
        if part == 'stamp_name':
            return esc(first.get('local_name') or self.L(first['name']))
        if part == 'stop_name':
            return esc(self.L(first['name']))
        if part == 'here':
            return esc(self.ui('phone.here', street=self.L(first['street'])))
        if part == 'art':
            d = t['_dest']
            return self.stamp_art(first.get('art') or self.art(t)) + CANCEL.format(top=esc((d.get('local_name') or d['name']['en']).upper()), bottom=self.stamp_word('stop', 1))
        raise KeyError(part)

    def js_demo(self):
        t = self.demo_tour()
        demo = (t.get('demo') or {}).get('sentences')     # a tour without a narration sample shows no phone preview
        return f'const SENT = {js(self.L(demo) if demo else [])};'

    def js_tour_context(self, v2=False):
        """Task 09: the get-app page names the tour a visitor came from (?tour=<website slug>), from this list only.
        Task 10 (v=2): also one line of facts from the record: narration languages and the free preview, where shown."""
        tours = {t['slug']: {'title': self.L(t['title']), 'href': self.href('tour', t['id'])}
                 for t in self.cat.tours if t.get('_page') and t['availability'] == 'available'}
        if v2:
            for t in self.cat.tours:
                if t['slug'] in tours:
                    facts = []
                    if self.has_preview(t):
                        facts.append(self.ui('preview.first_stops', n=t['preview']['stops']))
                    if self.shown(t.get('narration')):
                        facts.append(self.ui('ga.ctx.narration', languages=self.tour_view(t, 'languages_and')))
                    tours[t['slug']]['facts'] = ' · '.join(facts) or self.ui('ga.ctx.page')
        return 'const TOUR_CTX = ' + js({'tours': tours, 'l': {'context': self.ui('tp.ga.context'), 'back': self.ui('tp.ga.back')}}) + ';'

    def js_text(self, key):
        t = self.demo_tour()
        stops = [self.cat.get('stop', s) for s in t['_stops'][:2]]
        if key == 'phone.play':
            return js(self.ui('phone.play', stop=self.L(stops[0]['name'])))
        if key == 'phone.caption_end':
            nxt = stops[1] if len(stops) > 1 else stops[0]
            return js(self.ui('phone.caption_end', next=self.L(nxt.get('name_in_sentence') or nxt['name'])))
        raise KeyError(key)

    # ---------------------------------------------------------------------------------------- navigation
    # Task 04: one implementation of the header, mobile menu, breadcrumbs and footer for every page. Configuration in
    # content/navigation.json, labels in ui.json, page context from the page registry; markup here, style in site.css,
    # behaviour in js:nav (menu) and js/nav.js (language links keep the query and anchor). DESIGN.md §16.
    def nav(self):
        if not self.cat.navigation:
            raise KeyError('navigation directives need content/navigation.json')
        return self.cat.navigation

    def section(self):
        """The primary item a page belongs to: the item for the page itself, or the one whose kinds hold the page kind."""
        kind, name = self.page.get('kind'), self.page.get('name')
        for e in self.nav()['primary']:
            if (kind == 'static' and e['page'] == name) or kind in e.get('kinds', []):
                return e
        return None

    def cur(self, page, cls=''):
        """aria-current="page" only on a link to this very page; the section of an entity page gets a visual state."""
        classes = [cls] if cls else []
        attr = ''
        if page == self.page.get('name'):
            attr = ' aria-current="page"'
        elif self.page.get('kind') != 'static' and (self.section() or {}).get('page') == page:
            classes.append('is-section')
        return (f' class="{" ".join(classes)}"' if classes else '') + attr

    def lang_sw(self, kind):
        """Placeholder switcher: tools/build.py fills in the links for each page and language (one implementation)."""
        cls = {'hdr': 'lang-sw hdr-cta', 'menu': 'lang-sw lang-sw-menu', 'ft': 'lang-sw lang-sw-ft'}[kind]
        links = ''
        for loc in self.cat.locs:                          # order, names and codes: content/locales.json (one place)
            cfg = self.cat.locales['locales'][loc]
            name = cfg.get('native_name', loc)
            text, label = (cfg.get('code', loc.upper()), f' aria-label="{esc_attr(name)}"') if kind == 'hdr' else (esc(name), '')
            on = ' aria-current="true"' if loc == self.loc else ''
            links += f'<a href="#lang-{loc}" lang="{loc}" hreflang="{loc}"{label}{on}>{text}</a>'
        return f'<div class="{cls}" role="group" aria-label="{esc_attr(self.ui("nav.language"))}" data-ls="{kind}">{links}</div>'

    def header(self):
        nav, link, ui = self.nav(), self.cat.static_link, self.ui
        items = nav['primary']
        desk = ''.join(f'<a href="{link(e["page"])}"{self.cur(e["page"])}>{esc(ui(e["label"]))}</a>' for e in items)
        here = f'<span class="ml-here" aria-hidden="true">{esc(ui("nav.current"))}</span>'
        menu = ''.join(
            f'<li><a href="{link(e["page"])}"{self.cur(e["page"], "ml")}><span class="ml-n" aria-hidden="true">{i:02d}</span>'
            f'<span class="ml-t">{esc(ui(e["label"]))}</span>'
            + (here if e['page'] == self.page.get('name') else '<span class="ml-go" aria-hidden="true">→</span>') + '</a></li>'
            for i, e in enumerate(items, 1))
        cta = nav['cta']
        soc = ''.join(f'<a href="{esc_attr(x["href"])}" target="_blank" rel="noopener">{esc(x["name"])}</a>' for x in nav['social'])
        return (
            f'<a class="skip" href="#top" inert="{{{{menuOpen}}}}">{esc(ui("nav.skip"))}</a>\n'
            f'<header class="hdr" data-hg-nav onKeyDown="{{{{menuKey}}}}">\n<div class="wrap">\n<div class="hdr-row">\n'
            f'<a class="brand" href="{link(nav["home"]["page"])}" aria-label="{esc_attr(ui("nav.home_label"))}"'
            + (' aria-current="page"' if self.page.get('name') == nav['home']['page'] else '') + f'>{media(self.cat, "nav/logo.html")}</a>\n'
            f'<nav class="nav" aria-label="{esc_attr(ui("nav.main"))}">{desk}</nav>\n'
            f'<div class="hdr-end">\n{self.lang_sw("hdr")}\n'
            f'<a href="{link(cta["page"])}"{self.cur(cta["page"], "btn btn-red hdr-cta")}>{media(self.cat, "nav/get-app.svg")}{esc(ui(cta["label"]))}</a>\n'
            f'<button class="menu-btn" type="button" aria-expanded="{{{{menuOpenStr}}}}" aria-controls="mnav" onClick="{{{{toggleMenu}}}}">'
            f'<span class="mb-ico" aria-hidden="true"><i></i><i></i><i></i></span><span class="mb-lbl">{{{{menuLabel}}}}</span></button>\n'
            f'</div>\n</div>\n<sc-if value="{{{{menuOpen}}}}" hint-placeholder-val="{{{{ false }}}}">\n'
            f'<nav id="mnav" class="mnav" aria-label="{esc_attr(ui("nav.menu_nav"))}" onClick="{{{{menuPick}}}}">\n<ol class="ml-list">{menu}</ol>\n'
            f'<div class="mnav-end"><a href="{link(cta["page"])}"{self.cur(cta["page"], "btn btn-red")}>{esc(ui(cta["label"]))}</a>{self.lang_sw("menu")}</div>\n'
            f'<p class="mn-soc">{soc}</p>\n{media(self.cat, "nav/menu-postmark.svg")}\n</nav>\n</sc-if>\n</div>\n</header>')

    def crumbs(self):
        """Home → section → page, from the page registry and the records; the last item is the current page."""
        nav, link = self.nav(), self.cat.static_link
        kind, rec = self.page.get('kind'), self.page.get('rec')
        trail = [(self.ui(nav['home']['label']), link(nav['home']['page']))]
        if kind == 'static':
            entry = next(p for p in self.cat.pages['static'] if p['name'] == self.page['name'])
            trail.append((self.ui(entry['label']), None))
        else:
            sec = self.section()
            if sec:
                trail.append((self.ui(sec['label']), link(sec['page'])))
            trail.append((self.view(rec, 'title' if kind in ('tour', 'story') else 'name'), None))
        items = ''.join(f'<li><a href="{h}">{esc(t)}</a></li>' if h else f'<li><span aria-current="page">{esc(t)}</span></li>' for t, h in trail)
        out = f'<nav class="crumbs mono" aria-label="{esc_attr(self.ui("nav.breadcrumb"))}" data-hg-crumbs><ol>{items}</ol></nav>'
        if kind == 'tour':          # contextual link from a tour to its destination (when the destination has a page)
            d = self.cat.get('destination', rec['destination'])
            if d and d.get('_page'):
                out = (f'<div class="crumbs-row">{out}<a class="crumbs-ctx mono" href="{self.href("destination", d["id"])}">'
                       f'{esc(self.ui("nav.tour_destination", name=self.L(d["name"])))}<span aria-hidden="true"> →</span></a></div>')
        return out

    def footer(self):
        nav, link, ui = self.nav(), self.cat.static_link, self.ui
        ft = nav['footer']

        def a(e):
            href = link(e['page']) + (f'#{e["anchor"]}' if e.get('anchor') else '')
            cur = ' aria-current="page"' if e['page'] == self.page.get('name') and not e.get('anchor') else ''
            return f'<a href="{href}"{cur}>{esc(ui(e["label"]))}</a>'
        groups = ''
        for g in ft['groups']:
            lis = ''.join(f'<li class="ft4-lang">{self.lang_sw("ft")}</li>' if e.get('language') else f'<li>{a(e)}</li>' for e in g['links'])
            feat = ft.get('featured')
            if feat and feat.get('group') == g['id']:
                lis += ''.join(f'<li><a href="{self.href("tour", t["id"])}">{esc(self.L(t["title"]))}</a></li>'
                               for t in self.placement(feat['placement']) if t.get('_page'))
            groups += f'<div class="ft4-g"><h2 class="ft4-gh">{esc(ui(g["label"]))}</h2><ul class="ft4-links">{lis}</ul></div>'
        # the download block repeats the get-app band, so it is shown only on pages without one
        dl = '' if 'id="get-app"' in getattr(self, '_tpl', '') else (
            f'<div class="ft3-dl"><div class="ft3-qr">{self.fill(media(self.cat, "nav/qr.svg"))}</div>'
            f'<div class="ft3-badges">{self.fill(media(self.cat, "nav/store-badges.html"))}</div></div>')
        soc = ''.join(f'<li><a href="{esc_attr(x["href"])}" class="ft3-soc" target="_blank" rel="noopener" '
                      f'aria-label="{esc_attr(ui("nav.social_label", name=x["name"]))}">{esc(x["name"])}</a></li>' for x in nav['social'])
        legal = ''.join(f'<li>{a(e)}</li>' for e in ft['legal'])
        return (
            f'<footer id="site-footer" class="ft ft3 ft4" data-hg-nav inert="{{{{menuOpen}}}}">\n<div class="wrap">\n<div class="ft4-top">\n'
            f'<div class="ft4-brand">\n<a class="ft4-logo" href="{link(nav["home"]["page"])}" aria-label="{esc_attr(ui("nav.home_label"))}">'
            f'{media(self.cat, "nav/logo.html")}<span class="ft4-name" aria-hidden="true">Hermit Guide</span></a>\n'
            f'<p class="ft4-tag serif">{esc(ui("footer.tagline"))}</p>\n<p class="ft4-desc">{esc(ui("footer.description"))}</p>\n'
            + (dl + '\n' if dl else '') +
            f'<div class="ft3-follow"><h2 class="ft3-h ft3-h-sm">{esc(ui("nav.follow"))}</h2><ul class="ft3-social">{soc}</ul></div>\n</div>\n'
            f'<nav class="ft4-nav" aria-label="{esc_attr(ui("footer.label"))}">{groups}</nav>\n</div>\n'
            f'<div class="ft3-bot">\n<p>{esc(ui("footer.copyright"))}</p>\n'
            f'<nav aria-label="{esc_attr(ui("footer.legal"))}"><ul class="ft3-legal">{legal}</ul></nav>\n</div>\n</div>\n</footer>')

    def js_nav(self):
        """Menu behaviour shared by every page (DCLogic, so Idiomorph keeps the state): HG_NAV.init(this) in the
        constructor and ...HG_NAV.vals(this) in renderVals. Escape closes and returns focus to the menu button; a link
        choice, a desktop-width viewport or a page restored from the back/forward cache closes it. While it is open the
        skip link, <main> and the footer are inert (no focus, no pointer, hidden from assistive technology): a template
        binding, inert="{{menuOpen}}", so the morphing renderer keeps it; the page does not scroll (html.menu-open).
        Disclosure semantics: the header (logo, Close) stays available."""
        labels = {'menu': self.ui('nav.menu'), 'close': self.ui('nav.close')}
        return ((self.js_runtime() if self.l10n2() else '') + 'const HG_NAV = {\n'
                f'  labels: {js(labels)},\n'
                '  init(c) {\n'
                '    c.setMenu = (open, refocus) => {\n'
                '      c.setState({ menuOpen: open });\n'
                "      if (typeof document === 'undefined') return;\n"
                "      document.documentElement.classList.toggle('menu-open', open);\n"
                '      setTimeout(() => {\n'
                "        const t = open ? document.querySelector('#mnav a') : (refocus ? document.querySelector('.menu-btn') : null);\n"
                '        if (t) t.focus({ preventScroll: true });   // the header is sticky: focus must not scroll the page to its static position\n'
                '      }, 40);\n'
                '    };\n'
                "    if (typeof window === 'undefined') return;\n"
                '    const shut = () => { if (c.state.menuOpen) c.setMenu(false); };\n'
                "    window.addEventListener('pageshow', shut);\n"
                "    try { window.matchMedia('(min-width: 981px)').addEventListener('change', (e) => { if (e.matches) shut(); }); } catch (e) {}\n"
                '  },\n'
                '  vals(c) {\n'
                '    const open = !!c.state.menuOpen;\n'
                '    return {\n'
                "      menuOpen: open,\n      menuOpenStr: open ? 'true' : 'false',\n"
                '      menuLabel: open ? HG_NAV.labels.close : HG_NAV.labels.menu,\n'
                '      toggleMenu: () => c.setMenu(!c.state.menuOpen),\n'
                "      menuKey: (e) => { if (e.key === 'Escape' && c.state.menuOpen) c.setMenu(false, true); },\n"
                "      menuPick: (e) => { if (c.state.menuOpen && e.target.closest && e.target.closest('a')) c.setMenu(false); },\n"
                '    };\n'
                '  },\n'
                '};')

    # ---------------------------------------------------------------------------------------- dispatcher
    def directive(self, name, args):
        p = self.page.get('rec')
        tour = lambda: self.cat.get('tour', args['tour']) if 'tour' in args else p
        if name.startswith(('t:', 'a:')):        # Task 11: a: is the same text as an attribute value ([[hg:a:KEY]])
            # [[hg:t:KEY tour=ID destination=ID tour=@placement n=4|tour.stops other=literal]]
            bind = {p.kind: p} if p is not None else {}
            for k, v in args.items():
                if k in ('tour', 'destination', 'story'):
                    bind[k] = self.placement(v[1:])[0] if v.startswith('@') else self.cat.get(k, v)
                    if bind[k] is None:
                        raise KeyError(f'{k} {v!r} does not exist')
                elif k != 'n':
                    bind[k] = v
            n = None
            if 'n' in args:
                n = int(args['n']) if args['n'].isdigit() else int(self.fill('{' + args['n'] + '}', **bind))
            return (esc_attr if name[0] == 'a' else esc)(self.ui(name[2:], n=n, **bind))
        if name == 'v':                       # one formatted field of the page record (or of tour=ID)
            rec = self.cat.get('tour', args['tour']) if 'tour' in args else p
            return esc(self.view(rec, args['field']))
        if name == 'issued':
            yr = (p.get('stamp') or {}).get('issued')
            return esc(self.ui('stamp.issued', year=yr)) if yr else ''
        if name == 'text':                    # a localized editorial field of the page record, with tokens
            val = p
            for part in args['field'].split('.'):
                val = val[part]
            return esc(self.fill(self.L(val), **{p.kind: p}))
        if name == 'faq':
            if 'list' in args:
                items = [self.cat.get('faq', i) for i in self.cat.placements[args['list']]['ids']]
            elif p.kind == 'destination':
                items = [self.cat.get('faq', i) for i in p['page'].get('faqs', [])]
            else:
                items = self.faqs_for(p.kind, p['id'])
            start = getattr(self, '_faq_next', 1) if args.get('start', '1') == 'next' else int(args.get('start', 1))
            self._faq_next = start + len(items)
            if args.get('scope') == 'tag':                 # Task 10 §8: specific answers say what they are about
                return self.faq_tagged(items, start)
            return self.faq(items, start, args.get('open', 'first') == 'first')
        if name == 'featured':
            variant = args.get('variant', 'plain')
            if variant == 'home':          # Task 05: a curated selection, never a catalogue (DESIGN.md §17.4)
                tours = self.featured_tours(args['list'])
                return self.tour_cards(tours, 'home' if len(tours) == 1 else 'plain')
            tours = self.placement(args['list']) if 'list' in args else p['_tours']
            return self.tour_cards(tours, variant)
        if name == 'themes':
            return self.interest_cards(args)
        if name == 'search':
            return self.search_v2(args) if args.get('v') == '2' else self.search(args)
        if name == 'js:search':
            return self.js_search_v2(args) if args.get('v') == '2' else self.js_search()
        if name == 'stories':
            if 'list' in args:
                return self.story_cards(self.placement(args['list']))
            return self.story_cards([self.cat.get('story', s) for s in p['page']['stories']])
        if name == 'stories_lead':
            return esc(self.ui('dest.stories_lead', n=len(p['page']['stories'])))
        if name == 'tours_lead':
            a, so, pa = len(p['_available']), len(p['_soon']), len(p['_paused'])
            if a and so:
                return esc(self.ui('dest.lead.join', a=self.ui('dest.lead.available', n=a), b=self.ui('dest.lead.soon', n=so)))
            if a:
                return esc(self.ui('dest.lead.one', a=self.ui('dest.lead.available', n=a)))
            if so:
                return esc(self.ui('dest.lead.soon_only', n=so))
            return esc(self.ui('dest.lead.paused', n=pa))
        if name == 'dest_tours':      # tour cards for tours with pages; upcoming-only destinations show their stamp cards
            pages = [t for t in p['_tours'] if t['_page']]
            if pages:
                return self.tour_cards(pages, 'destination')
            return '<ul class="lc-grid" style="margin-top: 40px;">' + ''.join(self.lc_card(t, i, bound=False) for i, t in enumerate(p['_soon'])) + '</ul>'
        if name == 'dest_tours_href':
            return '#tours' if p['_tours'] else self.cat.static_link('PM-Tours')
        if name == 'samples':          # How it works: sample references resolve to the tour's own stops and stories
            t = self.placement(args['tour'][1:])[0] if args['tour'].startswith('@') else self.cat.get('tour', args['tour'])
            out = []
            for smp in t.get('samples', []):
                if smp['kind'] == 'question':
                    label = self.ui('sample.question.quoted', question=self.L(smp['text']))
                else:
                    e = t['_entries'][smp['entry']]
                    label = self.L((self.cat.get('stop', e['stop']) if 'stop' in e else self.cat.get('story', e['story']))['name' if 'stop' in e else 'title'])
                out.append(f'<li class="hw-sample"><button type="button" class="hw-play" disabled aria-label="{esc_attr(self.ui("sample.play_soon", name=label))}">'
                           f'{media(self.cat, "icons/play.svg")}</button><span class="hw-s-txt"><span class="mono">{esc(self.ui("sample.kind." + smp["kind"]))}</span>'
                           f'<b>{esc(label)}</b></span><span class="hw-soon">{esc(self.ui("sample.soon"))}</span></li>')
            return ''.join(out)
        if name == 'samples_lead':
            t = self.placement(args['tour'][1:])[0]
            return esc(self.ui('how.samples', n=len(t.get('samples', [])), tour=t))
        if name == 'catalogue':
            return self.catalogue_v2(args['section']) if args.get('section') else self.catalogue()
        if name == 'js:catalogue':
            return self.js_catalogue()
        if name == 'filter':
            return self.filter_options(args['group'])
        if name == 'city_cards':
            return self.city_directory() if args.get('v') == '2' else self.city_cards()
        if name == 'js:destinations':
            return self.js_destinations()
        if name.startswith('dest:'):                      # Task 08 destination page parts
            part = name[5:]
            if part == 'status':
                return esc(self.dest_status_line(p))
            if part == 'ctas':
                return self.dest_hero_ctas(p)
            if part == 'tours':
                return self.dest_tour_sections(p)
            if part == 'themes':
                return self.dest_themes(p)
            if part == 'stories':
                return self.story_cards(self.dest_story_list(p))
            if part == 'stories_lead':
                return esc(self.ui('dest.stories_lead', n=len(self.dest_story_list(p))))
            if part == 'stories_kicker':      # an editorial selection keeps its wording; derived stories get a neutral one
                return esc(self.ui('dest.stories.between' if (p.get('page') or {}).get('stories') else 'dest.stories.kicker'))
            if part == 'stories_heading':
                hd = (p.get('page') or {}).get('stories_heading')
                return esc(self.fill(self.L(hd), destination=p)) if hd else esc(self.ui('dest.stories.heading', destination=p))
            if part == 'plan':
                rows = p['page']['plan']
                return '<dl class="know">\n' + ''.join(f'<div><dt class="mono">{esc(self.L(r["label"]))}</dt><dd>{esc(self.fill(self.L(r["text"]), destination=p))}</dd></div>\n' for r in rows) + '</dl>'
            if part == 'related':
                return ''.join(self.city_card_v2(x) for x in self.dest_related(p))
            if part == 'final':
                return self.dest_final(p)
            if part in ('title', 'description'):
                return esc(self.dest_meta(p, part))
            if part == 'tours_lead':
                return self.directive('tours_lead', {})
            raise KeyError(f'unknown destination part {part!r}')
        if name.startswith('tp:'):                        # Task 09 tour page parts (tour_page.py)
            return self.tp_directive(name[3:], args, p)
        if name.startswith('info:'):                      # Task 10 informational pages (info_pages.py)
            return self.info_directive(name[5:], args, p)
        if name.startswith('st:'):                        # Task 10 stories index and story page parts (story_page.py)
            return self.st_directive(name[3:], args, p)
        if name == 'js:tour_context':                    # Task 09: get-app page context from ?tour=<website slug>
            return self.js_tour_context(args.get('v') == '2')
        if name == 'board':
            return self.board_v2() if args.get('v') == '2' else self.board()
        if name == 'phone':
            return self.phone(args['part'])
        if name == 'facts':
            return self.facts(p, hero=True)
        if name == 'price':
            return self.price(p, foot=True)
        if name == 'tour_cta':
            if p['availability'] == 'temporarily_unavailable':
                return f'<span class="btn btn-line" aria-disabled="true">{esc(self.ui("status.temporarily_unavailable"))}</span>'
            label = self.tour_view(p, 'preview') if self.has_preview(p) else self.ui('tour.cta.get_app')
            return f'<a class="btn btn-red" href="{self.cat.static_link("PM-GetApp")}">{esc(label)}</a>'
        if name == 'route':
            return self.route(p)
        if name == 'route_heading':
            return esc(self.route_heading(p))
        if name == 'route_lead':
            parts = [self.tour_view(p, 'start')]
            if self.has_preview(p):
                parts.append(self.tour_view(p, 'preview') + '.')
            return esc(' '.join(parts))
        if name == 'included':
            return self.included(p)
        if name == 'stamp_art':
            return self.stamp_art(self.dest_art(p, 'stamp'))
        if name == 'local_tips':
            tips = p['page']['local']['tips']
            return '<ul class="hw-grid">' + ''.join(f'<li class="hw-card">{media(self.cat, x["icon"])}<h3>{esc(self.L(x["title"]))}</h3><p>{esc(self.L(x["text"]))}</p>{self.tip_source(x)}</li>' for x in tips) + '</ul>'

        if name == 'plan':
            t = self.cat.get('tour', p['page']['plan_tour'])
            rows = [('plan.start', self.tour_view(t, 'start')), ('plan.end', self.tour_view(t, 'end'))]
            if self.known(t, 'durations'):
                rows.append(('plan.time', self.tour_view(t, 'duration_modes')))
            if (t.get('practical') or {}).get('tickets'):
                rows.append(('plan.tickets', self.L(t['practical']['tickets'])))
            return '<dl class="know">\n' + ''.join(f'<div><dt class="mono">{esc(self.ui(k))}</dt><dd>{esc(v)}</dd></div>\n' for k, v in rows) + '</dl>'
        if name == 'story_hero':
            s = self.placement('stories.hero')[0]
            if args['part'] == 'title':
                return esc(self.L(s['title']))
            if args['part'] == 'excerpt':
                return esc(self.L(s['excerpt']))
            if not s['_tours']:                # the story's tour has no page right now: name its destination only
                return esc(self.L(self.cat.get('destination', s['destination'])['name']))
            t, a, b = s['_tours'][0]
            return esc(self.ui('story.position', tour=self.L(t['title']), a=f'{a:02d}', b=f'{b:02d}'))
        if name == 'js:search_index':
            return self.search_index_v2() if args.get('v') == '2' else self.search_index()
        if name == 'js:filters':
            return self.js_filters()
        if name == 'js:demo':
            return self.js_demo()
        if name == 'js:component':     # Task 06: inline a shared script from components/ (one source for every page)
            root = Path(__file__).resolve().parents[2]
            for d in (COMPONENTS, root / 'next/components', root / 'src/components'):   # templates copied elsewhere (tests)
                if d is not None and (d / args['name']).exists():
                    return (d / args['name']).read_text(encoding='utf-8').rstrip('\n')
            raise KeyError(f'js:component: no components/{args["name"]}')
        if name.startswith('js:text:'):
            return self.js_text(name[8:])
        if name == 'footer_tours':
            return ''.join(f'<li><a href="{self.href("tour", t["id"])}">{esc(self.L(t["title"]))}</a></li>' for t in self.placement('footer.tours') if t['_page'])
        if name == 'header':
            return self.header()
        if name == 'crumbs':
            return self.crumbs()
        if name == 'footer':
            return self.footer()
        if name == 'js:nav':
            return self.js_nav()
        if name == 'link':
            return self.cat.static_link(args['page'])
        if name == 'href':
            return self.href(args['kind'], args['id'])
        raise KeyError(f'unknown directive {name!r}')

    def condition(self, name):
        if name.startswith('not-'):                          # [[hg:if:not-NAME]] … the opposite of [[hg:if:NAME]]
            return not self.condition(name[4:])
        p = self.page.get('rec')
        page = (p or {}).get('page') or {}
        if name == 'demo':
            return bool((p.get('demo') or {}).get('sentences'))
        if name == 'demo_page':        # Home / How phone preview: only when the demo placement has a tour that can fill it
            spec = self.cat.placements.get('demo')
            t = self.cat.get('tour', spec['id']) if spec else None
            return bool(t and t.get('_page') and t['_stops'] and (t.get('demo') or {}).get('sentences'))
        if name == 'demo_qa':          # "In the app, you can ask about this stop." only where Q&A is confirmed for the tour
            qa = self.demo_tour().get('qa') or {}
            return qa.get('status') == 'confirmed' and qa.get('available') is True
        if name == 'demo_qa_maybe':    # Task 05.1: provisional or unknown Q&A → the general, conditional capability line;
            qa = self.demo_tour().get('qa') or {}       # nothing where Q&A is (provisionally or finally) not available
            return not self.condition('demo_qa') and not (self.shown(qa) and qa.get('available') is False)
        if name == 'tours':
            return bool(p['_tours'])
        if name in ('cat_available', 'cat_paused', 'cat_soon'):   # Task 07: catalogue sections that have records
            return self.cat_has(name[4:])
        if name == 'cat_any':
            return bool(self.cat_tours())
        if name == 'board':            # Task 06: the departure board only when it has a destination to show
            return bool(self.board_live() or self.board_soon())
        if name == 'featured':         # Home: at least one featured tour that is on sale and has a page
            return bool(self.featured_tours('home.featured'))
        if name == 'themes':           # Home "Explore by interest": only with enough published inventory
            return bool(self.interest_themes())
        if name.startswith('tp_'):                      # Task 09 tour page sections
            return self.tp_condition(name[3:], p)
        if name.startswith('st_'):                      # Task 10 stories index and story page sections
            return self.st_condition(name[3:], p)
        if name.startswith('dest_'):                    # Task 08 destination page sections
            part = name[5:]
            if part == 'tours':
                return bool(p['_tours'])
            if part == 'themes':
                return bool(self.dest_theme_list(p))
            if part == 'stories':
                return bool(self.dest_story_list(p))
            if part == 'plan':
                return bool(page.get('plan'))
            if part == 'related':
                return bool(self.dest_related(p))
            if part == 'faqs':
                return bool([q for q in page.get('faqs', []) if self.cat.get('faq', q)])
            raise KeyError(f'unknown condition {name!r}')
        if name in ('stories', 'local'):
            return bool(page.get(name))
        if name == 'plan':
            t = self.cat.get('tour', page.get('plan_tour')) if page.get('plan_tour') else None
            return bool(t and t.get('_page'))
        if name == 'faqs':
            return bool(page.get('faqs')) if p.kind == 'destination' else bool(self.faqs_for(p.kind, p['id']))
        raise KeyError(f'unknown condition {name!r}')

    def render(self, template, where='template'):
        self._tpl = template                               # the footer checks whether the page has its own get-app band
        inner = re.compile(r'\[\[hg:if:([\w-]+)\]\]\n?((?:(?!\[\[hg:if:).)*?)\[\[hg:endif\]\]\n?', re.S)
        while inner.search(template):                       # innermost blocks first, so blocks can nest
            template = inner.sub(lambda m: m.group(2) if self.condition(m.group(1)) else '', template)

        def rep(m):
            args = dict(a.split('=', 1) for a in m.group(2).split())
            try:
                return self.directive(m.group(1), args)
            except KeyError as e:
                raise SystemExit(f'[ERROR] {where}: directive [[hg:{m.group(1)}]] failed: {e}')
        return DIRECTIVE.sub(rep, template)


def check_template(text, where):
    """A directive must fill a whole text node, a whole attribute value or a script expression (no mixed-language text)."""
    problems = []
    for m in DIRECTIVE.finditer(text):
        before, after = text[:m.start()], text[m.end():]
        if m.group(1).startswith('if:') or m.group(1) == 'endif':
            continue
        b = before.rstrip(' \t')[-1:] if before.rstrip(' \t') else ''
        a = after.lstrip(' \t')[:1]
        in_script = before.rfind('<script') > before.rfind('</script>')
        ok = in_script or (b in ('>', '"', '\n', '', ']') and a in ('<', '"', '\n', '', '['))
        if not ok:
            line = before.count('\n') + 1
            problems.append(f'{where}:{line}: [[hg:{m.group(1)}]] shares a text node with template text; render the whole sentence from ui.json')
    return problems
