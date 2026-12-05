"""Task 10: data-driven parts of the informational pages (How it works). Directive: [[hg:info:PART]].

How it works separates what the app does on every walk (platform, written in the template) from what depends on the
tour. The per-tour list is computed here from the tours on sale: each feature names the tours that have it, says that
none of the tours on sale has it confirmed, or (with nothing on sale) points to the tour pages. Never "every tour"
unless every tour on sale has it, and then only "every tour on sale today".
"""
from html import escape as _esc


class InfoPages:
    def info_on_sale(self):
        return [t for t in self.cat.listed_tours if t['availability'] == 'available' and t.get('_page')]

    def info_feature_tests(self):
        shown = self.shown
        feats = lambda t: {f['id'] for f in (t.get('features') or []) if shown(f)}
        return [
            ('preview', lambda t: self.has_preview(t)),
            ('companion', lambda t: (t.get('commercial') or {}).get('entitlement', {}).get('devices', 1) >= 2),
            ('modes', lambda t: self.tp_has_modes(t)),
            ('qa', lambda t: shown(t.get('qa')) and t['qa'].get('available') is True),
            ('detours', lambda t: shown(t.get('detours')) and bool(self.tp_branches(t))),
            ('offline', lambda t: 'offline' in feats(t)),
        ]

    def info_tour_features(self):
        sale = self.info_on_sale()
        icons = {'preview': 'icons/feature-pace.svg', 'companion': 'icons/feature-stops-stories.svg', 'modes': 'icons/feature-pace.svg',
                 'qa': 'icons/feature-qa.svg', 'detours': 'icons/feature-detours.svg', 'offline': 'icons/feature-offline.svg'}
        out = []
        for key, has in self.info_feature_tests():
            having = [t for t in sale if has(t)]
            if not sale:
                state, line = 'none', self.ui('how.f.nothing')
            elif not having:
                state, line = 'off', self.ui('how.f.off')
            elif len(having) == len(sale) and len(sale) > 1:
                state, line = 'on', self.ui('how.f.on_all')
            else:
                links = [f'<a href="{self.href("tour", t["id"])}">{_esc(self.L(t["title"]))}</a>' for t in having[:3]]
                rest = len(having) - len(links)
                joined = self.f.join(links + ([self.ui('how.f.more', n=rest)] if rest > 0 else []), self.loc)
                state, line = 'on', None
                line_html = _esc(self.ui('how.f.on', tours='\x00')).replace('\x00', joined)
            icon = self.cat.media_path(icons[key])
            svg = icon.read_text(encoding='utf-8').strip() if icon else ''
            status = line_html if state == 'on' and line is None else _esc(line)
            out.append(f'<li class="hw-card hw-feat is-{state}" data-feature="{key}"><span class="hw-feat-ico" aria-hidden="true">{svg}</span>'
                       f'<h3>{_esc(self.ui(f"how.f.{key}.t"))}</h3><p>{_esc(self.ui(f"how.f.{key}.d"))}</p>'
                       f'<p class="mono hw-feat-on">{status}</p></li>')
        return ''.join(out)

    def info_directive(self, part, args, p):
        if part == 'tour_features':
            return self.info_tour_features()
        raise KeyError(f'unknown info part {part!r}')
