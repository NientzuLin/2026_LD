"""Language profiles returning a status and a rule trace."""
from . import rules as R
from . import features as FX
from . import tree as T
from .kb import AttPredKG

ACC, REJ, MAR, CTX, UND = 'ACCEPTED', 'REJECTED', 'MARGINAL', 'CONTEXT_DEPENDENT', 'UNDETERMINED'

def _ld_licensing(F, trace, ziji=False):
    """Return (failure status or None, licensing route)."""
    ok, n = R.SYN_02(F, allow_subcommand=ziji)
    if not ok:
        e, n2 = R.SYN_02b(F)
        if not any(rid == 'SYN-02' for rid, _, _ in trace): trace.append(('SYN-02', ok, n))
        trace.append(('SYN-02b', e, n2))
        if not e: return REJ, None
    elif not any(rid == 'SYN-02' for rid, _, _ in trace):
        trace.append(('SYN-02', ok, n))
    if ziji:
        source, note = R.SRC_01(F)
        if source is not None:
            trace.append(("SRC-01", source, note))
        if source is False:
            return REJ, None
    ok, n = R.LOG_01(F); trace.append(('LOG-01', ok, n))
    if ok is False: return REJ, None
    ok, n = R.NUM_01(F); trace.append(('NUM-01', ok, n))
    if ok is False: return REJ, None
    att, n = R.LOG_02(F); trace.append(('LOG-02', att, n))
    if att is True: return None, 'attitude'
    if att is False: return REJ, None            # attitude context but non-de se: no fallback
    emp, n = R.LOG_03(F); trace.append(('LOG-03', emp, n))
    if emp is True: return None, 'empathy'
    if emp is False: return REJ, None
    per, n = R.LOG_06(F)
    if per: trace.append(('LOG-06', True, n)); return None, 'empathy'
    adj, n = R.LOG_04(F)
    if adj is not None:
        trace.append(('LOG-04', adj, n))
        return (None, 'pivot') if adj is True else (MAR, None)
    rel, n = R.LOG_05(F)
    if rel is not None:
        trace.append(('LOG-05', rel, n))
        return (None, 'pivot') if rel is True else (MAR, None)
    trace.append(('LOG-*', None, 'no attitude, empathy test, adjunct or co-argument route: cannot decide'))
    return UND, None

def _ids(comp):
    return [str(c[0]) + '/' + c[1] for c in comp]

# Huang & Liu (2001): ziji
def HL2001(ex, t, a, r):
    F = FX.extract(ex, t, a, r); tr = []
    # Local sub-command counts as c-command (H&L §4.3).
    loc, n = R.SYN_01a(F); tr.append(('SYN-01a', loc, n))
    sub, n2 = R.SYN_04(F); tr.append(('SYN-04', sub, n2))
    if (loc and F['Subj'].value) or (sub and F['InGC'].value):
        an, n = R.ZIJI_ANIM(F); tr.append(('ZIJI-ANIM', an, n))
        if an is False: return REJ, tr
        return ACC, tr + [('RESULT', True, 'local anaphor (Condition A): no blocking, no de se')]
    st, route = _ld_licensing(F, tr, ziji=True)
    if st: return st, tr
    if F['Person'].value in (1, 2) and not R.off('HL-ASYM'):
        tr.append(('HL-ASYM', True, '1st/2nd-person LD antecedent: local binding preferred'))
        return MAR, tr
    D = F['DDR'].value
    if D is not None:
        comp_in = [] if R.off('BLK-01') else FX.competitors(ex, t, a, r, D, {'1', '2', 'deictic'})
        if comp_in:
            tr.append(('BLK-01', True, 'competitor in DDR: %s' % _ids(comp_in))); return REJ, tr
        out = [] if R.off('BLK-01w') else [c for c in FX.competitors(ex, t, a, r, 'sentence', {'1', '2'})
                                          if not T.dominates(D, c[0]) and c[1] != 'subject']
        if out:
            tr.append(('BLK-01w', True, 'non-subject 1st/2nd outside DDR: %s' % _ids(out))); return REJ, tr
    else:
        comp = [] if R.off('BLK-01') else FX.competitors(ex, t, a, r, 'sentence', {'1', '2', 'deictic'})
        if comp:
            tr.append(('BLK-01', True, 'Pivot antecedent vs 1st/2nd/deictic: %s' % _ids(comp))); return REJ, tr
    tr.append(('BLK-01', False, 'no competitor'))
    return ACC, tr + [('RESULT', True, 'LD logophor (%s)' % route)]

# Cole et al. (2006) as used by C&P for ziji
def COLE2006(ex, t, a, r):
    F = FX.extract(ex, t, a, r); tr = []
    loc, n = R.SYN_01a(F); tr.append(('SYN-01a', loc, n))
    sub, n2 = R.SYN_04(F); tr.append(('SYN-04', sub, n2))
    if (loc and F['Subj'].value) or (sub and F['InGC'].value):
        an, n = R.ZIJI_ANIM(F); tr.append(('ZIJI-ANIM', an, n))
        if an is False: return REJ, tr
        return ACC, tr + [('RESULT', True, 'local')]
    st, route = _ld_licensing(F, tr, ziji=True)
    if st: return st, tr
    comp = [] if R.off('BLK-03') else FX.competitors(ex, t, a, r, 'sentence', {'1', '2', 'deictic'})
    if comp:   # rigid: context cannot override (C&P (66)-(68))
        tr.append(('BLK-03', True, 'PIVOT(s) in sentence: %s' % _ids(comp))); return REJ, tr
    tr.append(('BLK-03', False, 'no other PIVOT'))
    return ACC, tr + [('RESULT', True, 'LD (%s)' % route)]

# Chou & Phan (2025): mình
def CP2026(ex, t, a, r):
    F = FX.extract(ex, t, a, r); tr = []
    loc, n = R.SYN_01b(F); tr.append(('SYN-01b', loc, n))
    if loc and F['Subj'].value:
        return ACC, tr + [('RESULT', True, 'local (co-argument): no animacy, no blocking')]
    st, route = _ld_licensing(F, tr)
    if st: return st, tr
    D = F['DDR'].value
    if D is not None:
        comp = FX.competitors(ex, t, a, r, D, {'1', '2'})
        dom = 'DDR(a)'
    else:   # empathy/Pivot route: speaker and hearer are default empathy loci anywhere (SAP-EH)
        comp = FX.competitors(ex, t, a, r, 'sentence', {'1', '2'})
        dom = 'sentence'
    if R.off('BLK-01'): comp = []
    if not comp:
        tr.append(('BLK-01', False, 'no 1st/2nd person in %s' % dom))
        return ACC, tr + [('RESULT', True, 'LD (%s)' % route)]
    tr.append(('BLK-01', True, 'in %s: %s' % (dom, _ids(comp))))
    top, n = R.CTX_01(F); tr.append(('CTX-01', top, n))
    if top: return ACC, tr + [('RESULT', True, 'empathy via discourse topic, DDR conflict remains')]
    cau, n = R.CTX_02(F)
    if cau: tr.append(('CTX-02', True, n)); return ACC, tr + [('RESULT', True, 'causal frame overrides SAP-EH')]
    if not R.off('BLK-02') and all(p == 'possessor' for _, p in comp):
        tr.append(('BLK-02', None, 'possessor only: SAP-EH vs SS-EH, speakers vary (C&P (63), (65))'))
        return CTX, tr
    if R.off('BLK-02'): return ACC, tr + [('BLK-02', False, 'disabled')]
    tr.append(('BLK-02', True, 'SAP-EH: 1st/2nd person is the default empathy locus'))
    return REJ, tr

# Nishigauchi (2014): zibun
POV_SENTIENT, POV_AXIS = ('Evid', 'Eval', None), ('Benef', 'Deix')

def N2014(ex, t, a, r):
    """Sentient and Axis domains for zibun (Nishigauchi 2014, §3, (98) to (101))."""
    pov = ex.get('pov')
    if pov is None:
        return UND, [('N2014', None, 'no POV annotation (pov.head) on this example')]
    F = FX.extract(ex, t, a, r); tr = []
    if F['CoArg'].value and F['Subj'].value and pov.get('head') is None:
        return ACC, [('N2014-LOC', True, 'subject in Spec,POVP binds zibun locally (N (3)-(4))')]
    ok, n = R.LOG_01(F); tr.append(('LOG-01', ok, n))
    if ok is False: return REJ, tr
    if pov.get('head') in POV_AXIS:
        comp = [c for c in FX.competitors(ex, t, a, r, T.clause(r), {'1', '2'})]
        if comp and F['Person'].value not in (1, 2) and not R.off('N2014-BLK'):
            tr.append(('N2014-BLK', True, 'conflicting Empathy Focus in Axis domain: %s' % _ids(comp))); return REJ, tr
        tr.append(('N2014-EF', True, 'Axis POV (%s): controller = Empathy Focus, no awareness needed' % pov['head']))
        return ACC, tr
    att, n = R.LOG_02(F)
    if att:
        tr.append(('N2014-SF', True, 'Sentient POV: Sentient Focus = attitude holder')); return ACC, tr
    if F['Aware'].value is True:
        tr.append(('N2014-SF', True, 'Sentient POV: Sentient Focus is aware of the event')); return ACC, tr
    if F['Adj'].value == 'cause':
        tr.append(('N2014-SF', True, 'causal adjunct (node): the event is presented as experienced by the matrix subject (N (12b), (13b))'))
        return ACC, tr
    tr.append(('N2014-SF', False, 'Sentient POV needs an aware Sentient Focus (aware=%s)' % F['Aware'].value))
    return REJ, tr

# Sundaresan (2018): taan
AGR = {'1sg': (1, 'sg', None), '3msg': (3, 'sg', 'm'), '3fsg': (3, 'sg', 'f'), '3pl': (3, 'pl', None)}

def S2018(ex, t, a, r):
    """Perspective and agreement constraints on taan (Sundaresan 2018, (41), (42), (63))."""
    ps = ex.get('persp')
    if ps is None:
        return UND, [('S2018', None, 'no PerspP annotation on this example')]
    F = FX.extract(ex, t, a, r); tr = []
    if F['Person'].value in (1, 2) and not R.off('S2018-AUTH'):
        return REJ, [('S2018-AUTH', True, 'Author*/Addressee* cannot antecede taan (S (14), (55))')]
    if F['CoArg'].value and not R.off('S2018-ANTILOC'):
        return REJ, [('S2018-ANTILOC', True, 'clausemate co-argument antecedent excluded (antilocality)')]
    holder = (F['Att'].value or F['Exp'].value or a.index in ps.get('holders', [])) and a.index not in ps.get('not_holders', [])
    tr.append(('S2018-PERSP', holder, 'perspective holder: attitude=%s listed=%s' % (F['Att'].value, a.index in ps.get('holders', []))))
    if not holder: return REJ, tr
    agr = None if R.off('S2018-AGR') else ps.get('agr')
    if agr:
        p, num, g = AGR[agr]
        inf = FX.info(ex, a.index)
        if p == 1:
            ok = _immediate_holder(t, a, r)
            tr.append(('S2018-AGR', ok, '1sg agreement: pro shifted to the closest attitude holder'))
        else:
            ok = inf.get('person', 3) == p and inf.get('number') == num and (g is None or inf.get('gender') == g)
            tr.append(('S2018-AGR', ok, 'pro phi (%s) must match the antecedent' % agr))
        if not ok: return REJ, tr
    return ACC, tr

def _immediate_holder(t, a, r):
    """a is the subject of the attitude predicate that most closely embeds r."""
    for anc in T.ancestors(r):
        if anc.label == 'IP' and FX.lemma(T.verb_of(anc)) in AttPredKG and anc is not T.clause(r):
            return T.subject_of(anc) is a
    return False

PROFILES = {'HL2001': HL2001, 'COLE2006': COLE2006, 'CP2026': CP2026, 'N2014': N2014, 'S2018': S2018}

# Lyu & Kaiser (2021): gradient overlay
def LK2021(status, trace, ex, t, a, r):
    """Mandarin object blockers, offline preference (Lyu & Kaiser 2021, Exp. 1a and 2a)."""
    if ex['nominals']['r']['form'] != 'ziji': return status, trace
    if status != REJ or not any(rid.startswith('BLK') and ok for rid, ok, _ in trace):
        return status, trace
    comp = FX.competitors(ex, t, a, r, 'sentence', {'1', '2'})
    if comp and all(p == 'object' for _, p in comp):
        return MAR, trace + [('LK2021', True, 'object blocker only: weaker blocking (Exp 1a vs 2a)')]
    return status, trace
