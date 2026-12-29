import tempfile,os,unittest
from unittest.mock import patch
from pathlib import Path
import pandas as pd
import train,rebuild, text_cleaning_v2 as tc
from START_HERE import find
from contextlib import redirect_stdout
from io import StringIO

class Tests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(tc.clean('שָׁלוֹם #BG19 (צילום: א) https://x.com'),'שלום')
        self.assertEqual(tc.words('צה"ל 17 🚀'),['צה"ל'])
        self.assertFalse(tc.eligible('שלום world'))
        self.assertEqual(tc.mean_segment_words('שלום עולם! יום 3.5 טוב'),2)
    def test_run(self):
        rows=[]
        for j in range(2):
            for date,n in [('2019-01-01',60),('2019-11-30',20),('2019-12-01',20)]:
                for i in range(n):
                    k=len(rows)
                    rows.append((str(k),str(j),date,'בית '+chr(1488+k%20)+chr(1488+k//20)+' עולם '* (i%4),i%20))
        raw=pd.DataFrame(rows,columns=['Post_ID','PageName','date','Data','Number_of_comments'])
        old=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                Path('data').mkdir()
                raw.to_csv('fake.csv',index=False)
                d=rebuild.prepare(raw,'date')
                self.assertEqual(len(d),200)
                d.to_csv('data/exploratory.csv',index=False)
                Path('refit_v3.py').touch()
                buf=StringIO()
                with redirect_stdout(buf):find(tmp)
                self.assertIn('refit_v3.py',buf.getvalue())
                from sklearn.ensemble import RandomForestClassifier
                def small(**kw):
                    kw['n_estimators']=3
                    return RandomForestClassifier(**kw)
                with patch.object(train,'fetch',return_value='fake.csv'),patch.object(train,'RandomForestClassifier',small):
                    train.run(True,draws=10)
                scores=pd.read_csv('data/exploratory_scores.csv')
                self.assertEqual(len(scores),40)
                self.assertFalse(scores.isna().any().any())
            finally:os.chdir(old)
if __name__=='__main__':unittest.main()
