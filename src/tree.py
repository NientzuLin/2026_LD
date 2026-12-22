"""Bracketed trees with indexed DPs, e.g. [IP [DP:i Lisi] [VP [V hen] [DP:r ziji]]]."""
import re

class Node:
    def __init__(self, label, index=None, parent=None):
        self.label, self.index, self.parent = label, index, parent
        self.children, self.words = [], []
    def __repr__(self):
        return '%s%s' % (self.label, ':' + self.index if self.index else '')
    @property
    def text(self):
        out = []
        for c in self.children:
            out.append(c.text if isinstance(c, Node) else c)
        return ' '.join(out)

def parse(s):
    toks = re.findall(r'\[|\]|[^\s\[\]]+', s)
    stack, root = [], None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == '[':
            lab = toks[i + 1]; i += 1
            label, _, idx = lab.partition(':')
            n = Node(label, idx or None, stack[-1] if stack else None)
            if stack: stack[-1].children.append(n)
            else: root = n
            stack.append(n)
        elif t == ']':
            stack.pop()
        else:
            stack[-1].children.append(t)
        i += 1
    return root

def nodes(root):
    out = [root]
    for c in root.children:
        if isinstance(c, Node): out += nodes(c)
    return out

def find(root, index):
    for n in nodes(root):
        if n.index == index: return n
    return None

def ancestors(n):
    out = []
    while n.parent is not None:
        n = n.parent; out.append(n)
    return out

def dominates(a, b):
    return a in ancestors(b)

def c_commands(a, b):
    """a c-commands b iff a does not dominate b and the first branching node above a dominates b."""
    if a is b or dominates(a, b) or dominates(b, a): return False
    p = a.parent
    while p is not None and len(p.children) < 2:   # words count as daughters: [DP [DP:i A] de jiaoao] branches
        p = p.parent
    return p is not None and dominates(p, b)

def clause(n):
    """Minimal IP containing n (n itself excluded)."""
    for a in ancestors(n):
        if a.label == 'IP': return a
    return None

def subject_of(ip):
    """Spec,IP = the first DP daughter of IP."""
    for c in ip.children:
        if isinstance(c, Node) and c.label == 'DP': return c
    return None

def is_subject(n):
    return n.parent is not None and n.parent.label == 'IP' and subject_of(n.parent) is n

def container_dp(n):
    """For a possessor DP: the DP that immediately contains it (e.g. [DP:m [DP:k wo] de mama])."""
    p = n.parent
    return p if p is not None and p.label == 'DP' else None

def verb_of(ip):
    """The V head of the VP in this IP (first V found under the IP's VP, not inside embedded clauses)."""
    for c in ip.children:
        if isinstance(c, Node) and c.label == 'VP':
            for d in c.children:
                if isinstance(d, Node) and d.label == 'V': return d
    return None

CLAUSAL = ('CP', 'GerP', 'IP')

def vp_of(ip):
    for c in ip.children:
        if isinstance(c, Node) and c.label == 'VP': return c
    return None

def complement_cp(ip):
    """CP or GerP complement, including a clause inside an object DP."""
    vp = vp_of(ip)
    if vp is None: return None
    for d in vp.children:
        if isinstance(d, Node) and d.label in ('CP', 'GerP'): return d
    for d in vp.children:
        if isinstance(d, Node) and d.label == 'DP' and any(n.label in CLAUSAL for n in nodes(d)[1:]): return d
    return None

def connective(cp):
    """The word of a [C x] daughter of an adjunct CP, if any."""
    for d in cp.children:
        if isinstance(d, Node) and d.label == 'C': return d.text
    return None

def adjunct_cps(ip):
    """CP daughters of an IP (not inside its VP) = clausal adjuncts or sentential subjects."""
    return [c for c in ip.children if isinstance(c, Node) and c.label == 'CP']

def internal_args(ip):
    """DP daughters of the IP's VP, plus DPs inside PP daughters of that VP."""
    vp = vp_of(ip); out = []
    if vp is None: return out
    for d in vp.children:
        if not isinstance(d, Node): continue
        if d.label == 'DP': out.append(d)
        if d.label == 'PP': out += [x for x in d.children if isinstance(x, Node) and x.label == 'DP']
    return out

def path_has_dp(r, top):
    """True if some DP node other than r lies on the path from r up to (not including) top."""
    for a in ancestors(r):
        if a is top: return False
        if a.label == 'DP': return True
    return False
