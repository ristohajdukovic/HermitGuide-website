"""Selector helpers: split lists, strip dynamic pseudo-classes for DOM matching, specificity."""
import re

DYN = r':(?:hover|focus-visible|focus-within|focus|active|visited|target|checked|disabled|placeholder-shown|focus-within)'
PSEUDO_EL = r'::?(?:before|after|placeholder|marker|selection|-webkit-[a-z-]+|-moz-[a-z-]+|backdrop|first-letter|first-line)'

def split_list(sel):
    parts, depth, cur = [], 0, ''
    for ch in sel:
        if ch == '(' : depth += 1
        if ch == ')' : depth -= 1
        if ch == ',' and depth == 0: parts.append(cur.strip()); cur = ''
        else: cur += ch
    if cur.strip(): parts.append(cur.strip())
    return parts

def for_matching(part):
    """(selector usable with querySelectorAll, pseudo-element key)."""
    pe = re.findall(PSEUDO_EL, part)
    s = re.sub(PSEUDO_EL, '', part)
    s = re.sub(DYN, '', s)
    s = re.sub(r':(not|is|where)\(\s*\)', '', s)
    s = s.strip() or '*'
    if s.endswith(('>', '+', '~')): s += ' *'
    return s, (pe[-1].lstrip(':') if pe else '')

def specificity(part):
    s = re.sub(r':where\((?:[^()]|\([^()]*\))*\)', '', part)
    # :is()/:not() count their argument; flatten them
    s = re.sub(r':(?:is|not|has)\(', ' ', s).replace(')', ' ')
    s = re.sub(r'\[[^\]]*\]', ' .attr ', s)
    a = len(re.findall(r'#[\w-]+', s))
    pe = len(re.findall(r'::[\w-]+', s)) + len(re.findall(r'(?<!:):(?:before|after|first-line|first-letter)\b', s))
    s2 = re.sub(r'::[\w-]+', ' ', s)
    s2 = re.sub(r'(?<!:):(?:before|after|first-line|first-letter)\b', ' ', s2)
    b = len(re.findall(r'\.[\w-]+', s2)) + len(re.findall(r'(?<!:):[\w-]+', s2))
    c = len(re.findall(r'(?:^|[\s>+~(])([a-zA-Z][\w-]*)', s2)) + pe
    return (a, b, c)
