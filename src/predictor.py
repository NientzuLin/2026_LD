"""Generate indexed, pronominal (sp), split (x+y) and paired (x,y) readings."""
from itertools import combinations
from . import tree as T
from . import features as FX
from . import rules as R
from .kb import ReflexiveKG, AttPredKG
from .models import MODELS, M4
from .profiles import LK2021, ACC, REJ, MAR, CTX, UND
from . import semantics as S

ORDER = {ACC: 0, CTX: 1, MAR: 2, UND: 3, REJ: 4}

def reflexive_keys(ex):
    return sorted(k for k, v in ex['nominals'].items() if v.get('reflexive'))

def candidates(t, r):
    return [n for n in T.nodes(t) if n.label == 'DP' and n.index and n is not r and not T.dominates(n, r)]

def kind_of(trace):
    for rid, ok, note in trace:
        if rid == 'RESULT' and ok and 'local' in str(note): return 'local'
        if rid == 'N2014-LOC' and ok: return 'local'
    return 'ld'

def op_of(t, r):
    """Innermost attitude complement (DDR / LogP) containing r, or None."""
    for anc in T.ancestors(r):
        if anc.label == 'IP' and FX.lemma(T.verb_of(anc)) in AttPredKG:
            D = T.complement_cp(anc)
            if D is not None and T.dominates(D, r): return id(D)
    return None

def predict_one(ex, t, r, model, profile=None, overlay=None):
    out = {}
    form = ex['nominals'][r.index]['form']
    for a in candidates(t, r):
        if model == 'M4': st, tr = M4(ex, t, a, r, profile)
        else: st, tr = MODELS[model](ex, t, a, r)
        if overlay == 'LK2021': st, tr = LK2021(st, tr, ex, t, a, r)
        k = kind_of(tr) if st != REJ else None
        out[a.index] = {'status': st, 'trace': tr, 'kind': k,
                        'lf': S.lf(ex, t, a, r, k) if st == ACC and k else None}
    if ReflexiveKG.get(form, {}).get('speaker_pronoun') and model == 'M4' and not R.off('PRON-01'):
        allowed, note = R.PRON_02(form, FX.first_person_forms(ex, t, r))
        out['sp'] = {'status': ACC if allowed else REJ,
                     'trace': [('PRON-01', True, 'independent speaker candidate'),
                               ('PRON-02', allowed, note)],
                     'kind': 'pron', 'lf': None}
    animate = [c for c in candidates(t, r) if FX.info(ex, c.index).get('animate') is True
               and not FX.info(ex, c.index).get('reflexive')]
    for x, y in ([] if R.off('NUM-01') else combinations(animate, 2)):
        out['%s+%s' % (x.index, y.index)] = {'status': REJ, 'trace': [('NUM-01', False, 'split antecedent = plural')],
                                            'kind': None, 'lf': None}
    return out

def predict(ex, model, profile=None, overlay=None):
    t = T.parse(ex['tree'])
    keys = reflexive_keys(ex)
    if len(keys) == 1:
        return predict_one(ex, t, T.find(t, keys[0]), model, profile, overlay)
    # two reflexives: r (first) and r2
    r1, r2 = T.find(t, keys[0]), T.find(t, keys[1])
    p1 = predict_one(ex, t, r1, model, profile, overlay)
    p2 = predict_one(ex, t, r2, model, profile, overlay)
    o1, o2 = op_of(t, r1), op_of(t, r2)
    joint = {}
    for c1, v1 in p1.items():
        if '+' in c1 or c1 == keys[1]: continue
        for c2, v2 in p2.items():
            if '+' in c2: continue
            ref2 = c1 if c2 == keys[0] else c2           # r2 bound by r1 inherits r1's referent
            st = max(v1['status'], v2['status'], key=lambda s: ORDER[s])
            tr = [('r:' + c1, v1['status'] == ACC, v1['kind']), ('r2:' + c2, v2['status'] == ACC, v2['kind'])]
            if st != REJ:
                ok, note = R.MULT_01({'ref': c1, 'type': v1['kind'], 'op': o1},
                                     {'ref': ref2, 'type': v2['kind'] if c2 != keys[0] else 'local', 'op': o2})
                tr.append(('MULT-01', ok, note))
                if not ok: st = REJ
            key = '%s,%s' % (c1, ref2)
            if key not in joint or ORDER[st] < ORDER[joint[key]['status']]:
                joint[key] = {'status': st, 'trace': tr, 'kind': None, 'lf': None}
    return joint

def default_profile(ex, which='main'):
    form = ex['nominals']['r']['form']
    profs = ReflexiveKG[form]['profiles']
    return profs[0] if which == 'main' else profs[-1]
