"""Score labeled readings and list unreported candidates separately."""
MATCH = {
    'ok': {'ACCEPTED'},
    '*':  {'REJECTED'},
    '?':  {'MARGINAL'}, '??': {'MARGINAL'},
    '%':  {'CONTEXT_DEPENDENT', 'MARGINAL'},
    '?*': {'MARGINAL', 'REJECTED'},
    '#':  {'REJECTED'},
}

def compare(pred, gold):
    rows = []
    for c, mark in gold.items():
        p = pred.get(c, {}).get('status', 'MISSING')
        if p in ('UNDETERMINED', 'MISSING'): res = 'not covered'
        elif p in MATCH[mark]: res = 'match'
        elif mark == 'ok' and p == 'REJECTED': res = 'undergeneration'
        elif mark == '*' and p == 'ACCEPTED': res = 'overgeneration'
        else: res = 'mismatch'
        rows.append((c, mark, p, res))
    unrep = [c for c in pred if c not in gold and '+' not in c and ',' not in c]
    return rows, unrep

def metrics(all_rows):
    n = len(all_rows)
    cov = [r for r in all_rows if r[3] != 'not covered']
    m = sum(1 for r in cov if r[3] == 'match')
    tp = sum(1 for r in cov if r[1] == 'ok' and r[2] == 'ACCEPTED')
    fp = sum(1 for r in cov if r[1] != 'ok' and r[2] == 'ACCEPTED')
    fn = sum(1 for r in cov if r[1] == 'ok' and r[2] != 'ACCEPTED')
    P = tp / (tp + fp) if tp + fp else 0.0
    Rc = tp / (tp + fn) if tp + fn else 0.0
    F1 = 2 * P * Rc / (P + Rc) if P + Rc else 0.0
    return {
        'matched': m, 'covered': len(cov), 'uncovered': n-len(cov),
        'mismatch': sum(1 for r in cov if r[3] == 'mismatch'),
        'candidates': n, 'coverage': len(cov) / n if n else 0,
        'accuracy(covered)': m / len(cov) if cov else 0,
        'precision': P, 'recall': Rc, 'F1': F1,
        'overgeneration': sum(1 for r in cov if r[3] == 'overgeneration'),
        'undergeneration': sum(1 for r in cov if r[3] == 'undergeneration'),
    }
