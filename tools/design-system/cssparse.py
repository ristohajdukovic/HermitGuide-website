"""Parse the site stylesheet into a flat list of rules: (index, media, selector, [(prop, value, important)])."""
import tinycss2, re

def serialize(tokens):
    return tinycss2.serialize(tokens).strip()

def parse(css):
    out = []
    def walk(rules, media):
        for r in rules:
            if r.type == 'qualified-rule':
                sel = re.sub(r'\s+', ' ', serialize(r.prelude))
                decls = []
                for d in tinycss2.parse_declaration_list(r.content, skip_comments=True, skip_whitespace=True):
                    if d.type == 'declaration':
                        decls.append((d.lower_name, serialize(d.value), d.important))
                out.append({'i': len(out), 'media': media, 'sel': sel, 'decls': decls})
            elif r.type == 'at-rule':
                kw = r.lower_at_keyword
                pre = re.sub(r'\s+', ' ', serialize(r.prelude))
                if kw in ('media', 'supports') and r.content:
                    walk(tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True), (media + ' & ' if media else '') + f'@{kw} {pre}')
                else:
                    out.append({'i': len(out), 'media': media, 'sel': f'@{kw} {pre}', 'decls': [], 'raw': serialize([r]) if hasattr(r, 'content') else ''})
    walk(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True), '')
    return out
