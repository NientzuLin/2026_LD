from pathlib import Path
import sys, unittest, copy
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import X,G,predict
from ablation_report import snapshot,diff
from src import rules

examples={e['id']:e for e in X}
class V3(unittest.TestCase):
    def test_animacy(self):
        for profile in ['HL2001','COLE2006']:
            pred=predict(examples['HL2001_3c'],'M4',profile)
            self.assertEqual((pred['i']['status'],pred['m']['status']),('ACCEPTED','REJECTED'))
        self.assertEqual(predict(examples['CP2026_fn8'],'M4','CP2026')['i']['status'],'ACCEPTED')
    def test_outer_subject(self):
        e=copy.deepcopy(examples['HL2001_3a'])
        e['tree']='[IP [DP:x wo] [VP [V renwei] [CP '+e['tree']+']]]'
        e['nominals']['x']=dict(form='wo',person=1,number='sg',animate=True)
        self.assertEqual(predict(e,'M4','HL2001')['i']['status'],'ACCEPTED')
        pred=predict(examples['HL2001_8a'],'M4','HL2001')
        self.assertEqual(pred['i']['trace'][-1][0],'BLK-01w')
    def counts(self,rid):
        base=snapshot(X,G,'main')
        trial=snapshot(X,G,'main',[rid])
        return Counter(c[0] for c in diff(base,trial))
    def test_coverage(self):
        stats=self.counts('NUM-01')
        self.assertEqual((stats['wrong'],stats['absent']),(3,2))
        self.assertEqual(self.counts('PRON-01')['absent'],10)
    def test_unscored(self):
        self.assertEqual(self.counts('ZIJI-ANIM'),{'unscored':5})
    def test_undecided(self):
        stats=self.counts('LOG-02')
        self.assertEqual((stats['wrong'],stats['undecided']),(2,63))
    def test_restoration(self):
        old=rules.DISABLED.copy()
        try:
            rules.DISABLED.add('LOG-05')
            with self.assertRaises(KeyError):
                snapshot(X,{},'main',['NUM-01'])
            self.assertEqual(rules.DISABLED,old|{'LOG-05'})
        finally:
            rules.DISABLED.clear()
            rules.DISABLED.update(old)

if __name__=='__main__':
    unittest.main()
