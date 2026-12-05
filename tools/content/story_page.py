"""Task 10: the Stories index (discovery cards with honest actions) and the generic story page (/stories/{slug}/).

A story is public in one of two ways (content/stories/*.json "visibility"):
  editorial  a reviewed article (article.status "approved", enough substance, sources) with its own page
  excerpt    the title and an optional short excerpt, on cards and in its tour's route; no page
  private    narration that stays in the app: never on a card, never a page, only its title inside its tour's route

Directives: [[hg:st:PART]] (story page and index parts); conditions: [[hg:if:st_PART]].
Every action on a card exists only when its target exists: "Read the story" needs a page, "Listen to a sample" needs a
shown audio file (no play icon without audio), "Discover the associated tour" needs a tour page that tells the story.
"""
import json
from html import escape as _esc


def _attr(s):
    return _esc(str(s), quote=True)


class StoryPage:
    # ------------------------------------------------------------------------------------------------ data
    def st_cfg(self):
        return self.cat.site.get('stories_index') or {}

    def st_in_locale(self, s):
        return not s.get('locales') or self.loc in s['locales']

    def st_public(self):
        """Public stories of published destinations in this locale: pinned (placement stories.index) first, then the
        rest in record order; stories that cannot be heard yet (coming soon) last."""
        dests = {d['id']: d for d in self.cat.destinations if d.get('publication') == 'published'}
        pool = [s for s in self.cat.stories if s.get('_public') and s.get('destination') in dests and self.st_in_locale(s)]
        pinned = []
        if 'stories.index' in self.cat.placements:
            ids = self.cat.placements['stories.index'].get('ids') or []
            pinned = [s for i in ids for s in pool if s['id'] == i]
        rest = [s for s in pool if s not in pinned]
        ordered = pinned + rest
        return ([s for s in ordered if s.get('availability', 'available') == 'available'] +
                [s for s in ordered if s.get('availability', 'available') != 'available'])

    def st_sample(self, s):
        smp = s.get('audio_sample')
        if not isinstance(smp, dict) or smp.get('status') not in self.cat.shown_states or not smp.get('src'):
            return None
        if smp.get('kind') == 'test' and self.cat.dataset == 'production':
            return None
        return smp

    def st_audio_url(self, smp):
        return '/assets/audio/' + smp['src'].split('/')[-1]

    def st_dest(self, s):
        return self.cat.get('destination', s['destination'])

    def st_tours(self, s, availability='available'):
        """One entry per tour (its first telling): a story told twice on one route is still one tour. Task 10.1: only
        tours that can be walked today are linked; a story is never linked to a tour that is coming soon or paused."""
        seen, out = set(), []
        for t, a, b in s.get('_tours') or []:
            if t.get('availability') != availability:
                continue
            if t['id'] not in seen:
                seen.add(t['id'])
                out.append((t, a, b))
        return out

    def st_upcoming(self, s):
        """Coming-soon tours that will tell the story (with or without a page): never linked."""
        return bool(s.get('_upcoming')) or bool(self.st_tours(s, 'coming_soon'))

    def st_tour_link(self, t, a, b):
        return self.href('tour', t['id'], f'#story-{a:02d}-{b:02d}')

    # ------------------------------------------------------------------------------------------------ index
    def st_actions(self, s, where='card'):
        acts = []
        if s.get('availability', 'available') != 'available':
            return f'<p class="stc-acts"><span class="pmc-soon">{_esc(self.ui("status.coming_soon"))}</span></p>'
        if s.get('_page'):
            acts.append(f'<a class="btn btn-line btn-sm" href="{self.href("story", s["id"])}">{_esc(self.ui("st.act.read"))}'
                        f'<span class="sr"> · {_esc(self.L(s["title"]))}</span></a>')
        smp = self.st_sample(s)
        if smp and where == 'card':
            acts.append(self.st_listen(s, smp, compact=True))
        tours = self.st_tours(s)
        if len(tours) == 1:
            t, a, b = tours[0]
            acts.append(f'<a class="stc-tour" href="{self.st_tour_link(t, a, b)}">{_esc(self.ui("st.act.tour"))}'
                        f'<span class="stc-tour-n">{_esc(self.L(t["title"]))}</span></a>')
        elif len(tours) > 1:
            links = ''.join(f'<li><a href="{self.st_tour_link(t, a, b)}">{_esc(self.L(t["title"]))}</a></li>' for t, a, b in tours)
            acts.append(f'<div class="stc-tours"><span class="stc-tours-h">{_esc(self.ui("st.act.tours", n=len(tours)))}</span><ul>{links}</ul></div>')
        if not tours and self.st_upcoming(s):
            acts.append(f'<span class="pmc-soon">{_esc(self.ui("st.act.upcoming"))}</span>')
        if not acts:
            return ''
        return '<div class="stc-acts">' + ''.join(acts) + '</div>'

    def st_listen(self, s, smp, compact=False):
        kind = _esc(self.ui('st.listen.kind.' + smp['kind']))
        src = self.st_audio_url(smp)
        lang = smp.get('language') or self.loc
        if compact:
            return (f'<details class="stc-listen"><summary><span class="stc-play" aria-hidden="true"></span>{_esc(self.ui("st.act.listen"))}'
                    f'<span class="sr"> · {_esc(self.L(s["title"]))}</span></summary>'
                    f'<audio controls preload="none" src="{src}" lang="{_attr(lang)}"></audio><p class="mono stc-kind">{kind}</p></details>')
        tr = smp.get('transcript')
        trh = (f'<details class="st-tr"><summary>{_esc(self.ui("tp.listen.transcript"))}</summary><p>{_esc(self.L(tr))}</p></details>'
               if tr else '')
        return (f'<div class="st-player"><p class="mono st-kind">{kind}</p>'
                f'<audio controls preload="none" src="{src}" lang="{_attr(lang)}"></audio>{trh}</div>')

    def st_card(self, s):
        d = self.st_dest(s)
        title = _esc(self.L(s['title']))
        art = media_or_icon(self, s)
        ex = s.get('excerpt')
        ex = f'<p class="stc-x">{_esc(self.L(ex))}</p>' if ex and self.L(ex) else ''
        soon = s.get('availability', 'available') != 'available'
        tag = _esc(self.L(d['name']))
        return (f'<li data-dest="{_attr(d["slug"])}"><article class="stamp stc{" stc-later" if soon else ""}" aria-labelledby="stc-{s["id"]}">'
                f'<div class="stamp-in">{art}<div class="stc-txt"><span class="mono stc-tag">{tag}</span>'
                f'<h3 class="hand stc-t" id="stc-{s["id"]}">{title}</h3>{ex}{self.st_actions(s)}</div></div></article></li>')

    def st_index_cards(self):
        return ''.join(self.st_card(s) for s in self.st_public())

    def st_filter_dests(self):
        stories = self.st_public()
        seen = []
        for s in stories:
            d = self.st_dest(s)
            if d not in seen:
                seen.append(d)
        return seen, stories

    def st_has_filters(self):
        dests, stories = self.st_filter_dests()
        return len(dests) >= 2 and len(stories) >= self.st_cfg().get('filter_min', 8)

    def st_filters(self):
        dests, stories = self.st_filter_dests()
        count = {d['slug']: sum(1 for s in stories if s['destination'] == d['id']) for d in dests}
        btn = lambda key, label, n: (f'<button type="button" class="chip" data-f="{_attr(key)}" aria-pressed="{{{{stOn_{key.replace("-", "_")}}}}}" '
                                     f'onClick="{{{{stPick_{key.replace("-", "_")}}}}}">{_esc(label)} <span class="chip-n">{n}</span></button>')
        chips = btn('all', self.ui('st.filter.all'), len(stories)) + ''.join(btn(d['slug'], self.L(d['name']), count[d['slug']]) for d in dests)
        css = ''.join(f'.st-list[data-filter="{d["slug"]}"]>li:not([data-dest="{d["slug"]}"]){{display:none}}' for d in dests)
        return (f'<div class="st-filter" role="group" aria-label="{_attr(self.ui("st.filter.label"))}">{chips}</div>'
                f'<p class="mono st-count" role="status">{{{{stCountLabel}}}}</p><style>{css}</style>')

    def st_filters_js(self):
        dests, stories = self.st_filter_dests()
        labels = {'all': self.ui('st.count', n=len(stories))}
        for d in dests:
            labels[d['slug']] = self.ui('st.count.in', n=sum(1 for s in stories if s['destination'] == d['id']), name=self.L(d['name']))
        keys = ['all'] + [d['slug'] for d in dests]
        return ('const HG_ST = {\n'
                f'  labels: {json.dumps(labels, ensure_ascii=False)},\n  keys: {json.dumps(keys)},\n'
                "  vals(c) {\n    if (typeof document !== 'undefined') document.documentElement.classList.add('st-js');\n    const f = c.state.stF || 'all';\n    const v = { stF: f, stCountLabel: HG_ST.labels[f] || '',\n"
                "};\n"
                "    for (const k of HG_ST.keys) { const id = k.replace(/-/g, '_'); v['stOn_' + id] = f === k ? 'true' : 'false'; v['stPick_' + id] = () => c.setState({ stF: k }); }\n"
                '    return v;\n  },\n};')

    def st_groups(self):
        """Task 10.1: what the index may claim. listenable: available stories told on a tour you can walk today;
        upcoming: coming-soon stories or stories only on coming-soon tours; other: the rest (no walkable tour)."""
        listen, upcoming, other = [], [], []
        for s in self.st_public():
            if s.get('availability', 'available') == 'available' and self.st_tours(s):
                listen.append(s)
            elif s.get('availability', 'available') != 'available' or self.st_upcoming(s):
                upcoming.append(s)
            else:
                other.append(s)
        return listen, upcoming, other

    def st_index_lead(self):
        if not self.st_public():
            return _esc(self.ui('st.index.lead.none'))
        listen, upcoming, other = self.st_groups()
        out = []
        if listen:
            places = []
            for s in listen:
                d = self.st_dest(s)
                if d not in places:
                    places.append(d)
            out.append(self.ui('st.index.lead', n=len(listen), places=self.f.join([self.L(d['name']) for d in places], self.loc)))
        else:
            out.append(self.ui('st.index.lead.nolisten'))
        if upcoming:
            out.append(self.ui('st.index.lead.upcoming', n=len(upcoming)))
        if other:
            out.append(self.ui('st.index.lead.other', n=len(other)))
        return _esc(' '.join(out))

    # ------------------------------------------------------------------------------------------------ hero
    def st_hero(self):
        """The index hero card: the placement's story when it is public and has an excerpt, else nothing."""
        spec = self.cat.placements.get('stories.hero')
        if not spec:
            return None
        s = self.cat.get('story', spec.get('id'))
        if not s or not s.get('_public') or not s.get('excerpt') or not self.st_in_locale(s):
            return None
        return s

    # ------------------------------------------------------------------------------------------------ story page
    def st_article(self, s):
        return s.get('article') or {}

    def st_body(self, s):
        return ''.join(f'<p>{_esc(x)}</p>' for x in self.L(self.st_article(s)['body']))

    def st_kind_note(self, s):
        k = self.st_article(s).get('kind')
        return f'<p class="st-kindnote mono">{_esc(self.ui("st.kind." + k))}</p>' if k else ''

    def st_sources(self, s):
        items = []
        for src in self.st_article(s).get('sources') or []:
            t = _esc(self.L(src['title']) if isinstance(src['title'], dict) else src['title'])
            u = src.get('url')
            items.append(f'<li><a href="{_attr(u)}" rel="noopener">{t}</a></li>' if u else f'<li>{t}</li>')
        return '<ul class="st-sources">' + ''.join(items) + '</ul>'

    def st_where(self, s):
        tours = self.st_tours(s)
        if not tours:
            key = 'st.where.upcoming' if self.st_upcoming(s) else 'st.where.none'
            return f'<p>{_esc(self.ui(key))}</p>'
        rows = ''.join(f'<li><a href="{self.st_tour_link(t, a, b)}"><span class="serif">{_esc(self.L(t["title"]))}</span>'
                       f'<span class="mono">{_esc(self.ui("st.where.between", a=f"{a:02d}", b=f"{b:02d}"))}</span></a></li>' for t, a, b in tours)
        return f'<ul class="st-where">{rows}</ul>'

    def st_related(self, s):
        cap = self.st_cfg().get('related_max', 3)
        rel = [x for x in self.st_public() if x is not s and x['destination'] == s['destination']][:cap]
        return ''.join(self.st_card(x) for x in rel)

    def st_meta_desc(self, s):
        ex = s.get('excerpt')
        if ex and self.L(ex):
            return self.L(ex)
        first = self.L(self.st_article(s)['body'])[0]
        return first if len(first) <= 160 else first[:157].rsplit(' ', 1)[0] + '…'

    def st_ld(self, s):
        """Article structured data only from recorded facts: an author and a publication date must both be on the
        record; nothing is invented (Task 10 §17). Otherwise none (the BreadcrumbList still comes from the trail)."""
        art = self.st_article(s)
        if not (art.get('author') and art.get('published')):
            return ''
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': self.L(s['title']), 'inLanguage': self.loc,
              'datePublished': art['published'], 'author': {'@type': 'Organization' if art.get('author_kind') == 'organization' else 'Person',
                                                             'name': art['author']},
              'publisher': {'@type': 'Organization', 'name': 'Hermit Guide'}, 'mainEntityOfPage': '__HG_PAGE_URL__',
              'description': self.st_meta_desc(s)}
        if art.get('reviewed'):
            ld['dateModified'] = art['reviewed']
        return f'<script type="application/ld+json" data-hg-ld>{json.dumps(ld, ensure_ascii=False)}</script>'

    # ------------------------------------------------------------------------------------------------ dispatch
    def st_directive(self, part, args, p):
        if part == 'index':
            return self.st_index_cards()
        if part == 'index_lead':
            return self.st_index_lead()
        if part == 'filters':
            return self.st_filters() if self.st_has_filters() else ''
        if part == 'filters_js':
            return self.st_filters_js() if self.st_has_filters() else "const HG_ST = { vals() { return { stF: 'all' }; } };"
        if part.startswith('hero_'):
            s = self.st_hero()
            if part == 'hero_title':
                return _esc(self.L(s['title']))
            if part == 'hero_excerpt':
                return _esc(self.L(s['excerpt']))
            if part == 'hero_position':
                if not self.st_tours(s):
                    return _esc(self.L(self.st_dest(s)['name']))
                t, a, b = self.st_tours(s)[0]
                return _esc(self.ui('story.position', tour=self.L(t['title']), a=f'{a:02d}', b=f'{b:02d}'))
        # story page parts
        simple = {'body': self.st_body, 'kind_note': self.st_kind_note, 'sources': self.st_sources, 'where': self.st_where,
                  'related': self.st_related, 'ld': self.st_ld, 'actions': lambda s: self.st_actions(s, 'page'),
                  'art': lambda s: media_or_icon(self, s, big=True)}
        if part in simple:
            return simple[part](p)
        if part == 'title':
            return _esc(self.L(p['title']))
        if part == 'meta_title':
            return _esc(self.ui('st.meta.title', title=self.L(p['title']), destination=self.L(self.st_dest(p)['name'])))
        if part == 'meta_desc':
            return _attr(self.st_meta_desc(p))
        if part == 'kicker':
            k = self.st_article(p).get('kind')
            return _esc(self.L(self.st_dest(p)['name']) + (' · ' + self.ui('st.kicker.' + k) if k else ''))
        if part == 'lead':
            return _esc(self.L(p['excerpt'])) if p.get('excerpt') else ''
        if part == 'listen':
            return self.st_listen(p, self.st_sample(p))
        if part == 'final_href':
            d = self.st_dest(p)
            return self.href('destination', d['id']) if d.get('_page') else self.cat.static_link('PM-Tours')
        if part == 'final_label':
            d = self.st_dest(p)
            return _esc(self.ui('st.final.dest', name=self.L(d['name'])) if d.get('_page') else self.ui('st.final.tours'))
        raise KeyError(f'unknown story part {part!r}')

    def st_condition(self, part, p):
        conds = {
            'hero': lambda: bool(self.st_hero()),
            'any': lambda: bool(self.st_public()),
            'none': lambda: not self.st_public(),
            'filters': lambda: self.st_has_filters(),
            'lead': lambda: bool(p and p.get('excerpt')),
            'listen': lambda: bool(p and self.st_sample(p)),
            'related': lambda: bool(p and self.st_related(p)),
            'sources': lambda: bool(p and self.st_article(p).get('sources')),
        }
        if part not in conds:
            raise KeyError(f'unknown story condition {part!r}')
        return conds[part]()


def media_or_icon(r, s, big=False):
    from render import media
    if s.get('art') and r.cat.media_path(s['art']):
        return media(r.cat, s['art'])
    return media(r.cat, 'icons/story.svg')
