"""Coverage and judgment changes under rule ablation."""
from collections import Counter
from src import rules
from src.predictor import predict, default_profile
from src.evaluator import compare

def snapshot(examples, gold, which, disabled=()):
    previous = rules.DISABLED.copy()
    try:
        rules.DISABLED.clear()
        rules.DISABLED.update(disabled)
        judged, extra = {}, {}
        for ex in examples:
            eid = ex['id']
            pred = predict(ex,'M4',default_profile(ex,which))
            for c,mark,p,res in compare(pred,gold[eid])[0]:
                judged[eid,c] = (p,res)
            for c in pred.keys() - gold[eid].keys():
                extra[eid,c] = pred[c]['status']
        return judged,extra
    finally:
        rules.DISABLED.clear()
        rules.DISABLED.update(previous)

def diff(base,trial):
    before,extra = base
    after,other = trial
    changes = []
    if before.keys()!=after.keys():
        raise ValueError('Judged candidate set changed')
    for key,(old,score) in before.items():
        new,result=after[key]
        if old==new:
            continue
        if score=='match' and result!='match':
            group={'MISSING':'absent','UNDETERMINED':'undecided'}.get(new,'wrong')
        elif result=='match' and score!='match':
            group='gained'
        else:
            group='other'
        changes.append((group,key,old,new))
    for key in sorted(extra.keys() | other.keys()):
        old,new=extra.get(key,'MISSING'),other.get(key,'MISSING')
        if old!=new:
            changes.append(('unscored',key,old,new))
    return changes

def report(examples,gold,rule_ids):
    out = ['M4 single-rule ablations. Counts refer to readings, not sentences.',
           'lost = wrong + undecided + absent (previously matched only).',
           'wrong: covered non-match. undecided: UNDETERMINED. absent: candidate no longer generated.',
           'gained: new match. other: changed status with same match flag.',
           'unscored: changes to candidates without gold, including split and joint candidates.',
           'The last column lists losses as ID/candidate. See details below for other changes.']
    details=[]
    for which in ('main','alt'):
        base=snapshot(examples,gold,which)
        out.extend(['','M4-'+which,'rule           lost  wrong undecided absent gained other unscored    lost readings'])
        details.append('\nM4-'+which)
        for rid in rule_ids:
            changes=diff(base,snapshot(examples,gold,which,[rid]))
            counts=Counter(c[0] for c in changes)
            lost=[f'{eid}/{c}' for g,(eid,c),_,_ in changes if g in ('wrong','undecided','absent')]
            nums=[len(lost)]+[counts[g] for g in ('wrong','undecided','absent','gained','other','unscored')]
            out.append(('%-14s%5d%7d%10d%7d%7d%6d%9d    %s' % (rid,*nums,', '.join(lost))).rstrip())
            for g,(eid,c),old,new in changes:
                if g!='unscored' or rid in ('ZIJI-ANIM','PRON-02','SRC-01'):
                    details.append(f'{rid:14} {g:10} {eid}/{c}  {old} -> {new}')
    return '\n'.join(out+['','Changes to judged readings and unscored ZIJI-ANIM, PRON-02 and SRC-01 cases']+details)
