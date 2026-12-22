from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import unicodedata
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reproduce as rep
from src import rules
from src.evaluator import compare
from src.predictor import predict, default_profile
from ablation_report import snapshot, diff

EX = {e["id"]:e for e in rep.read("inputs")}
HAND = rep.read("handout")
GOLD = rep.read("gold")
A,R,C,U = "ACCEPTED","REJECTED","CONTEXT_DEPENDENT","UNDETERMINED"

def check(ex):
    return predict(ex, "M4", default_profile(ex))

def item(n):
    return deepcopy(EX[HAND.get(n, n)])

def answers(ex):
    return {k:p["status"] for k,p in check(ex).items() if "+" not in k}

class RegisterAndSource(unittest.TestCase):
    def test_licensed_readings(self):
        for n,expected in [
            ("CP2026_81",dict(i=A,j=A,sp=A)),
            ("4b",dict(i=R,j=A,sp=R)), ("7b",dict(i=A,j=R,k=A,sp=R)),
            ("9b",dict(i=C,j=A,k=R,sp=R)), ("5",dict(i=R,j=A,k=A,sp=R)),
            ("10a",dict(i=A,j=A,sp=R))]:
            with self.subTest(n=n):
                self.assertEqual(answers(item(n)),expected)
    def test_opposite_dependencies(self):
        for n,kind in [("4b","local"),("5","ld"),("10a","local")]:
            p = check(item(n))
            self.assertEqual((p["j"]["kind"],p["sp"]["kind"]),(kind,"pron"))
            self.assertEqual(p["sp"]["trace"][-1][:2],("PRON-02",False))
            self.assertFalse(any(t[0]=="PRON-02" for t in p["j"]["trace"]))
    def test_toi_and_casefold(self):
        for form in ["Tôi","tôi",unicodedata.normalize("NFD","TÔI"),"Tao"]:
            e = item("4b")
            e["id"] = "synthetic"
            e["nominals"]["j"]["form"] = form
            e["tree"] = e["tree"].replace("tao",form)
            self.assertEqual(answers(e),dict(i=R,j=A,sp=R))
    def test_context_and_unused_nominal_ignored(self):
        e = item("CP2026_81")
        e["context"]["preceding"] = "tao"
        e["sentence"] = "tao " + e["sentence"]
        e["nominals"]["unused"] = dict(form="tao",person=1)
        self.assertEqual(answers(e)["sp"],A)
    def test_second_person_and_name(self):
        self.assertEqual(answers(item("CP2026_9b"))["sp"],A)
        e = item("4b")
        e["nominals"]["j"]["person"] = 3
        self.assertEqual(answers(e)["sp"],A)
    def test_no_substring(self):
        e = item("4b")
        e["nominals"]["j"]["form"] = "tao_extra"
        self.assertEqual(answers(e)["sp"],A)
    def test_one_rule_off(self):
        with patch.object(rules,"DISABLED",{"PRON-02"}):
            self.assertEqual(answers(item("4b")),dict(i=R,j=A,sp=A))
        with patch.object(rules,"DISABLED",{"PRON-01"}):
            self.assertEqual(answers(item("4b")),dict(i=R,j=A))
        self.assertEqual(answers(item("4b"))["sp"],R)
    def test_de_se_controls(self):
        # C&P (84), (85), embedded mình.
        for form,ds,sp,ld in [("tao",False,R,R),("tao",True,R,A),("mình",False,A,R)]:
            ex = item("4b")
            ex.update(id="probe",sentence=f"Lúc đó {form} nghĩ là mình sẽ thắng",
                      tree=f"[IP Lúc đó [DP:i {form}] [VP [V nghĩ] [CP là [IP [DP:r mình] [VP sẽ [V thắng]]]]]]",
                      nominals=dict(i=dict(form=form,person=1,number="sg",animate=True),
                                    r=dict(form="mình",reflexive=True)),
                      scenario=dict(de_se=dict(i=ds)))
            self.assertEqual(answers(ex),dict(i=ld,sp=sp))
    def test_v4_counterexample(self):
        ex=rep.register_probe("mình", False)
        self.assertEqual(rep.v4(ex)["sp"]["status"],R)
        self.assertEqual(answers(ex),dict(i=R,sp=A))
        self.assertEqual(answers(rep.register_probe("tao",False)),dict(i=R,sp=R))
        self.assertEqual(answers(rep.register_probe("tao",True)),dict(i=A,sp=R))
    def test_source(self):
        for n,expected in [("HL2001_79",R),("HL2001_fn18",A),("CP2026_7c",A)]:
            for m in ["M4 main","M4 alt"]:
                p=rep.run(item(n),m)["i"]
                self.assertEqual(p["status"],expected)
                self.assertIn("SRC-01",[x[0] for x in p["trace"]])
        self.assertEqual(answers(item("6a")),dict(i=A,m=R))
        self.assertEqual(rep.previous(item("HL2001_79"))["i"]["status"],U)
    def test_source_lexicon_not_id(self):
        e=item("HL2001_79")
        e["tree"]=e["tree"].replace("shibai","baogao")
        e["nominals"]["m"]["form"]="baogao"
        self.assertEqual(answers(e)["i"],A)
        e["tree"]=e["tree"].replace("baogao","unlisted")
        e["nominals"]["m"]["form"]="unlisted"
        self.assertEqual(answers(e)["i"],U)
    def test_handout(self):
        self.assertEqual(len(HAND),19)
        for m,total in zip(rep.MODELS,[37,42,42]):
            rows=[r for k in HAND.values() for r in compare(rep.run(EX[k],m),GOLD[k])[0]]
            self.assertEqual((len(rows),sum(r[-1]=="match" for r in rows)),(42,total))
    def test_audit(self):
        rows=rep.speaker_rows(HAND)
        self.assertEqual(len(rows),7)
        for runner,expected in [(rep.previous,4),(rep.v4,7),(check,7)]:
            self.assertEqual(sum(runner(EX[k])[index]["status"]==v for n,k,index,source,v in rows),expected)
    def test_scope_of_changes(self):
        for profile in ("main","alt"):
            old=snapshot(EX.values(),GOLD,profile,["PRON-02","SRC-01"])
            now=snapshot(EX.values(),GOLD,profile)
            changes=diff(old,now)
            self.assertEqual([(k,o,n) for g,k,o,n in changes if g!="unscored"],[(("HL2001_79","i"),U,R)])
            extra=[(k,o,n) for g,k,o,n in changes if g=="unscored"]
            self.assertEqual(len(extra),8)
            self.assertTrue(all(ix=="sp" and o==A and n==R for (k,ix),o,n in extra))
            self.assertEqual({n for n,k in HAND.items() if any(row[0][0]==k for row in extra)},{"4b","5","7b","9b","10a"})
    def test_mandarin_limits_remain_visible(self):
        for n in ("HL2001_73b","HL2001_74b","HL2001_75b"):
            self.assertEqual(compare(check(item(n)),GOLD[n])[0][0][-1],"mismatch")

if __name__=="__main__":
    unittest.main()
