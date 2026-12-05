"""Task 09: the individual tour page (hero, purchase ticket, modes, route, itinerary, detours, features, practical
information, generated FAQs, related tours, final action and the phone conversion bar).

Every value comes from the tour record and the records it references; nothing here knows a product fact. A section that
has nothing true to say returns '' and its [[hg:if:tp_*]] block disappears. Proposed values are only ever rendered in the
handoff demonstration dataset (cat.demo_proposed) and always carry a visible "Proposed" marker there.
"""
import math, re


def _esc(s):
    s = re.sub(r'&(?=#?\w+;)', '&amp;', str(s))
    return s.replace('<', '&lt;').replace('>', '&gt;')


def _attr(s):
    return _esc(s).replace('"', '&quot;')


CHECK = ('<svg class="tp-ico" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"></path></svg>')


class TourPage:
    # ------------------------------------------------------------------------------------------------ settings
    def tp_cfg(self, key, default):
        return (self.cat.site.get('tour_page') or {}).get(key, default)

    def tp_shown(self, v):
        return isinstance(v, dict) and v.get('status') in self.cat.shown_states

    def tp_prop(self, *values):
        """The "Proposed" marker after a value whose state is proposed (handoff demonstration only)."""
        if any(isinstance(v, dict) and v.get('status') == 'proposed' for v in values):
            return f'<span class="tp-prop">{_esc(self.ui("tp.proposed"))}</span>'
        return ''

    # ------------------------------------------------------------------------------------------------ derived values
    def tp_modes(self, t):
        du = t.get('durations') or {}
        return du.get('modes') or [] if self.tp_shown(du) else []

    def tp_mode_name(self, m):
        return self.L(m['label']) if m.get('label') else self.ui('mode.' + m['id'])

    def tp_minutes(self, t):
        """Estimated experience minutes: per mode where given, otherwise the tour-level estimate."""
        du = t.get('durations') or {}
        if not self.tp_shown(du):
            return []
        own = [m['experience_minutes'] for m in du.get('modes', []) if m.get('experience_minutes')]
        if own and len(own) == len(du.get('modes', [])):
            return own
        return [du['experience_minutes']] if du.get('experience_minutes') else own

    def tp_duration(self, t):
        mins = self.tp_minutes(t)
        return self.f.minutes_range(min(mins), max(mins), self.loc) if mins else ''

    def tp_audio_len(self, au):
        """Measured narration length: '58 min', '54 min 08 s', '1 h 02'."""
        if not self.tp_shown(au):
            return ''
        if au.get('seconds') and self.f.U(self.loc):          # Task 11: locale units
            return self.f.audio(au['seconds'], self.loc)
        if au.get('seconds'):
            m, s = divmod(au['seconds'], 60)
            h, mm = divmod(m, 60)
            parts = ([f'{h} h'] if h else []) + ([f'{mm:02d} min' if h else f'{mm} min'] if mm or h else []) + ([f'{s:02d} s'] if s else [])
            return ' '.join(parts)
        return self.f.minutes(au['minutes'], self.loc)

    def tp_summary(self, t):
        sm = (t.get('route') or {}).get('summary')
        return sm if self.tp_shown(sm) else None

    def tp_counts(self, t):
        """Task 09.1 count definitions (CONTENT.md §19.5):
        stops        advertised main stops: core + flexible, + brief stops when route.micro_in_count
        micro_in     brief stops included in `stops`;  micro_out: brief stops on the route not counted
        optional     distinct stops on shown optional routes (detours, alternative ways), never in `stops`
        total        possible stops (stops + micro_out + optional), only when the record declares it
        stories      distinct editorial walking stories (story records); recordings: distinct audio files (declared)
        occurrences  story placements along the routes (a story told twice counts twice)"""
        k, sm = t['_counts'], self.tp_summary(t)
        shown_br = {b['id'] for b in self.tp_branches(t)}
        br_stops = {e['stop'] for b in (t.get('route') or {}).get('branches') or [] if b['id'] in shown_br for e in b.get('entries', []) if 'stop' in e}
        c = {'stops': k['stops'], 'flexible': k['flexible_stops'], 'micro_in': k['micro_counted'], 'micro_out': k['micro_stops'] - k['micro_counted'],
             'optional': len(br_stops), 'total': None, 'stories': k['stories_unique'], 'recordings': None,
             'occurrences': k['story_occurrences'], 'positioned': bool(t['_stories']), 'incomplete': False,
             'core_stops': k['core_stops'], 'flexible_stops': k['flexible_stops'], 'micro_stops': k['micro_stops']}
        if sm:
            if sm.get('core_stops', 0) > k['stops']:
                c['incomplete'] = True          # entries list only some of the declared stops
                c['stops'] = sm['core_stops']
                c['micro_in'] = sm.get('micro_stops', 0) if (t.get('route') or {}).get('micro_in_count') else 0
                c['micro_out'] = 0 if (t.get('route') or {}).get('micro_in_count') else sm.get('micro_stops', 0)
            if 'optional_stops' in sm:
                c['optional'] = sm['optional_stops']
            if 'total_stops' in sm:
                c['total'] = sm['total_stops']
            if 'stories_unique' in sm:
                c['stories'] = sm['stories_unique']
            elif 'recordings_unique' in sm and not k['stories_unique']:
                c['stories'] = 0                # recordings are not editorial stories: never shown as "N stories"
            if 'recordings_unique' in sm:
                c['recordings'] = sm['recordings_unique']
            if 'story_occurrences' in sm:
                c['occurrences'] = sm['story_occurrences']
        return c

    def tp_branches(self, t, kind=None):
        r = t.get('route') or {}
        if not self.tp_shown(r):
            return []
        out = []
        for b in r.get('branches') or []:
            if kind and b['kind'] != kind:
                continue
            if b['kind'] == 'detour' and not self.tp_shown(t.get('detours')):
                continue           # unconfirmed detours stay off the page (the former "3 detours" claim, C5)
            out.append(b)
        return out

    def tp_available(self, t):
        return t['availability'] == 'available'

    def tp_priced(self, t):
        com = t.get('commercial') or {}
        return com.get('price_status') == 'announced' and self.tp_shown(com)

    def tp_can_buy(self, t):
        """A purchase action only for a tour on sale with an announced price (or a deliberately free tour)."""
        return self.tp_available(t) and self.tp_priced(t)

    def tp_preview_n(self, t):
        pv = t.get('preview') or {}
        return pv.get('stops', 0) if self.tp_shown(pv) else 0

    def tp_devices(self, t):
        ent = (t.get('commercial') or {}).get('entitlement') or {}
        return ent.get('devices') if self.tp_priced(t) else None

    def tp_free(self, t):
        com = t.get('commercial') or {}
        return bool(com.get('free')) and com.get('price', {}).get('amount_minor') == 0

    def tp_app_href(self, t):
        """The development-stage download page, with the stable website tour id as context (no app deep link exists)."""
        return f'{self.cat.static_link("PM-GetApp")}?tour={t["slug"]}'

    def tp_city_href(self, t):
        return f'{self.cat.static_link("PM-Tours")}?city={t["_dest"]["slug"]}'

    def tp_stop(self, sid):
        return self.cat.get('stop', sid)

    def tp_has_listen(self, t):
        return bool(self.tp_sample(t)) or bool((t.get('demo') or {}).get('sentences'))

    def tp_sample(self, t):
        smp = t.get('audio_sample')
        return smp if self.tp_shown(smp) and smp.get('src') else None

    # ================================================================================================ HERO
    def tp_kicker(self, t):
        d = t['_dest']
        themes = ' · '.join(self.L(self.cat.get('theme', x)['name']) for x in t['themes'])
        if d.get('_page'):      # the breadcrumb row already links to the destination ("Explore Vienna →")
            return f'<p class="mono tp-kicker">{_esc(self.ui("tp.kicker.theme", themes=themes))}</p>'
        return f'<p class="mono tp-kicker">{_esc(self.ui("tp.kicker.city", city=self.L(d["name"]), themes=themes))}</p>'

    def tp_facts(self, t):
        rows, c = [], self.tp_counts(t)
        du = t.get('durations')
        if self.tp_minutes(t):
            rows.append(('tp.fact.time', self.tp_duration(t), du))
        r = t.get('route') or {}
        if t['_stops'] or c['incomplete']:
            rows.append(('tp.fact.stops', str(c['stops']), self.tp_summary(t) or r))
        if self.tp_shown(t.get('distance')):
            rows.append(('tp.fact.distance', self.tour_view(t, 'distance'), t['distance']))
        if self.tp_shown(t.get('narration')):
            rows.append(('tp.fact.narration', self.tour_view(t, 'languages'), t['narration']))
        if not rows:
            return ''
        return ('<dl class="tc-facts tp-facts">' + ''.join(
            f'<div><dt>{_esc(self.ui(k))}</dt><dd>{_esc(v)}{self.tp_prop(src)}</dd></div>' for k, v, src in rows) + '</dl>')

    # ================================================================================================ PURCHASE
    def tp_cta(self, t, place='hero'):
        """The primary action: the actual preview count where configured; never an action for a tour not on sale."""
        if not self.tp_can_buy(t):
            return ''
        n = self.tp_preview_n(t)
        label = self.ui('tp.cta.try', n=n) if n else self.ui('tp.cta.get_app')
        if place == 'bar':
            label = self.ui('tp.bar.try', n=n) if n else self.ui('tp.cta.get_app')
        return f'<a class="btn btn-red" href="{self.tp_app_href(t)}" data-tp-cta="{place}">{_esc(label)}</a>'

    def tp_price_html(self, t):
        com = t['commercial']
        if self.tp_free(t):
            return f'<p class="tp-price"><b class="price-free">{_esc(self.ui("tp.price.free"))}</b></p>'
        out = f'<p class="tp-price"><b>{_esc(self.tour_view(t, "price"))}</b>'
        ref = com.get('reference_price')
        if ref and ref.get('display', True):          # unchanged rule: display: false keeps the comparison price hidden
            out += (f'<s><span class="sr">{_esc(self.ui("price.reference." + ref["kind"]))}</span>'
                    f'{_esc(self.tour_view(t, "reference_price"))}</s>')
            promo = com.get('promotion') or {}
            if promo.get('label') and promo.get('display', True):
                out += f'<span class="tp-promo">{_esc(self.cat.ui["price.promotion"][promo["label"]][self.loc])}</span>'
        return out + self.tp_prop(com) + '</p>'

    def tp_purchase(self, t):
        """The purchase ticket (hero): what one purchase covers, the free preview, availability and the action."""
        com = t.get('commercial') or {}
        terms, acts = [], []
        if t['availability'] == 'temporarily_unavailable':     # the announced price stays visible, with no action
            kick = self.ui('tp.buy.k.unavailable')
            price = (self.tp_price_html(t).replace('class="tp-price"', 'class="tp-price is-off"') if self.tp_priced(t) else '') + \
                f'<p class="tp-state">{_esc(self.ui("tp.buy.unavailable"))}</p>'
            acts.append(f'<a class="btn btn-line" href="{self.tp_city_href(t)}">{_esc(self.ui("tp.cta.city", name=self.L(t["_dest"]["name"])))}</a>')
        elif t['availability'] == 'coming_soon':
            kick, price = self.ui('status.coming_soon'), f'<p class="tp-state">{_esc(self.ui("tp.buy.soon"))}</p>'
        elif not self.tp_priced(t):
            kick = self.ui('tp.buy.k.price')
            price = f'<p class="tp-state">{_esc(self.ui("tp.buy.unannounced"))}{self.tp_prop(com)}</p>'
        else:
            kick = self.ui('tp.buy.k.free' if self.tp_free(t) else 'tp.buy.k.tour')
            price = self.tp_price_html(t)
            if self.tp_free(t):
                terms.append(self.ui('tp.buy.free_tour'))
            dev = self.tp_devices(t)
            if dev:
                terms.append(self.ui('tp.buy.devices', n=dev))
            n = self.tp_preview_n(t)
            if n and not self.tp_free(t):
                terms.append(self.ui('tp.buy.preview', n=n, price=self.tour_view(t, 'price')))
            acts.append(self.tp_cta(t))
        if self.tp_available(t):
            sec = ('#listen', 'tp.cta.listen') if self.tp_has_listen(t) else ('#route', 'tp.cta.route')
            acts.append(f'<a class="btn btn-line" href="{sec[0]}">{_esc(self.ui(sec[1]))}</a>')
        ul = ('<ul class="tp-terms">' + ''.join(f'<li>{CHECK}<span>{_esc(x)}</span></li>' for x in terms) + '</ul>') if terms else ''
        return (f'<div class="tp-buy" id="buy"><div class="wavy tp-ticket"><div class="wavy-in tp-ticket-in">'
                f'<h2 class="mono tp-buy-k">{_esc(kick)}</h2>{price}{ul}'
                f'<div class="tp-acts">{"".join(acts)}</div></div></div></div>')

    def tp_bar(self, t):
        """Phone conversion bar: price and one action, only for a tour that can be bought (tour-page.js shows it once the
        purchase ticket has scrolled away and hides it again before the final action and the footer)."""
        if not self.tp_can_buy(t):
            return ''
        n = self.tp_preview_n(t)
        sub = self.ui('tp.bar.sub', n=n) if n and not self.tp_free(t) else self.ui('tp.bar.sub_none', n=self.tp_devices(t) or 1)
        price = self.ui('tp.price.free') if self.tp_free(t) else self.tour_view(t, 'price')
        return (f'<div class="{{{{barCls}}}}" id="tp-bar" inert="{{{{barOff}}}}" aria-hidden="{{{{barHidden}}}}" role="region" '
                f'aria-label="{_attr(self.ui("tp.bar.label", title=self.L(t["title"])))}"><div class="tp-bar-in">'
                f'<p class="tp-bar-p"><b>{_esc(price)}</b><span>{_esc(sub)}</span></p>{self.tp_cta(t, "bar")}</div></div>')

    def tp_stamp(self, t):
        """The tour's stamp (its own art, else its destination's, else the generic artwork); the issue line only when known."""
        if t.get('issued'):
            return self.tour_stamp(t)
        art = self.stamp_art(self.art(t))
        return (f'<div class="tc-stamp"><div class="stamp"><div class="stamp-in"><div class="stamp-art">{art}</div>'
                f'<div class="stamp-row"><span class="stamp-name">{_esc(self.L(t["title"]))}</span></div></div></div></div>')

    # ================================================================================================ HIGHLIGHTS
    def tp_highlights(self, t):
        hs = t.get('highlights') or []
        return ''.join(f'<li class="tp-hl"><h3>{_esc(self.L(h["title"]))}</h3><p>{_esc(self.fill(self.L(h["text"]), tour=t))}</p></li>' for h in hs)

    # ================================================================================================ LISTEN
    def tp_listen_type(self, t):
        """device (speech synthesis demo) | recorded (from this tour) | representative (not from this tour) | test (fixtures)."""
        smp = self.tp_sample(t)
        return smp['kind'] if smp else 'device'

    def tp_listen_kind(self, t):
        return 'tp.listen.kind.' + self.tp_listen_type(t)

    def tp_sample_player(self, t):
        smp = self.tp_sample(t)
        if not smp:
            return ''
        src = '/assets/audio/' + smp['src'].split('/')[-1]
        title = self.L(smp['title']) if smp.get('title') else self.L(t['title'])
        dur = smp.get('duration_seconds') or 0      # 0: the player shows elapsed time only, unless the file reports its length
        tr = ''
        if smp.get('transcript'):
            tr = (f'<details class="tp-tr"><summary>{_esc(self.ui("tp.listen.transcript"))}</summary>'
                  f'<p>{_esc(self.L(smp["transcript"]))}</p></details>')
        return (f'<div class="tp-player" data-dur="{dur}"><audio id="tp-audio" preload="metadata" src="{src}"></audio>'
                f'<button type="button" class="hw-play tp-play" aria-label="{{{{smpLabel}}}}" onClick="{{{{smpToggle}}}}">'
                f'<sc-if value="{{{{smpPlaying}}}}" hint-placeholder-val="{{{{ false }}}}"><svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"></rect><rect x="14" y="5" width="4" height="14" rx="1"></rect></svg></sc-if>'
                f'<sc-if value="{{{{smpPaused}}}}" hint-placeholder-val="{{{{ true }}}}"><svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"></path></svg></sc-if></button>'
                f'<div class="tp-pl-body"><span class="mono tp-pl-k">{_esc(self.ui(self.tp_listen_kind(t)))}</span><b class="tp-pl-t">{_esc(title)}</b>'
                f'<div class="np-bar tp-pl-bar" role="progressbar" aria-label="{_attr(self.ui("tp.listen.progress"))}" aria-valuemin="0" aria-valuemax="100" '
                f'aria-valuenow="{{{{smpPct}}}}" aria-valuetext="{{{{smpText}}}}"><i style="width: {{{{smpPct}}}}%;"></i></div>'
                f'<span class="mono tp-pl-time">{{{{smpTime}}}}</span></div><p class="sr" role="status">{{{{smpStatus}}}}</p></div>{tr}')

    def tp_listen_note(self, t):
        n = self.tp_preview_n(t)
        if n and self.tp_can_buy(t):
            return self.ui('tp.listen.preview', n=n)
        return self.ui('tp.listen.no_preview') if self.tp_available(t) else ''

    # ================================================================================================ MODES
    def tp_has_modes(self, t):
        """The mode section is meaningful with several modes, or one mode with a description or a measured length."""
        ms = self.tp_modes(t)
        return len(ms) > 1 or any(m.get('description') or self.tp_audio_len(m.get('audio')) for m in ms)

    def tp_modes_html(self, t):
        ms, du = self.tp_modes(t), t.get('durations')
        audio = any(self.tp_audio_len(m.get('audio')) for m in ms)
        total = du.get('experience_minutes')
        rows = ''
        for m in ms:
            mins = m.get('experience_minutes')
            est = self.f.minutes(mins, self.loc) if mins else ''
            au = self.tp_audio_len(m.get('audio'))
            desc = f'<span class="tp-md">{_esc(self.L(m["description"]))}</span>' if m.get('description') else ''
            cells = f'<th scope="row"><b>{_esc(self.tp_mode_name(m))}</b>{desc}</th>'
            if any(x.get('experience_minutes') for x in ms):
                cells += f'<td data-l="{_attr(self.ui("tp.modes.col.time"))}">{_esc(est) or "–"}{self.tp_prop(du) if est else ""}</td>'
            if audio:
                cells += f'<td data-l="{_attr(self.ui("tp.modes.col.audio"))}">{_esc(au) or "–"}{self.tp_prop(m.get("audio")) if au else ""}</td>'
            rows += f'<tr>{cells}</tr>'
        head = f'<th scope="col">{_esc(self.ui("tp.modes.col.mode"))}</th>'
        if any(x.get('experience_minutes') for x in ms):
            head += f'<th scope="col">{_esc(self.ui("tp.modes.col.time"))}</th>'
        if audio:
            head += f'<th scope="col">{_esc(self.ui("tp.modes.col.audio"))}</th>'
        notes = []
        if any(x.get('experience_minutes') for x in ms):
            notes.append(self.ui('tp.modes.note.time'))
        elif total:
            notes.append(self.ui('tp.modes.note.total', time=self.f.minutes(total, self.loc)))
        if audio:
            notes.append(self.ui('tp.modes.note.audio'))
        note = ''.join(f'<p class="tp-note">{_esc(x)}</p>' for x in notes)
        return f'<table class="tp-modes"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>{note}'

    # ================================================================================================ ROUTE
    def tp_route_lead(self, t):
        if not t['_stops'] and not self.tp_counts(t)['incomplete']:
            return ''
        a, b = self.end_stop(t, False), self.end_stop(t, True)
        if t['route']['type'] == 'circular':
            return self.ui('tp.route.lead.circular', start=self.L(a['name']))
        return self.ui('tp.route.lead', start=self.L(a['name']), end=self.L(b['name']))

    def tp_route_meta(self, t):
        """Route facts not already in the hero or the heading: route type, brief stops, stories or recordings,
        optional stops, detours, possible stops."""
        c, sm, items = self.tp_counts(t), self.tp_summary(t), []
        items.append((self.ui('tp.route.type.' + t['route']['type']), ''))
        if c['micro_in']:
            items.append((self.ui('tp.route.micro_in', n=c['micro_in']), self.tp_prop(sm)))
        if c['micro_out']:
            items.append((self.ui('tp.route.micro_out', n=c['micro_out']), ''))
        if c['stories']:
            items.append((self.ui('tp.route.stories', n=c['stories']), ''))
        if c['recordings']:
            key = 'tp.route.recordings_at' if c['occurrences'] and c['occurrences'] != c['recordings'] else 'tp.route.recordings'
            items.append((self.ui(key, n=c['recordings'], m=c['occurrences']), self.tp_prop(sm)))
        if c['optional']:
            items.append((self.ui('tp.route.optional', n=c['optional']), self.tp_prop(sm) if sm and 'optional_stops' in sm else ''))
        det = len(self.tp_branches(t, 'detour'))
        if det:
            items.append((self.ui('tp.route.detours', n=det), self.tp_prop(t.get('detours'))))
        if c['total']:
            items.append((self.ui('tp.route.total', n=c['total']), self.tp_prop(sm)))
        return '<ul class="tp-meta">' + ''.join(f'<li>{_esc(x)}{m}</li>' for x, m in items) + '</ul>'

    # ---- map (only from coordinates in the records; no tiles, no streets drawn that the data does not hold) ----------
    def tp_geo(self, t):
        stops = [self.tp_stop(s) for s in t['_stops']]
        if not stops or self.tp_counts(t)['incomplete']:
            return None
        pts = []
        for s in stops:
            co = s.get('coordinates') or {}
            if co.get('status') == 'unknown' or not isinstance(co.get('lat'), (int, float)):
                return None
            pts.append((co['lat'], co['lng']))
        return pts

    def tp_map(self, t):
        pts = self.tp_geo(t)
        if not pts:
            return ''
        r = t['route']
        geo = r.get('geometry') if self.tp_shown(r.get('geometry')) else None
        extra = []
        for b in self.tp_branches(t):
            for e in b.get('entries', []):
                if 'stop' in e:
                    co = (self.tp_stop(e['stop']).get('coordinates') or {})
                    if isinstance(co.get('lat'), (int, float)):
                        extra.append((co['lat'], co['lng'], b))
        allp = pts + [(a, b) for a, b, _ in extra] + ([tuple(p) for p in geo['core']] if geo else [])
        if geo:
            for line in (geo.get('branches') or {}).values():
                allp += [tuple(p) for p in line]
        lat0 = sum(p[0] for p in allp) / len(allp)
        kx = math.cos(math.radians(lat0))
        xs, ys = [p[1] * kx for p in allp], [-p[0] for p in allp]
        W, H, pad = 640, 400, 36
        sx, sy = (max(xs) - min(xs)) or 1e-9, (max(ys) - min(ys)) or 1e-9
        k = min((W - 2 * pad) / sx, (H - 2 * pad) / sy)
        ox, oy = (W - k * sx) / 2, (H - k * sy) / 2
        P = lambda lat, lng: (round(ox + (lng * kx - min(xs)) * k, 1), round(oy + (-lat - min(ys)) * k, 1))
        path = lambda seq: 'M' + ' L'.join(f'{x} {y}' for x, y in (P(a, b) for a, b in seq))
        svg = ''
        if geo:
            for bid, line in (geo.get('branches') or {}).items():
                svg += f'<path class="tp-map-br" d="{path(line)}"></path>'
            svg += f'<path class="tp-map-core" d="{path(geo["core"])}"></path>'
        else:
            svg += f'<path class="tp-map-join" d="{path(pts)}"></path>'
        for a, b, _ in extra:
            x, y = P(a, b)
            svg += f'<circle class="tp-map-opt" cx="{x}" cy="{y}" r="7"></circle>'
        for i, (a, b) in enumerate(pts):
            x, y = P(a, b)
            svg += f'<g class="tp-map-stop"><circle cx="{x}" cy="{y}" r="11"></circle><text x="{x}" y="{y + 4}" text-anchor="middle">{i + 1}</text></g>'
        label = self.ui('tp.map.label', n=len(pts), start=self.L(self.end_stop(t, False)['name']), end=self.L(self.end_stop(t, True)['name']))
        key = []
        key.append(('tp-k-core', self.ui('tp.map.key.core' if geo else 'tp.map.key.join')))
        if extra or (geo and geo.get('branches')):
            key.append(('tp-k-opt', self.ui('tp.map.key.optional')))
        keys = ''.join(f'<li><i class="{c}" aria-hidden="true"></i>{_esc(x)}</li>' for c, x in key)
        cap = self.ui('tp.map.caption.geometry' if geo else 'tp.map.caption.points')
        return (f'<figure class="tp-map"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{_attr(label)}">{svg}</svg>'
                f'<figcaption><ul class="tp-map-key">{keys}</ul><span>{_esc(cap)}{self.tp_prop(geo)}</span></figcaption></figure>')

    # ---- itinerary --------------------------------------------------------------------------------------------------
    def tp_compact(self, t):
        """Long itineraries open as a short overview (script only; the whole list stays in the page)."""
        return len(t['_stops']) > self.tp_cfg('itinerary_compact_after', 8) and not self.tp_counts(t)['incomplete']

    REP_FIRST = 3      # overview: the first three stops, then a summary row, then the final stop

    def tp_itinerary(self, t):
        """The core route in walking order: numbered stops (core, flexible, and brief stops when counted), brief stops,
        walking stories between stops, and a pointer where an optional route leaves. Navigation entries are app data
        and never shown. Overview entries carry .it-rep; the summary row .it-more is shown only in the overview."""
        c = self.tp_counts(t)
        compact = self.tp_compact(t)
        free = self.tp_preview_n(t) if self.tp_available(t) else 0
        branches_at = {}
        for b in self.tp_branches(t):
            if b.get('leaves'):
                branches_at.setdefault(b['leaves'], []).append(b)
        entries = t['route']['entries']
        if t['route']['type'] == 'circular' and len(entries) > 1 and entries[-1].get('stop') == entries[0].get('stop'):
            entries = entries[:-1]
        last = len(t['_stops'])
        out, pos = [], 0
        for e in entries:
            if 'navigation' in e:
                continue
            if 'stop' in e:
                s = self.tp_stop(e['stop'])
                role = e.get('role', 'core')
                counted = t['_numbers'].get(e.get('id')) is not None
                if role == 'micro' and not counted:
                    out.append(f'<li class="it-micro"><span class="it-dot" aria-hidden="true"></span><span class="it-name">{_esc(self.L(s["name"]))}</span>'
                               f'<span class="it-tag">{_esc(self.ui("tp.it.micro"))}</span></li>')
                else:
                    pos += 1
                    rep = ' it-rep' if pos <= self.REP_FIRST or pos == last else ''
                    num = f'{pos:02d}' if not c['incomplete'] else ''
                    tags = ''
                    if role == 'flexible':
                        tags += f'<span class="it-tag it-flex">{_esc(self.ui("tp.it.flexible"))}</span>'
                    if role == 'micro':
                        tags += f'<span class="it-tag">{_esc(self.ui("tp.it.micro"))}</span>'
                    if pos <= free:
                        tags += f'<span class="rt-free">{_esc(self.ui("route.free"))}</span>'
                    if c['incomplete']:
                        tags += f'<span class="it-tag">{_esc(self.ui("tp.it.start" if pos == 1 else "tp.it.finish"))}</span>'
                    cls = 'rt-stop it-stop' + (' is-flex' if role == 'flexible' else '') + (' is-micro' if role == 'micro' else '') + rep
                    out.append(f'<li class="{cls}" id="stop-{pos:02d}"><span class="rt-n">{num or "•"}</span>'
                               f'<span class="it-name">{_esc(self.L(s["name"]))}</span>{tags}</li>')
                    if c['incomplete'] and pos == 1:
                        more = c['stops'] - len(t['_stops'])
                        out.append(f'<li class="it-gap">{_esc(self.ui("tp.it.gap", n=more))}{self.tp_prop(self.tp_summary(t))}</li>')
                    if compact and pos == self.REP_FIRST:
                        out.append(self.tp_it_more(t, c))
                for b in branches_at.get(e.get('id'), []):
                    key = 'tp.it.detour' if b['kind'] == 'detour' else 'tp.it.alternative'
                    out.append(f'<li class="it-branch"><a href="#branch-{b["id"]}"><span class="it-tag">{_esc(self.ui(key))}</span>'
                               f'<span>{_esc(self.tp_branch_title(t, b))}</span></a></li>')
            elif 'story' in e:
                s = self.cat.get('story', e['story'])
                ex = f'<p class="it-ex">{_esc(self.L(s["excerpt"]))}</p>' if s.get('excerpt') else ''
                out.append(f'<li class="rt-story it-story" id="story-{pos:02d}-{pos + 1:02d}"><span class="sr">{_esc(self.ui("route.story_sr"))}</span>'
                           f'<span class="hand">{_esc(self.story_label(s))}</span>{ex}</li>')
        cls = 'it' + (' it-long' if len(t['_stops']) > 8 else '')
        return f'<ol class="{cls}" id="itinerary">' + ''.join(out) + '</ol>'

    def tp_it_more(self, t, c):
        """The overview's summary row: what the collapsed part holds (stops between, walking stories, brief stops)."""
        hidden = len(t['_stops']) - self.REP_FIRST - 1
        parts = [self.ui('tp.it.more.stops', n=hidden)]
        if len(t['_stories']):
            parts.append(self.ui('tp.it.more.stories', n=len({x[0] for x in t['_stories']})))
        if c['micro_out']:
            parts.append(self.ui('tp.it.more.micro', n=c['micro_out']))
        return f'<li class="it-more"><span class="it-more-d" aria-hidden="true">⋮</span><span>{_esc(self.f.join(parts, self.loc))}</span></li>'

    def tp_it_button(self, t):
        return self.ui('tp.it.show_all', n=len(t['_stops']))

    def tp_legend(self, t):
        c, keys = self.tp_counts(t), [('it-k-stop', 'tp.it.key.stop')]
        if c['flexible']:
            keys.append(('it-k-flex', 'tp.it.key.flexible'))
        if c['micro_out'] and not c['incomplete']:
            keys.append(('it-k-micro', 'tp.it.key.micro'))
        if c['micro_in']:
            keys.append(('it-k-micro', 'tp.it.key.micro_in'))
        if t['_stories']:
            keys.append(('it-k-story', 'tp.it.key.story'))
        if any(b.get('leaves') for b in self.tp_branches(t)):
            keys.append(('it-k-branch', 'tp.it.key.branch'))
        if len(keys) == 1:
            return ''
        return '<ul class="it-legend">' + ''.join(f'<li><i class="{k}" aria-hidden="true"></i>{_esc(self.ui(x))}</li>' for k, x in keys) + '</ul>'

    # ================================================================================================ DETOURS
    def tp_branch_title(self, t, b):
        if b.get('title'):
            return self.L(b['title'])
        a, z = self.tp_stop(t['_entries'][b['leaves']]['stop']), self.tp_stop(t['_entries'][b['rejoins']]['stop'])
        return self.ui('tp.br.between', a=self.L(a['name']), b=self.L(z['name']))

    def tp_branch_cards(self, t):
        core_stories = {e['story'] for e in t['route']['entries'] if 'story' in e}
        out = []
        for b in self.tp_branches(t):
            rows = []
            if b.get('leaves'):
                la, rj = t['_entries'][b['leaves']], t['_entries'][b['rejoins']]
                na, nr = t['_numbers'].get(b['leaves']), t['_numbers'].get(b['rejoins'])
                name = lambda e, n: (f'{n:02d} ' if n else '') + self.L(self.tp_stop(e['stop'])['name'])
                if b['leaves'] == b['rejoins']:
                    rows.append(('tp.br.from_back', name(la, na)))
                else:
                    rows.append(('tp.br.leaves', name(la, na)))
                    rows.append(('tp.br.rejoins', name(rj, nr)))
            else:
                rows.append(('tp.br.where', self.ui('tp.br.where_unknown')))
            stops = [self.L(self.tp_stop(e['stop'])['name']) for e in b.get('entries', []) if 'stop' in e]
            if stops:
                rows.append(('tp.br.stops', self.f.join(stops, self.loc, 'comma')))
            stories = []
            for e in b.get('entries', []):
                if 'story' in e:
                    s = self.cat.get('story', e['story'])
                    lab = self.story_label(s)
                    if e['story'] in core_stories:
                        lab = self.ui('tp.br.story_also', title=lab)
                    stories.append(lab)
            if stories:
                rows.append(('tp.br.stories', '; '.join(stories)))
            extras = []
            for k, key in (('extra_metres', 'tp.br.metres'), ('extra_minutes', 'tp.br.minutes')):
                v = b.get(k)
                if self.tp_shown(v):
                    val = self.f.distance(v['value'], self.loc) if k == 'extra_metres' else self.f.minutes(v['value'], self.loc)
                    extras.append(f'<li>{_esc(self.ui(key, v=val))}{self.tp_prop(v)}</li>')
            kind = self.ui('tp.br.kind.' + b['kind'])
            summ = f'<p>{_esc(self.L(b["summary"]))}</p>' if b.get('summary') else ''
            dl = ''.join(f'<div><dt>{_esc(self.ui(k))}</dt><dd>{_esc(v)}</dd></div>' for k, v in rows)
            ex = f'<ul class="tp-br-x">{"".join(extras)}</ul>' if extras else ''
            out.append(f'<li class="tp-br tp-br-{b["kind"]}" id="branch-{b["id"]}"><span class="pill tp-br-k">{_esc(kind)}</span>'
                       f'<h3>{_esc(self.tp_branch_title(t, b))}</h3>{summ}{ex}<dl class="tp-br-dl">{dl}</dl></li>')
        return '<ul class="tp-brs">' + ''.join(out) + '</ul>'

    def tp_branch_note(self, t):
        c = self.tp_counts(t)
        if not self.tp_branches(t, 'detour'):
            return self.ui('tp.br.note.alt')
        return self.ui('tp.br.note', n=c['stops'])

    # ================================================================================================ FEATURES
    # Features the page already shows in their own sections (route + itinerary, modes, optional routes), so they are
    # not repeated as feature cards (Task 09.1 §2). Their generators stay available for other surfaces.
    COVERED = ('stops-stories', 'pace', 'detours')

    def tp_feature_ok(self, t, fo):
        feat = self.cat.get('feature', fo['id'])
        if not self.tp_shown(fo) or feat.get('included') is False:
            return False
        need = feat.get('requires')
        if need == 'confirmed_detours' and not self.tp_branches(t, 'detour'):
            return False
        if need == 'durations' and not self.tp_modes(t):
            return False
        if need == 'qa' and not ((t.get('qa') or {}).get('status') == 'confirmed' and t['qa'].get('available') is True):
            return False          # conversational questions only where confirmed for this tour
        return True

    def tp_features(self, t):
        """Configured features (status shown, requirement met) that no other section of the page states. Wording says
        only what the feature itself establishes: offline = audio without a connection (no map claim); GPS = a stop's
        story starts on arrival (no "start anywhere")."""
        items = []
        for fo in t.get('features', []):
            if fo['id'] in self.COVERED or not self.tp_feature_ok(t, fo):
                continue
            feat = self.cat.get('feature', fo['id'])
            items.append(f'<li>{self.stamp_art(feat["icon"])}<div><h3>{_esc(self.ui(f"tp.feature.{fo['id']}.title"))}</h3>'
                         f'<p>{_esc(self.ui(f"tp.feature.{fo['id']}.text"))}{self.tp_prop(fo)}</p></div></li>')
        return '<ul class="inc tp-inc">' + ''.join(items) + '</ul>' if items else ''

    def tp_has_feature(self, t, fid):
        return any(fo['id'] == fid and self.tp_feature_ok(t, fo) for fo in t.get('features', []))

    # ================================================================================================ PRACTICAL
    PRACTICAL = ('tickets', 'setting', 'terrain', 'steps', 'accessibility', 'preparation', 'connectivity')

    def tp_practical(self, t):
        rows = []
        if t['_stops'] or self.tp_counts(t)['incomplete']:
            a, b = self.end_stop(t, False), self.end_stop(t, True)
            start = self.L(a['location']) if a.get('location') else self.L(a['name'])
            start = start[:1].upper() + start[1:]
            rows.append(('tp.pr.start', start))
            if a.get('access'):
                acc = self.L(a['access'])
                rows.append(('tp.pr.access', acc[:1].upper() + acc[1:]))
            if t['route']['type'] == 'circular':
                rows.append(('tp.pr.end', self.ui('tp.pr.end_circular')))
            else:
                note = (t.get('practical') or {}).get('end_note')
                rows.append(('tp.pr.end', self.ui('route.end_note', name=self.L(b['name']), note=self.L(note)) if note else self.L(b['name'])))
        pr = t.get('practical') or {}
        for k in self.PRACTICAL:
            if pr.get(k):
                rows.append(('tp.pr.' + k, self.fill(self.L(pr[k]), tour=t)))
            elif k == 'accessibility':      # unknown stays unknown: never an assurance
                rows.append(('tp.pr.accessibility', self.ui('tp.pr.accessibility_unknown')))
        return '<dl class="know tp-know">' + ''.join(f'<div><dt class="mono">{_esc(self.ui(k))}</dt><dd>{_esc(v)}</dd></div>' for k, v in rows) + '</dl>'

    # ================================================================================================ FAQ
    FAQ_ORDER = ('buy', 'try', 'tickets', 'detours', 'time', 'start', 'end', 'languages', 'data')

    def tp_faq_candidates(self, t):
        """Every purchase question the record can answer (id → (question, answer)). Generation stays available for any
        tour; tp_faq_items decides which ones a page shows."""
        q, ui, c = {}, self.ui, self.tp_counts(t)
        if t['_stops'] or c['incomplete']:
            a = self.end_stop(t, False)
            where = self.L(a['location']) if a.get('location') else ui('route.at', name=self.L(a['name']))
            if a.get('access'):
                where = ui('tp.faq.start.access', where=where, access=self.L(a['access']))
            if (t.get('route') or {}).get('type') == 'circular':
                q['start'] = (ui('tp.faq.start_end.q'), ui('tp.faq.start_end.a', where=where))
            else:
                q['start'] = (ui('tp.faq.start.q'), ui('tp.faq.start.a', where=where))
                b = self.end_stop(t, True)
                note = (t.get('practical') or {}).get('end_note')
                q['end'] = (ui('tp.faq.end.q'), ui('tp.faq.end.a_note', name=self.L(b['name']), note=self.L(note)) if note
                            else ui('tp.faq.end.a', name=self.L(b['name'])))
        ms = self.tp_modes(t)
        if self.tp_minutes(t):
            if len(ms) > 1 and all(m.get('experience_minutes') for m in ms):
                times = self.f.join([ui('tp.faq.time.mode', mode=self.tp_mode_name(m), time=self.f.minutes(m['experience_minutes'], self.loc)) for m in ms], self.loc)
                q['time'] = (ui('tp.faq.time.q'), ui('tp.faq.time.a_modes', times=times))
            else:
                q['time'] = (ui('tp.faq.time.q'), ui('tp.faq.time.a', time=self.tp_duration(t)))
        if self.tp_can_buy(t):
            dev = self.tp_devices(t)
            stories = ui('tp.faq.buy.stories', n=c['stories']) if c['stories'] else ''
            key = 'tp.faq.buy.a_free' if self.tp_free(t) else 'tp.faq.buy.a'
            a = ui(key, price=self.tour_view(t, 'price') if not self.tp_free(t) else '', stops=ui('count.stops', n=c['stops']), stories=stories)
            if dev:
                a += ' ' + ui('tp.faq.buy.devices', n=dev)
            q['buy'] = (ui('tp.faq.buy.q'), a)
            pv = t.get('preview') or {}
            if self.tp_shown(pv) and not self.tp_free(t):
                n = pv.get('stops', 0)
                q['try'] = (ui('tp.faq.try.q'), ui('tp.faq.try.a', n=n) if n else ui('tp.faq.try.none'))
        if self.tp_shown(t.get('narration')):
            q['languages'] = (ui('tp.faq.lang.q'), ui('tp.faq.lang.a', langs=self.tour_view(t, 'languages_and')))
        det = len(self.tp_branches(t, 'detour'))
        if det:
            q['detours'] = (ui('tp.faq.detours.q'), ui('tp.faq.detours.a', n=det, stops=c['stops']))
        if (t.get('practical') or {}).get('tickets'):
            q['tickets'] = (ui('tp.faq.tickets.q'), self.L(t['practical']['tickets']))
        if any(fo['id'] == 'offline' and self.tp_shown(fo) for fo in t.get('features', [])):
            q['data'] = (ui('tp.faq.data.q'), ui('tp.feature.offline.text'))
        return q

    def tp_faq_covered(self, t):
        """Questions another section of the same page already answers (Task 09.1 §3)."""
        cov = set()
        if t['_stops'] or self.tp_counts(t)['incomplete']:
            cov |= {'start', 'end'}                       # practical section and route lead
        if self.tp_minutes(t):
            cov.add('time')                               # hero fact (and the modes table)
        if self.tp_shown(t.get('narration')):
            cov.add('languages')                          # hero fact
        if self.tp_has_feature(t, 'offline'):
            cov.add('data')                               # included features
        return cov

    def tp_faq_items(self, t):
        """The generated questions this page shows: genuine purchase uncertainties not answered elsewhere on the page,
        in site.tour_page.faq_order, at most site.tour_page.faq_max. The tour's authored questions follow."""
        cand, cov = self.tp_faq_candidates(t), self.tp_faq_covered(t)
        order = self.tp_cfg('faq_order', self.FAQ_ORDER)
        return [(k, *cand[k]) for k in order if k in cand and k not in cov][:self.tp_cfg('faq_max', 6)]

    def tp_faq(self, t):
        items = [{'q': {self.loc: qq}, 'a': {self.loc: aa}, '_id': i} for i, qq, aa in self.tp_faq_items(t)]
        authored = self.faqs_for('tour', t['id'])
        out = []
        for i, it in enumerate(items):
            o = ' open' if i == 0 else ''
            out.append(f'<details{o} data-faq="{it["_id"]}"><summary><span class="qn">{self.faq_no(i + 1)}</span><span class="qt">{_esc(it["q"][self.loc])}</span>'
                       f'<span class="pm-i" aria-hidden="true"></span></summary><p>{_esc(it["a"][self.loc])}</p></details>')
        return ''.join(out) + self.faq(authored, start=len(items) + 1, open_first=not items)

    def tp_has_faq(self, t):
        return bool(self.tp_faq_items(t) or self.faqs_for('tour', t['id']))

    # ================================================================================================ RELATED
    def tp_related_list(self, t):
        """Editorial selection first, then available tours in the same destination, then with a shared theme, then other
        available tours. Never the tour itself, drafts, archived, coming-soon or paused tours. Deterministic order."""
        ok = lambda x: x['id'] != t['id'] and x['publication'] == 'published' and x['availability'] == 'available' and x.get('_page')
        pool = [x for x in self.cat.tours if ok(x)]          # cat.tours is sorted by order, then id
        out = []
        for rid in t.get('related') or []:
            x = self.cat.get('tour', rid)
            if x is not None and ok(x) and x not in out:
                out.append(x)
        for test in (lambda x: x['destination'] == t['destination'], lambda x: set(x['themes']) & set(t['themes']), lambda x: True):
            out += [x for x in pool if test(x) and x not in out]
        return out[:self.tp_cfg('related_max', 3)]

    def tp_related(self, t):
        return ''.join(self.lc_card(x, i, bound=False) for i, x in enumerate(self.tp_related_list(t)))

    def tp_related_links(self, t):
        d = t['_dest']
        out = []
        if d.get('_page'):
            out.append(f'<a class="btn btn-line" href="{self.href("destination", d["id"])}">{_esc(self.ui("tp.rel.destination", name=self.L(d["name"])))}</a>')
        out.append(f'<a class="btn btn-line" href="{self.tp_city_href(t)}">{_esc(self.ui("tp.rel.city_tours", name=self.L(d["name"])))}</a>')
        return ''.join(out)

    # ================================================================================================ FINAL ACTION
    def tp_final(self, t):
        title = self.L(t['title'])
        if self.tp_can_buy(t):
            h = self.ui('tp.final.h', title=title)
            n = self.tp_preview_n(t)
            lead = self.ui('tp.final.lead_preview', n=n, price=self.tour_view(t, 'price')) if n and not self.tp_free(t) else (
                self.ui('tp.final.lead_free') if self.tp_free(t) else self.ui('tp.final.lead', price=self.tour_view(t, 'price')))
            acts = self.tp_cta(t, 'final') + f'<a class="btn btn-line" href="{self.cat.static_link("PM-Tours")}">{_esc(self.ui("tp.cta.other"))}</a>'
        else:
            h = self.ui('tp.final.h_unavailable' if t['availability'] == 'temporarily_unavailable' else 'tp.final.h_unpriced', title=title)
            lead = self.ui('tp.final.lead_unavailable' if t['availability'] == 'temporarily_unavailable' else 'tp.final.lead_unpriced')
            acts = (f'<a class="btn btn-red" href="{self.tp_city_href(t)}">{_esc(self.ui("tp.cta.city", name=self.L(t["_dest"]["name"])))}</a>'
                    f'<a class="btn btn-line" href="{self.cat.static_link("PM-Tours")}">{_esc(self.ui("tp.cta.other"))}</a>')
        return (f'<h2 id="final-h" class="serif d2">{_esc(h)}</h2><p class="lead">{_esc(lead)}</p>'
                f'<div class="btn-row tp-final-acts">{acts}</div>')

    # ================================================================================================ SCRIPT DATA
    def tp_js(self, t):
        import json
        smp = self.tp_sample(t)
        lab = {k: self.ui('tp.js.' + k) for k in ('play', 'pause', 'resume', 'playing', 'paused', 'ended', 'error', 'loading', 'of', 'it_hide')}
        lab['it_show'] = self.tp_it_button(t)
        lab['name'] = (self.L(smp['title']) if smp.get('title') else self.L(t['title'])) if smp else ''
        data = {'bar': self.tp_can_buy(t), 'sample': bool(smp), 'dur': (smp or {}).get('duration_seconds') or 0,
                'compact': self.tp_condition('compact', t), 'l': lab}
        return 'const TP = ' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ';'

    # ================================================================================================ DISPATCH
    def tp_directive(self, part, args, p):
        simple = {
            'kicker': self.tp_kicker, 'facts': self.tp_facts, 'purchase': self.tp_purchase, 'bar': self.tp_bar,
            'highlights': self.tp_highlights, 'player': self.tp_sample_player, 'modes': self.tp_modes_html,
            'route_meta': self.tp_route_meta, 'map': self.tp_map, 'itinerary': self.tp_itinerary, 'legend': self.tp_legend,
            'branches': self.tp_branch_cards, 'features': self.tp_features, 'practical': self.tp_practical, 'faq': self.tp_faq,
            'related': self.tp_related, 'related_links': self.tp_related_links, 'final': self.tp_final, 'js': self.tp_js,
            'stamp': self.tp_stamp}
        if part in simple:
            return simple[part](p)
        text = {
            'subtitle': lambda: self.L(p['subtitle']),
            'seo': lambda: self.fill(self.L(p['seo_description']), tour=p) if p.get('seo_description') else self.L(p['summary']),
            'description': lambda: self.tour_view(p, 'description'),
            'listen_kind': lambda: self.ui(self.tp_listen_kind(p)),
            'listen_h': lambda: self.ui('tp.listen.h.' + self.tp_listen_type(p)),
            'listen_lead': lambda: self.ui('tp.listen.lead.' + self.tp_listen_type(p)),
            'it_button': lambda: self.tp_it_button(p),
            'listen_note': lambda: self.tp_listen_note(p),
            'route_lead': lambda: self.tp_route_lead(p),
            'route_heading': lambda: self.tp_route_heading(p),
            'branch_note': lambda: self.tp_branch_note(p),
            'related_heading': lambda: self.ui('tp.rel.h', title=self.L(p['title'])),
        }
        if part in text:
            return _esc(text[part]())
        raise KeyError(f'unknown tour-page part {part!r}')

    def tp_route_heading(self, t):
        """Story coverage from the positions in route.entries: between every pair of stops, most, some, none. Unknown
        placement (only declared recordings) or an incomplete list: the neutral "Explore the route"."""
        c = self.tp_counts(t)
        n = len(t['_stops'])
        if c['incomplete'] or (not c['positioned'] and (c['recordings'] or c['stories'])):
            return self.ui('tp.route.heading.explore')
        if not c['positioned']:
            return self.ui('tp.route.heading.none', n=c['stops'])
        gaps = n if t['route']['type'] == 'circular' else n - 1
        covered = len({(a, b) for _, a, b in t['_stories'] if 0 < a})
        key = 'all' if covered >= gaps else ('most' if covered * 2 > gaps else 'some')
        return self.ui('tp.route.heading.' + key, n=c['stops'])

    def tp_condition(self, part, p):
        conds = {
            'subtitle': lambda: bool(p.get('subtitle')),
            'highlights': lambda: bool(p.get('highlights')),
            'listen': lambda: self.tp_has_listen(p),
            'sample': lambda: bool(self.tp_sample(p)),
            'device_demo': lambda: not self.tp_sample(p) and bool((p.get('demo') or {}).get('sentences')),
            'modes': lambda: self.tp_has_modes(p),
            'route': lambda: bool(p['_stops']) or self.tp_counts(p)['incomplete'],
            'map': lambda: bool(self.tp_geo(p)),
            'walk': lambda: self.tp_has_modes(p) or bool(self.tp_geo(p)),
            'compact': lambda: self.tp_compact(p),
            'branches': lambda: bool(self.tp_branches(p)),
            'features': lambda: bool(self.tp_features(p)),
            'faq': lambda: self.tp_has_faq(p),
            'related': lambda: bool(self.tp_related_list(p)),
            'bar': lambda: self.tp_can_buy(p),
            'proposed': lambda: bool(self.cat.demo_proposed),
        }
        if part not in conds:
            raise KeyError(f'unknown condition tp_{part}')
        return conds[part]()
