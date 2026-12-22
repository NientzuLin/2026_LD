"""Structural and annotated features for antecedent and reflexive pairs."""
from unicodedata import normalize
from . import tree as T
from .kb import AttPredKG, PerceptKG, PsychObjKG, NounKG, ConnKG

class Feat:
    def __init__(self, value, origin, note=''):
        self.value, self.origin, self.note = value, origin, note
    def __repr__(self):
        return '%s(%s)' % (self.value, self.origin)

def info(ex, idx):
    return ex['nominals'].get(idx, {})

def lemma(vnode):
    return vnode.text.replace(' ', '_') if vnode is not None else None

def head_noun(dp):
    """Head noun of a complex DP: an [N x] daughter, else its last bare word."""
    for c in dp.children:
        if isinstance(c, T.Node) and c.label == 'N': return c.text.replace(' ', '_')
    words = [c for c in dp.children if not isinstance(c, T.Node)]
    return words[-1] if words else None

def gc(r):
    """Governing category (simplified Chomsky 1981 / H&L (2)): the minimal IP containing r
    and an accessible SUBJECT. If r is (inside) that IP's subject, the GC is the next IP up."""
    ip = T.clause(r)
    subj = T.subject_of(ip) if ip else None
    if subj is not None and (subj is r or T.dominates(subj, r)):
        up = T.clause(ip)
        return up or ip
    return ip

def stimulus(ip):
    """Stimulus in the subject position of a psych clause."""
    for c in ip.children:
        if isinstance(c, T.Node) and c.label in ('DP', 'CP', 'IP'): return c
    return None

def is_experiencer(a, r):
    """a is the object of a psych verb whose stimulus (subject) contains r (H&L (41a); C&P (6a), fn. 11)."""
    vp = a.parent
    if vp is None or vp.label != 'VP' or vp.parent is None or vp.parent.label != 'IP': return False
    ip = vp.parent
    if lemma(T.verb_of(ip)) not in PsychObjKG: return False
    st = stimulus(ip)
    return st is not None and st is not a and (st is r or T.dominates(st, r))

def att_domain(a, r=None):
    """Return (domain, route) for attitude, source or experiencer readings."""
    if T.is_subject(a):
        ip = a.parent
        if lemma(T.verb_of(ip)) in AttPredKG:
            return T.complement_cp(ip), 'attitude'
    cont = T.container_dp(a)
    if cont is not None and T.is_subject(cont) and NounKG.get(head_noun(cont), {}).get('source'):
        ip = cont.parent
        if lemma(T.verb_of(ip)) in AttPredKG:
            return T.complement_cp(ip), 'source'
    if r is not None and is_experiencer(a, r):
        return stimulus(a.parent.parent), 'experiencer'
    return None, None

def ddr(a):
    return att_domain(a)[0]

def adjunct_type(a, r):
    """If r is inside a clausal adjunct of a's own clause: 'cause' / 'time' (from the connective)."""
    if not T.is_subject(a): return None
    for cp in T.adjunct_cps(a.parent):
        if T.dominates(cp, r):
            return ConnKG.get(T.connective(cp), 'other')
    return None

def in_causal_adjunct(a):
    """Causal adjuncts (C&P (61), H&L (45))."""
    for anc in T.ancestors(a):
        if anc.label == 'CP' and ConnKG.get(T.connective(anc)) == 'cause': return True
    return False

def in_coarg_complex_dp(a, r):
    """r is inside a clause contained in an internal argument of a's verb, e.g. a relative clause
    (H&L (27), (43), (75); C&P (31)-(32))."""
    if not T.is_subject(a): return False
    for d in T.internal_args(a.parent):
        if T.dominates(d, r) and any(n.label in T.CLAUSAL and T.dominates(n, r) for n in T.nodes(d)[1:]):
            return True
    return False

def perceiver(a, r):
    """a is the subject of a perception verb whose complement clause contains r."""
    if not T.is_subject(a): return False
    ip = a.parent
    if lemma(T.verb_of(ip)) not in PerceptKG: return False
    vp = T.vp_of(ip)
    return any(isinstance(d, T.Node) and d.label in T.CLAUSAL and T.dominates(d, r) for d in vp.children)

def semantically_singular(inf):
    n = inf.get('number', 'unknown')
    if n == 'unknown': return 'unknown'
    return n == 'sg' or bool(inf.get('distributive'))      # H&L (60)-(61): dou distributes

def extract(ex, t, a, r):
    F = {}
    ia = info(ex, a.index)
    F['Subj'] = Feat(T.is_subject(a), 'computed')
    F['CCom'] = Feat(T.c_commands(a, r), 'computed')
    cont = T.container_dp(a)
    sub = cont is not None and T.is_subject(cont) and T.c_commands(cont, r)
    F['SubCom'] = Feat(sub, 'computed')
    F['SubComInanimate'] = Feat(sub and info(ex, cont.index).get('animate') is False,
                                'annotated' if sub else 'computed')
    # A missing lexical entry differs from source=False.
    source_value = None
    if sub and AttPredKG.get(lemma(T.verb_of(cont.parent)), {}).get("kind") == "source":
        complement = T.complement_cp(cont.parent)
        if complement is not None and T.dominates(complement, r):
            source_value = NounKG.get(head_noun(cont), {}).get("source")
    F["SourceNoun"] = Feat(source_value, "computed" if source_value is not None else "unknown")
    F['Exp'] = Feat(is_experiencer(a, r), 'computed')
    g = gc(r)
    F['InGC'] = Feat(g is not None and T.dominates(g, a), 'computed')
    ip = T.clause(r)
    F['CoArg'] = Feat(ip is not None and T.subject_of(ip) is a and not T.path_has_dp(r, ip), 'computed')
    D, route = att_domain(a, r)
    F['Att'] = Feat(D is not None and T.dominates(D, r), 'computed')
    F['DDR'] = Feat(D if F['Att'].value else None, 'computed', route or '')
    F['Adj'] = Feat(adjunct_type(a, r), 'computed')
    F['InCausal'] = Feat(in_causal_adjunct(a), 'computed')
    F['Rel'] = Feat(in_coarg_complex_dp(a, r), 'computed')
    F['Percept'] = Feat(perceiver(a, r), 'computed')
    ds = ex.get('scenario', {}).get('de_se', {}).get(a.index, 'unknown')
    F['DeSe'] = Feat(ds, 'annotated' if ds != 'unknown' else 'unknown')
    aw = ex.get('scenario', {}).get('aware', {}).get(a.index, 'unknown')
    F['Aware'] = Feat(aw, 'annotated' if aw != 'unknown' else 'unknown')
    an = ia.get('animate', 'unknown')
    F['Anim'] = Feat(an, 'annotated' if an != 'unknown' else 'unknown')
    sg = semantically_singular(ia)
    F['Sg'] = Feat(sg, 'annotated' if sg != 'unknown' else 'unknown')
    F['Person'] = Feat(ia.get('person', 3), 'annotated')
    topic = ex.get('context', {}).get('topic')
    F['Topic'] = Feat(topic == a.index if topic is not None else False, 'annotated' if topic is not None else 'unknown')
    emp = ex.get('tests', {}).get('empathy_locus')
    F['Emp'] = Feat((a.index in emp) if emp is not None else 'unknown', 'annotated' if emp is not None else 'unknown')
    return F

def first_person_forms(ex, tree, target):
    """Overt first-person singular DPs in the current tree."""
    for dp in T.nodes(tree):
        if dp.label != "DP" or dp is target or not dp.index:
            continue
        inf = info(ex, dp.index)
        if inf.get("reflexive") or inf.get("person") != 1 or inf.get("number") == "pl":
            continue
        form = normalize("NFC", inf.get("form", dp.text).strip().casefold())
        yield dp.index, form


def position(n):
    if T.is_subject(n): return 'subject'
    if T.container_dp(n) is not None: return 'possessor'
    return 'object'

def competitors(ex, t, a, r, domain, kinds):
    """Return (node, position) pairs for competitors in the specified domain."""
    if domain == 'DDR':
        D = att_domain(a, r)[0]
        if D is None: return []
        pool = T.nodes(D)
    elif domain == 'sentence':
        pool = T.nodes(t)
    else:
        pool = T.nodes(domain)
    out = []
    refl = {k for k, v in ex['nominals'].items() if v.get('reflexive')}
    for n in pool:
        if n.label != 'DP' or n.index in (None, a.index) or n.index in refl: continue
        inf = info(ex, n.index)
        if inf.get('coref') == a.index: continue
        hit = (str(inf.get('person')) in kinds) or ('deictic' in kinds and inf.get('deictic'))
        if hit: out.append((n, position(n)))
    return out
