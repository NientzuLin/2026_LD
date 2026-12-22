"""Partial predicate sketches for local and immediately embedded readings (H&L (96))."""
from . import tree as T
from .features import lemma
from .kb import AttPredKG, VerbKG, PerceptKG, PsychObjKG

def gloss(v):
    l = lemma(v)
    for kb in (AttPredKG, PerceptKG, PsychObjKG, VerbKG):
        if l in kb: return kb[l].get('gloss', l)
    return l

def name(ex, n):
    return ex['nominals'].get(n.index, {}).get('form', n.text) if n.index else n.text

def render(ex, dp, r, val):
    if dp is r: return val
    if T.dominates(dp, r):
        return dp.text.replace(r.text, val, 1)
    return name(ex, dp)

def inner(ex, ip, r, val):
    v, subj = T.verb_of(ip), T.subject_of(ip)
    if v is None or subj is None: return None
    args = [render(ex, subj, r, val)] + [render(ex, d, r, val) for d in T.internal_args(ip)]
    return '%s(%s)' % (gloss(v), ', '.join(args))

def is_complement(up, ip):
    vp = T.vp_of(up)
    for d in vp.children if vp else []:
        if not isinstance(d, T.Node): continue
        if d is ip: return True
        if d.label in ('CP', 'GerP') and ip in d.children: return True
        if d.label == 'DP':
            for c in d.children:
                if isinstance(c, T.Node) and c.label in ('CP', 'GerP') and ip in c.children: return True
    return False

def lf(ex, t, a, r, kind):
    ip = T.clause(r)
    if ip is None: return None
    if kind == 'local':
        return inner(ex, ip, r, name(ex, a))
    if not T.is_subject(a) or not is_complement(a.parent, ip): return None
    if lemma(T.verb_of(a.parent)) not in AttPredKG and lemma(T.verb_of(a.parent)) not in PerceptKG: return None
    body = inner(ex, ip, r, 'x')
    if body is None: return None
    return '%s(%s, λx[%s])' % (gloss(T.verb_of(a.parent)), name(ex, a), body)
