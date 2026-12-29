"""Reconstructed A-F rerun. Requires the original frozen IDs and cleaner."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
from collections import Counter
from itertools import product
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score as ap,precision_recall_curve,confusion_matrix
from fetch import fetch
def run(exploratory=False, draws=2000):
    ids=Path('data/exploratory.csv' if exploratory else 'data/eligible_ids_min50.csv')
    print('Reanalysis with reconstructed cleaning. Historical equivalence unverified.')
    if not ids.exists():
        raise SystemExit('Missing original split or cleaner. See README. Use python audit.py for the aggregate check.')
    import text_cleaning_v2 as tc
    d=pd.read_csv(ids,dtype={'Post_ID':str})
    raw=pd.read_csv(fetch(),usecols=['Post_ID','Number_of_comments','Data'],dtype={'Post_ID':str})
    d=d.merge(raw,on='Post_ID',validate='1:1')
    d['dt']=pd.to_datetime(d.dt,format='mixed')
    d['clean']=d.Data.map(tc.clean)
    d['weekday']=d.dt.dt.dayofweek.astype(str)
    d['hour']=d.dt.dt.hour.astype(str)
    d['length']=d.clean.map(lambda s:np.log1p(len(tc.words(s))))
    d['letters']=d.clean.map(tc.mean_hebrew_letters)
    d['segments']=d.clean.map(tc.mean_segment_words)
    train=d[d.split=='train']
    if not d.clean.map(tc.eligible).all(): raise ValueError('Cleaner disagrees with sample eligibility')
    counts=Counter(w for s in train.clean for w in tc.heb_words(s))
    total=sum(counts.values())+len(counts)+1
    d['rarity']=d.clean.map(lambda s:np.mean([-np.log((counts[w]+1)/total) for w in tc.heb_words(s)]))
    d['n']=pd.to_numeric(d.Number_of_comments.astype(str).str.replace(',','',regex=False))
    cutoff=d[d.split=='train'].groupby('PageName').n.quantile(.75)
    assert d.PageName.isin(cutoff.index).all() and d.n.notna().all()
    d['y']=d.n.gt(d.PageName.map(cutoff)).astype(int)
    tr,va,te=[d[d.split==k] for k in ['train','validation','test']]
    assert len(d)==len(pd.read_csv(ids)) and d.Post_ID.is_unique
    assert all(set(x.y)=={0,1} for x in (tr,va,te))
    assert len(d)==len(tr)+len(va)+len(te)
    if not exploratory: assert (len(tr),len(va),len(te))==(5932,1081,2255)
    assert tr.dt.max()<va.dt.min() and va.dt.max()<te.dt.min()
    scores=pd.DataFrame({'Prior':np.repeat(tr.y.mean(),len(te))})
    cuts={'Prior':tr.y.mean()}
    for k in 'ABCDEF':
        rf=k in 'DE'
        nums=['length']+(['letters','segments','rarity'] if k in 'BEF' else [])
        transforms=[('numbers','passthrough' if rf else StandardScaler(),nums),('control',OneHotEncoder(handle_unknown='ignore'),['weekday','hour','PageName'])]
        if k in 'CF':
            transforms.append(('words',TfidfVectorizer(tokenizer=tc.words,token_pattern=None,lowercase=False,min_df=2,max_features=10000),'clean'))
        grid=[RandomForestClassifier(n_estimators=300,max_depth=a,min_samples_leaf=b,random_state=42,n_jobs=2) for a,b in product([5,10,None],[5,20])] if rf else [LogisticRegression(C=c,random_state=42,max_iter=3000) for c in [.01,.1,1,10]]
        best=-1
        for clf in grid:
            m=make_pipeline(ColumnTransformer(transforms),clf).fit(tr,tr.y)
            prob=m.predict_proba(va)[:,1]
            if ap(va.y,prob)>best:best,model,p=ap(va.y,prob),m,prob
        prec,rec,th=precision_recall_curve(va.y,p)
        cuts[k]=th[np.argmax(2*prec[:-1]*rec[:-1]/np.maximum(prec[:-1]+rec[:-1],1e-15))]
        scores[k]=model.predict_proba(te)[:,1]
    for k in scores:
        print(k,ap(te.y,scores[k]),confusion_matrix(te.y,scores[k]>=cuts[k]).ravel())
    scores.assign(Post_ID=te.Post_ID.values,page=te.PageName.values,y=te.y.values).to_csv('data/exploratory_scores.csv' if exploratory else 'data/local_scores.csv',index=False)
    pages,codes=np.unique(te.PageName,return_inverse=True)
    rng=np.random.default_rng(42)
    delta=[]
    for _ in range(draws):
        w=np.bincount(rng.integers(len(pages),size=len(pages)),minlength=len(pages))[codes]
        delta.append([ap(te.y,scores[b],sample_weight=w)-ap(te.y,scores[a],sample_weight=w) for a,b in ['AB','DE','CF']])
    print('95% intervals B-A, E-D, F-C',np.percentile(delta,[2.5,97.5],axis=0))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--exploratory', action='store_true')
    run(parser.parse_args().exploratory)
