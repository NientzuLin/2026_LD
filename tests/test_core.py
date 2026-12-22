import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import tree as T, features as FX, rules as R, profiles as PR
from src.predictor import predict

LD = "[IP [DP:i A] [VP [V renwei] [CP [IP [DP:j B] [VP [V hen] [DP:r ziji]]]]]]"
POSS = "[IP [DP:m [DP:i A] de jiaoao] [VP [V hai-le] [DP:r ziji]]]"
OBJ = "[IP [DP:i A] [VP [V gaosu] [DP:j C] [CP [IP [DP:k B] [VP [V hen] [DP:r ziji]]]]]]"

def nom(**kw):
    d = {k: {"form": k, "person": v.get('p', 3), "number": "sg", "animate": v.get('anim', True),
             "deictic": v.get('deic', False)} for k, v in kw.items()}
    d['r'] = {"form": "ziji", "reflexive": True}; return d

def ex(tree, nominals, **extra):
    e = {"id": "t", "tree": tree, "nominals": nominals, "scenario": {"de_se": {}}, "context": {}, "tests": {}}
    e.update(extra); return e

def test_ccommand_and_subject():
    t = T.parse(LD); i, j, r = T.find(t, 'i'), T.find(t, 'j'), T.find(t, 'r')
    assert T.c_commands(i, r) and T.c_commands(j, r) and not T.c_commands(r, j)
    assert T.is_subject(i) and T.is_subject(j) and not T.is_subject(r)
    assert T.verb_of(i.parent).text == 'renwei'

def test_possessor_does_not_ccommand_but_subcommands():
    t = T.parse(POSS); i, r = T.find(t, 'i'), T.find(t, 'r')
    assert not T.c_commands(i, r)
    F = FX.extract(ex(POSS, nom(i={}, m={'anim': False})), t, i, r)
    assert F['SubCom'].value and F['SubComInanimate'].value
    assert R.SYN_04(F)[0]

def test_animate_container_blocks_subcommand():
    t = T.parse(POSS); i, r = T.find(t, 'i'), T.find(t, 'r')
    F = FX.extract(ex(POSS, nom(i={}, m={'anim': True})), t, i, r)
    assert not R.SYN_04(F)[0]

def test_ddr_and_attitude():
    t = T.parse(LD); i, r = T.find(t, 'i'), T.find(t, 'r')
    F = FX.extract(ex(LD, nom(i={}, j={})), t, i, r)
    assert F['Att'].value and R.LOG_02(F)[0]
    assert not F['InGC'].value

def test_non_de_se_blocks_attitude():
    t = T.parse(LD); i, r = T.find(t, 'i'), T.find(t, 'r')
    e = ex(LD, nom(i={}, j={})); e['scenario']['de_se'] = {'i': False}
    assert R.LOG_02(FX.extract(e, t, i, r))[0] is False

def test_competitor_positions():
    t = T.parse(OBJ); i, r = T.find(t, 'i'), T.find(t, 'r')
    e = ex(OBJ, nom(i={}, j={'p': 1}, k={}))
    assert FX.competitors(e, t, i, r, 'DDR', {'1', '2'}) == []           # object of gaosu is outside DDR(i)
    c = FX.competitors(e, t, i, r, 'sentence', {'1', '2'})
    assert [(n.index, p) for n, p in c] == [('j', 'object')]

def test_profiles_differ_on_object_blocker():
    e = ex(OBJ, nom(i={}, j={'p': 1}, k={}))
    t = T.parse(OBJ); i, r = T.find(t, 'i'), T.find(t, 'r')
    assert PR.HL2001(e, t, i, r)[0] == PR.REJ
    e2 = dict(e); e2['nominals'] = dict(e['nominals']); e2['nominals']['r'] = {"form": "mình", "reflexive": True}
    assert PR.CP2026(e2, t, i, r)[0] == PR.ACC

def test_topic_overrides_only_for_minh():
    tr = "[IP [DP:i A] [VP [V nghĩ] [CP [IP [DP:j tao] [VP [V bầu] [DP:r mình]]]]]]"
    e = ex(tr, nom(i={}, j={'p': 1})); e['nominals']['r'] = {"form": "mình", "reflexive": True}
    t = T.parse(tr); i, r = T.find(t, 'i'), T.find(t, 'r')
    assert PR.CP2026(e, t, i, r)[0] == PR.REJ
    e['context'] = {'topic': 'i'}
    assert PR.CP2026(e, t, i, r)[0] == PR.ACC
    assert PR.COLE2006(e, t, i, r)[0] == PR.REJ      # rigid blocking for ziji

def test_empathy_unknown_is_undetermined():
    tr = "[IP [DP:m [DP:i A] de shu] [VP [V gei] [DP:j B] [DP:r ziji]]]"   # no attitude verb, no empathy test
    e = ex(tr, nom(i={}, j={}, m={'anim': True}))
    t = T.parse(tr); i, r = T.find(t, 'i'), T.find(t, 'r')
    assert PR.HL2001(e, t, i, r)[0] in (PR.REJ, PR.UND)

def test_interfaces_need_annotation():
    t = T.parse(LD); i, r = T.find(t, 'i'), T.find(t, 'r')
    e = ex(LD, nom(i={}, j={}))
    assert PR.N2014(e, t, i, r)[0] == PR.UND and PR.S2018(e, t, i, r)[0] == PR.UND
    e['persp'] = {'holder': 'i'}
    assert PR.S2018(e, t, i, r)[0] == PR.ACC

def test_no_gold_in_inputs():
    import json
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    X = json.load(open(os.path.join(base, 'data/inputs.json'), encoding='utf-8'))
    for e in X:
        s = json.dumps(e, ensure_ascii=False)
        assert '"gold"' not in s and '"judgment"' not in s

def test_experiencer_counts_as_subject():
    tr = "[IP [IP [DP:j A] [VP [V kuajiang] [DP:r ziji]]] [VP [V xia-le] [DP:i B] yi tiao]]"
    t = T.parse(tr); i, r = T.find(t, 'i'), T.find(t, 'r')
    e = ex(tr, nom(i={}, j={}))
    F = FX.extract(e, t, i, r)
    assert F['Exp'].value and R.SYN_02b(F)[0] and F['Att'].value
    assert PR.HL2001(e, t, i, r)[0] == PR.ACC

def test_non_de_se_rejects_in_attitude_context():
    t = T.parse(LD); i, r = T.find(t, 'i'), T.find(t, 'r')
    e = ex(LD, nom(i={}, j={})); e['scenario']['de_se'] = {'i': False}
    assert PR.HL2001(e, t, i, r)[0] == PR.REJ

def test_adjunct_types():
    cause = "[IP [CP [C yinwei] [IP [DP:j B] [VP [V piping] [DP:r ziji]]]] [DP:i A] [VP [V gandao] shangxin]]"
    time = cause.replace('[C yinwei]', '').replace('[VP [V piping] [DP:r ziji]]]]', '[VP [V piping] [DP:r ziji]]] [C shihou]]')
    for tr, want in ((cause, PR.ACC), (time, PR.MAR)):
        t = T.parse(tr); i, r = T.find(t, 'i'), T.find(t, 'r')
        assert PR.HL2001(ex(tr, nom(i={}, j={})), t, i, r)[0] == want, tr

def test_split_antecedent_rejected():
    e = ex(LD, nom(i={}, j={}))
    p = predict(e, 'M4', 'HL2001')
    assert p['i+j']['status'] == PR.REJ

def test_mult01():
    assert R.MULT_01({'ref': 'i', 'type': 'ld', 'op': 1}, {'ref': 'j', 'type': 'ld', 'op': 1})[0] is False
    assert R.MULT_01({'ref': 'sp', 'type': 'pron', 'op': 1}, {'ref': 'i', 'type': 'ld', 'op': 1})[0] is False
    assert R.MULT_01({'ref': 'sp', 'type': 'pron', 'op': None}, {'ref': 'i', 'type': 'ld', 'op': 1})[0] is True
    assert R.MULT_01({'ref': 'k', 'type': 'local', 'op': 1}, {'ref': 'i', 'type': 'ld', 'op': 1})[0] is True

def test_nishigauchi_axis_vs_sentient():
    tr = "[IP [CP [IP [DP:c X] [VP [DP:r zibun] [V erab]]] [C toki]] [DP:i T] [VP [V nemut]]]"
    t = T.parse(tr); i, r = T.find(t, 'i'), T.find(t, 'r')
    n = nom(i={}, c={'anim': False}); n['r'] = {"form": "zibun", "reflexive": True}
    e = ex(tr, n, pov={'head': 'Evid'}); e['scenario']['aware'] = {'i': False}
    assert PR.N2014(e, t, i, r)[0] == PR.REJ
    e['pov'] = {'head': 'Benef'}
    assert PR.N2014(e, t, i, r)[0] == PR.ACC

def test_sundaresan_agreement():
    tr = "[IP [DP:i S] [VP [CP [IP [DP:j H] [VP [CP [IP [DP:r taan] [VP [V lose]]]] [V namb]]]] [V show]]]"
    t = T.parse(tr); i, j, r = T.find(t, 'i'), T.find(t, 'j'), T.find(t, 'r')
    n = nom(i={}, j={}); n['i']['gender'] = 'f'; n['j']['gender'] = 'm'; n['r'] = {"form": "taan", "reflexive": True}
    e = ex(tr, n, persp={'agr': '3fsg', 'holders': ['i']})
    assert PR.S2018(e, t, i, r)[0] == PR.ACC and PR.S2018(e, t, j, r)[0] == PR.REJ

def test_rule_switch_restores():
    R.DISABLED.add('BLK-01')
    try:
        t = T.parse(LD); i, r = T.find(t, 'i'), T.find(t, 'r')
        assert PR.HL2001(ex(LD, nom(i={}, j={'p': 2})), t, i, r)[0] == PR.ACC
    finally:
        R.DISABLED.clear()

if __name__ == '__main__':
    fs = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    for f in fs: f()
    print('%d tests passed' % len(fs))
