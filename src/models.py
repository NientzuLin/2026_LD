"""M0 local subject, M1 Condition A, M2 logophoric licensing, M3 blocking, M4 language profiles."""
from . import tree as T
from . import features as FX
from . import rules as R
from .profiles import PROFILES, ACC, REJ, UND, _ld_licensing

def M0(ex, t, a, r):
    ok = T.clause(r) is not None and T.subject_of(T.clause(r)) is a
    return (ACC if ok else REJ), [('M0', ok, 'subject of the reflexive\'s clause'), ('RESULT', ok, 'local')]

def M1(ex, t, a, r):
    F = FX.extract(ex, t, a, r)
    loc, n = R.SYN_01a(F); s, n2 = R.SYN_02(F)
    ok = bool(loc and s)
    return (ACC if ok else REJ), [('SYN-01a', loc, n), ('SYN-02', s, n2)] + ([('RESULT', True, 'local')] if ok else [])

def M2(ex, t, a, r):
    st, tr = M1(ex, t, a, r)
    if st == ACC: return st, tr
    F = FX.extract(ex, t, a, r)
    res, route = _ld_licensing(F, tr)
    return (res or ACC), tr

def M3(ex, t, a, r):
    st, tr = M1(ex, t, a, r)
    if st == ACC: return st, tr
    F = FX.extract(ex, t, a, r)
    res, route = _ld_licensing(F, tr)
    if res: return res, tr
    comp = FX.competitors(ex, t, a, r, 'sentence', {'1', '2', 'deictic'})
    tr.append(('BLK-03', bool(comp), [str(c[0]) for c in comp]))
    return (REJ if comp else ACC), tr

def M4(ex, t, a, r, profile):
    return PROFILES[profile](ex, t, a, r)

MODELS = {'M0': M0, 'M1': M1, 'M2': M2, 'M3': M3}
