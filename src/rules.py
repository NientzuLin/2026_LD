"""Rules return (outcome, note). None indicates insufficient information."""

from .kb import SpeakerClashes

SOURCES = {
    "PRON-02": "C&P §4.5.1, pp. 33 to 36, (81) to (85): register of independent speaker mình",
    "SRC-01": "H&L §4.3, (79) and fn. 18: local sub-command alone gives no LD Source",
    "SYN-01a": "H&L (2), (4c): local antecedent inside the governing category (Condition A)",
    "SYN-01b": "C&P (45b): local antecedent is a co-argument",
    "SYN-02":  "H&L (3b); C&P (3), (4), (40)-(44): subject orientation",
    "SYN-02b": "H&L (41a): an experiencer object is an internal Self; C&P (6a), fn. 11 (surface experiencer, underlying subject status left open)",
    "SYN-03":  "C&P (5); H&L §4.3: local antecedent c-commands the reflexive",
    "SYN-04":  "H&L (3c), (76)-(78), §4.3; Tang 1989: possessor of an inanimate subject (sub-command)",
    "LOG-01":  "C&P (21), fn. 8: LD antecedent is animate (local mình is not)",
    "LOG-02":  "H&L §3.2.2 (39)-(40); C&P (17)-(20), fn. 22, (45c): in an attitude context the antecedent is a de se attitude holder",
    "LOG-03":  "C&P (33)-(39), (45d): empathy locus, detected by the thân mến 'dear' test",
    "LOG-04":  "H&L (45)-(46), (35c), fn. 9: causal adjunct -> conscious Pivot; temporal adjunct -> marginal",
    "LOG-05":  "H&L (27), (43): reflexive inside a co-argument DP; antecedent must be conscious of the event",
    "LOG-06":  "Charnavel 2019b via C&P §3.2: a perceiver holds a sensory perspective (empathy locus)",
    "BLK-01":  "H&L (48a), (49)-(54); C&P (47)-(54): 1st/2nd person inside DDR(a) blocks a",
    "BLK-01w": "H&L (48b), fn. 12, (73b)-(75b): a 1st/2nd-person non-subject outside the DDR blocks more weakly",
    "BLK-02":  "C&P (48): 1st/2nd person is the default empathy locus (SAP-EH)",
    "BLK-03":  "Cole et al. 2006: 61 = C&P (13): any 1st/2nd or deictic PIVOT in the sentence blocks",
    "CTX-01":  "C&P (58)-(60), (64): discourse topic becomes empathy locus (T-EH > SAP-EH)",
    "CTX-02":  "C&P (61): an attitude holder inside a causal clause is foregrounded as empathy locus",
    "NUM-01":  "H&L (57)-(61), fn. 13-14; C&P (78)-(80), fn. 18: LD antecedent is semantically singular; no split antecedents",
    "MULT-01": "H&L (48d), (55)-(56); C&P (86)-(90): reflexives under one logophoric operator take the same perspective",
    "PRON-01": "C&P §4.5, (81), fn. 19-20: mình also has a homophonous 1st-person pronoun use (speaker)",
    "ZIJI-ANIM": "Tang 1989 via H&L ms. 33-34: ziji is inherently [+animate], also when bound locally (cf. mình, C&P fn. 8)",
    "HL-ASYM": "H&L (11b-c), fn. 2: 1st/2nd-person LD antecedent over a 3rd-person local subject is '?'",
}

DISABLED = set()          # rule IDs switched off for ablation (main.py --ablate)
def off(rid): return rid in DISABLED

def PRON_02(target, first_person):
    """Check the independent pronoun. Indexed anaphoric readings bypass this rule."""
    if off("PRON-02"):
        return True, "register check disabled"
    incompatible = SpeakerClashes.get(target, ())
    clashes = [f"{idx}={form}" for idx, form in first_person if form in incompatible]
    if clashes:
        return False, "speaker pronoun conflicts in register with " + ", ".join(clashes)
    return True, "no listed register clash for the independent speaker pronoun"


def SRC_01(F):
    """Limited LD test for a possessor in an inanimate subject of an indicating predicate."""
    if off("SRC-01") or F["InGC"].value or not F["SubComInanimate"].value:
        return None, "not applicable"
    if F["SourceNoun"].value is False and F["Emp"].value is not True:
        return False, "non-source noun outside the local domain, no independent perspective supplied"
    if F["SourceNoun"].value is True:
        return True, "source noun supports attribution to its possessor, check LD licensing"
    return None, "no lexical decision"


def SYN_01a(F):  # governing category + c-command (Condition A)
    if off('SYN-01a'): return (False, 'disabled')
    return (F['InGC'].value and F['CCom'].value, 'InGC=%s CCom=%s' % (F['InGC'].value, F['CCom'].value))

def SYN_01b(F):  # co-argument
    if off('SYN-01b'): return (False, 'disabled')
    return (F['CoArg'].value and F['CCom'].value, 'CoArg=%s' % F['CoArg'].value)

def SYN_02(F, allow_subcommand=False):   # subject orientation (ziji: sub-commanders count)
    ok = F['Subj'].value or (allow_subcommand and F['SubComInanimate'].value)
    return (ok, 'Subj=%s%s' % (F['Subj'].value, ' SubCom(inanimate)=%s' % F['SubComInanimate'].value if allow_subcommand else ''))

def SYN_02b(F):  # experiencer object of a psych verb
    if off('SYN-02b'): return (False, 'disabled')
    return (F['Exp'].value, 'experiencer of psych verb, stimulus contains r=%s' % F['Exp'].value)

def SYN_03(F):
    return (F['CCom'].value, 'CCom=%s' % F['CCom'].value)

def SYN_04(F):
    if off('SYN-04'): return (False, 'disabled')
    return (F['SubComInanimate'].value, 'SubCom=%s inanimate container=%s' % (F['SubCom'].value, F['SubComInanimate'].value))

def LOG_01(F):
    if off('LOG-01'): return (True, 'disabled')
    v = F['Anim'].value
    return (None if v == 'unknown' else v, 'animate=%s' % v)

def LOG_02(F):   # attitude holder; in an attitude context de se is required
    if off('LOG-02'): return (None, 'disabled')
    if not F['Att'].value: return (None, 'not an attitude context of this candidate')
    if F['DeSe'].value is False: return (False, 'attitude holder (%s) but the scenario is non-de se' % F['DDR'].note)
    return (True, 'attitude holder via %s (de se: %s)' % (F['DDR'].note, F['DeSe'].value))

def LOG_03(F):   # empathy locus, only from the independent 'dear' test, never from the judgment
    if off('LOG-03'): return (None, 'disabled')
    v = F['Emp'].value
    return (None if v == 'unknown' else v, 'empathy-locus test: %s' % v)

def LOG_04(F):   # adjunct clauses
    if off('LOG-04'): return (None, 'disabled')
    t = F['Adj'].value
    if t == 'cause': return (True, 'causal adjunct: antecedent is conscious of the cause')
    if t == 'time':  return ('marginal', 'temporal adjunct: no consciousness implied (only with speaker empathy)')
    return (None, 'not in an adjunct of the candidate\'s clause')

def LOG_05(F):   # reflexive inside a co-argument DP (relative clause etc.)
    if off('LOG-05'): return (None, 'disabled')
    if not F['Rel'].value: return (None, 'not inside a co-argument DP')
    if F['Aware'].value is False: return ('marginal', 'inside co-argument DP, antecedent unaware of the event')
    return (True, 'inside co-argument DP (aware: %s)' % F['Aware'].value)

def LOG_06(F):
    if off('LOG-06'): return (None, 'disabled')
    return (F['Percept'].value or None, 'perceiver of the embedded event=%s' % F['Percept'].value)

def ZIJI_ANIM(F):
    if off('ZIJI-ANIM'): return (True, 'disabled')
    v = F['Anim'].value
    return (None if v == 'unknown' else v, 'antecedent animate=%s' % v)

def NUM_01(F):
    if off('NUM-01'): return (True, 'disabled')
    v = F['Sg'].value
    return (None if v == 'unknown' else v, 'semantically singular=%s' % v)

def CTX_01(F):
    if off('CTX-01'): return (False, 'disabled')
    return (F['Topic'].value is True, 'discourse topic=%s' % F['Topic'].value)

def CTX_02(F):
    if off('CTX-02'): return (False, 'disabled')
    return (F['InCausal'].value, 'attitude holder inside a causal clause=%s' % F['InCausal'].value)

def MULT_01(r1, r2):
    """r1, r2: dicts {'ref': referent, 'type': 'local'|'ld'|'pron', 'op': id of the LogP/DDR or None}.
    Same operator -> same perspective: no pron+logophoric mix (C&P (87)), no two different LD
    antecedents (H&L (55)-(56))."""
    if off('MULT-01'): return (True, 'disabled')
    if r1['type'] == 'ld' and r2['type'] == 'ld' and r1['ref'] != r2['ref']:
        return (False, 'two different LD antecedents = two internal speakers (H&L (56h-i))')
    if r1['op'] is not None and r1['op'] == r2['op']:
        kinds = {r1['type'], r2['type']}
        if 'pron' in kinds and kinds != {'pron'} and r1['ref'] != r2['ref']:
            return (False, 'pronominal and logophoric mình under the same OP_LOG (C&P (87c-d))')
    return (True, 'compatible')
