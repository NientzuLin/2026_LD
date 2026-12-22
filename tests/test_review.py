import sys, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import main, check_handout as h
from src import rules

def cli(*args):
    return subprocess.run([sys.executable,'-X','utf8=0',str(ROOT/'main.py'),*args],
                          capture_output=True,cwd=ROOT,encoding='utf-8')

class Review(unittest.TestCase):
    def test_profile_really_switches(self):
        a=cli('--model','M4','--profile','COLE2006','--id','HL2001_11b')
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertIn('[COLE2006]',a.stdout)
        self.assertIn('predicted ACCEPTED',a.stdout)
        b=cli('--profile','HL2001','--id','HL2001_11b')
        self.assertIn('predicted MARGINAL',b.stdout)
    def test_profile_subset(self):
        _,rows,groups=main.run('test','M4','main',None,forced='COLE2006')
        self.assertEqual(len(rows),95)
        self.assertNotIn('vi',groups)
    def test_invalid_arguments(self):
        for args in [('--id','bad_id'),('--model','M2','--profile','CP2026'),
                     ('--profile','COLE2006','--id','CP2026_69b'),('--model','M8')]:
            self.assertEqual(cli(*args).returncode,2)
    def test_utf8(self):
        a=cli('--model','M4','--id','CP2026_69b')
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertIn('Tân',a.stdout)
    def test_scores(self):
        _,rows,_=main.run(*main.RUNS[4])
        m=main.metrics(rows)
        self.assertEqual([m[k] for k in ('matched','covered','candidates','mismatch','uncovered')],[208,211,211,3,0])
    def test_v10(self):
        self.assertIn("42 labeled readings: {'match': 42}",'\n'.join(h.check()))
    def test_competitor_set(self):
        self.assertEqual(h.sensitivity(),[('CP2026_69b','i','ACCEPTED','REJECTED')])
    def test_annotation_contrast(self):
        a,b=h.EX['CP2026_9a'],h.EX['CP2026_59']
        self.assertEqual(a['tree'],b['tree'])
        self.assertEqual(a['nominals'],b['nominals'])
        self.assertEqual([main.predict(e,'M4','CP2026')['i']['status'] for e in (a,b)],['REJECTED','ACCEPTED'])

if __name__=='__main__':
    unittest.main()
