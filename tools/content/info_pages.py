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
        """(feature, has(tour), record state of that feature on the tour). Task 10.1: the state decides the wording."""
        shown = self.shown
        st = lambda v: (v or {}).get('status') if isinstance(v, dict) else None
        feat = lambda t, fid: next((f for f in (t.get('features') or []) if f.get('id') == fid), None)
        return [
            ('preview', lambda t: self.has_preview(t), lambda t: st(t.get('preview'))),
            ('companion', lambda t: (t.get('commercial') or {}).get('entitlement', {}).get('devices', 1) >= 2, lambda t: st(t.get('commercial'))),
            ('modes', lambda t: self.tp_has_modes(t), lambda t: st(t.get('durations'))),
            ('qa', lambda t: shown(t.get('qa')) and t['qa'].get('available') is True, lambda t: st(t.get('qa'))),
            ('detours', lambda t: shown(t.get('detours')) and bool(self.tp_branches(t)), lambda t: st(t.get('detours'))),
            ('offline', lambda t: shown(feat(t, 'offline')), lambda t: st(feat(t, 'offline'))),
        ]

    def info_tour_links(self, tours):
        links = [f'<a href="{self.href("tour", t["id"])}">{_esc(self.L(t["title"]))}</a>' for t in tours[:3]]
        rest = len(tours) - len(links)
        return self.f.join(links + ([_esc(self.ui('how.f.more', n=rest))] if rest > 0 else []), self.loc)

    def info_tour_features(self):
        """Confirmed on every tour on sale (2+): "On every tour on sale today"; confirmed: "On <tours>"; provisional:
        "Planned for <tours> · not yet confirmed"; otherwise "Not confirmed for the tours on sale today"."""
        sale = self.info_on_sale()
        icons = {'preview': 'icons/feature-pace.svg', 'companion': 'icons/feature-stops-stories.svg', 'modes': 'icons/feature-pace.svg',
                 'qa': 'icons/feature-qa.svg', 'detours': 'icons/feature-detours.svg', 'offline': 'icons/feature-offline.svg'}
        out = []
        for key, has, state in self.info_feature_tests():
            having = [t for t in sale if has(t)]
            confirmed = [t for t in having if state(t) == 'confirmed']
            planned = [t for t in having if state(t) != 'confirmed']
            parts = []
            if not sale:
                cls, parts = 'none', [_esc(self.ui('how.f.nothing'))]
            elif not having:
                cls, parts = 'off', [_esc(self.ui('how.f.off'))]
            else:
                cls = 'on' if confirmed else 'planned'
                if confirmed:
                    parts.append(_esc(self.ui('how.f.on_all')) if len(confirmed) == len(sale) > 1
                                 else _esc(self.ui('how.f.on', tours='\x00')).replace('\x00', self.info_tour_links(confirmed)))
                if planned:
                    parts.append(_esc(self.ui('how.f.planned', tours='\x00')).replace('\x00', self.info_tour_links(planned)))
            icon = self.cat.media_path(icons[key])
            svg = icon.read_text(encoding='utf-8').strip() if icon else ''
            status = '<br>'.join(parts)
            out.append(f'<li class="hw-card hw-feat is-{cls}" data-feature="{key}"><span class="hw-feat-ico" aria-hidden="true">{svg}</span>'
                       f'<h3>{_esc(self.ui(f"how.f.{key}.t"))}</h3><p>{_esc(self.ui(f"how.f.{key}.d"))}</p>'
                       f'<p class="mono hw-feat-on">{status}</p></li>')
        return ''.join(out)

    def info_directive(self, part, args, p):
        if part == 'tour_features':
            return self.info_tour_features()
        raise KeyError(f'unknown info part {part!r}')
