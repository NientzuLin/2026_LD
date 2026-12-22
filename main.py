"""Evaluate M0 to M4 on annotated examples."""
import json, sys, argparse, os
from pathlib import Path
from src.predictor import predict, default_profile
from src.evaluator import compare, metrics
from src.rules import SOURCES
from src.kb import ReflexiveKG
from src.profiles import PROFILES

HERE = os.path.dirname(os.path.abspath(__file__))
X = json.loads((Path(HERE) / 'data/inputs.json').read_text(encoding='utf-8'))
G = json.loads((Path(HERE) / 'data/gold.json').read_text(encoding='utf-8'))

# Runs: (name, model, profile chooser, overlay)
RUNS = [
    ('M0', 'M0', None, None),
    ('M1', 'M1', None, None),
    ('M2', 'M2', None, None),
    ('M3', 'M3', None, None),
    ('M4-main', 'M4', 'main', None),        # ziji: HL2001, mình: CP2026
    ('M4-alt', 'M4', 'alt', None),          # ziji: COLE2006, mình: CP2026
    ('M4-main+LK', 'M4', 'main', 'LK2021'), # gradient overlay
]

def label(ex, c):
    def one(x):
        if x == 'sp': return 'speaker'
        return ex['nominals'].get(x, {}).get('form', x)
    if ',' in c: return '(%s)' % ', '.join(one(x) for x in c.split(','))
    if '+' in c: return '+'.join(one(x) for x in c.split('+'))
    return one(c)

def fmt_trace(tr):
    out = []
    for rid, ok, note in tr:
        mark = {True: '+', False: '-', None: '?'}[ok if ok in (True, False, None) else bool(ok)]
        out.append('      %s %-12s %s' % (mark, rid, note))
    return '\n'.join(out)

def run(name, model, which, overlay, ids=None, verbose=False, forced=None):
    lines, rows_all, by_lang = [], [], {}
    for ex in X:
        if ids and ex['id'] not in ids: continue
        if forced and forced not in ReflexiveKG[ex['nominals']['r']['form']]['profiles']:
            continue
        prof = (forced or default_profile(ex, which)) if model == 'M4' else None
        pred = predict(ex, model, prof, overlay)
        rows, unrep = compare(pred, G[ex['id']])
        rows_all += rows
        by_lang.setdefault(ex['language'], []).extend(rows)
        by_lang.setdefault('src:' + ex['id'].split('_')[0], []).extend(rows)
        lines.append('%s  %s %s %s  [%s]' % (ex['id'], ex['source'], ex['example'], ('p. ' if isinstance(ex['page'], int) else '') + str(ex['page']), prof or model))
        lines.append('  %s' % ex['sentence'])
        for c, mark, p, res in rows:
            form = label(ex, c)
            lines.append('  %-2s %-14s reported %-3s predicted %-18s %s' % (c, form, mark, p, '' if res == 'match' else '<< ' + res))
            if (verbose or res != 'match') and c in pred:
                lines.append(fmt_trace(pred[c]['trace']))
            if c in pred and pred[c]['lf']:
                lines.append('      Predicate sketch (partial, omits negation/modality): %s' % pred[c]['lf'])
        for c in unrep:
            lines.append('  %-2s %-14s (outside gold) predicted %s' % (c, label(ex, c), pred[c]['status']))
            if verbose:
                lines.append(fmt_trace(pred[c]['trace']))
        lines.append('')
    return lines, rows_all, by_lang

def mtable(results):
    keys = ['candidates','covered','matched','mismatch','uncovered','coverage', 'accuracy(covered)', 'precision', 'recall', 'F1', 'overgeneration', 'undergeneration']
    headers = {'accuracy(covered)':'acc_cov', 'overgeneration':'over', 'undergeneration':'under'}
    head = '%-16s %-12s' % ('run', 'subset') + ''.join('%11s' % headers.get(k,k) for k in keys)
    out = [head, '-' * len(head)]
    for name, lang, m in results:
        out.append('%-16s %-12s' % (name, lang) + ''.join(
            ('%11.4f' % m[k]) if isinstance(m[k], float) else ('%11d' % m[k]) for k in keys))
    return '\n'.join(out)

ABLATE = ['SYN-01a', 'SYN-01b', 'SYN-02b', 'SYN-04', 'LOG-01', 'LOG-02', 'LOG-03', 'LOG-04', 'LOG-05',
          'LOG-06', 'NUM-01', 'BLK-01', 'BLK-01w', 'BLK-02', 'BLK-03', 'CTX-01', 'CTX-02', 'MULT-01',
          'PRON-01', 'PRON-02', 'SRC-01', 'HL-ASYM', 'ZIJI-ANIM', 'N2014-BLK', 'S2018-AUTH', 'S2018-ANTILOC', 'S2018-AGR']

def match_table(which='main'):
    return {(e['id'], c): verdict == 'match'
            for e in X
            for c, _, _, verdict in compare(predict(e, 'M4', default_profile(e, which)), G[e['id']])[0]}

def ablation():
    from ablation_report import report
    return report(X, G, ABLATE)

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--id', nargs='+')
    ap.add_argument('--model', choices=['M0','M1','M2','M3','M4'])
    ap.add_argument('--profile', choices=sorted(PROFILES), help='M4 only, restrict to compatible forms')
    ap.add_argument('-v', action='store_true', help='print traces for matches too')
    ap.add_argument('--ablate', action='store_true', help='rule ablation table')
    a = ap.parse_args()
    if a.id:
        unknown = set(a.id) - {e['id'] for e in X}
        if unknown:
            ap.error('Unknown example ID: ' + ', '.join(sorted(unknown)))
    if a.profile:
        if a.model and a.model != 'M4':
            ap.error('--profile requires M4')
        a.model = 'M4'
        if a.id:
            for e in X:
                if e['id'] in a.id and a.profile not in ReflexiveKG[e['nominals']['r']['form']]['profiles']:
                    ap.error(a.profile + ' cannot analyze ' + e['id'])
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    if a.ablate:
        if a.id or a.model:
            ap.error('--ablate is a standalone run')
        txt = ablation(); print(txt)
        (Path(HERE)/'results'/'ablation.txt').write_text(txt + '\n', encoding='utf-8')
        sys.exit()
    if a.model:
        runs = [(a.model + (('-' + a.profile) if a.profile else ''), a.model, 'main', None)]
    else:
        runs = RUNS
    summary = []
    for name, model, which, ov in runs:
        lines, rows, by_lang = run(name, model, which, ov, a.id, a.v or bool(a.id), forced=a.profile)
        summary.append((name, 'all', metrics(rows)))
        for lg, rr in sorted(by_lang.items()):
            summary.append((name, lg, metrics(rr)))
        if a.id:
            print('== %s ==' % name); print('\n'.join(lines))
        else:
            (Path(HERE)/'results'/(name+'.txt')).write_text('\n'.join(lines), encoding='utf-8')
    tab = mtable(summary)
    print(tab)
    if not a.id:
        report = 'metrics_' + runs[0][0] + '.txt' if a.model else 'metrics.txt'
        (Path(HERE)/'results'/report).write_text(tab + '\n', encoding='utf-8')
