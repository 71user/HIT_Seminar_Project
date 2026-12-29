"""Exploratory repeat with automatic exact-text deduplication only."""
from pathlib import Path
import pandas as pd
import text_cleaning_v2 as tc
from fetch import fetch

def prepare(raw,date_col,dayfirst=False):
    d=raw.copy()
    assert d.Post_ID.is_unique and d.Post_ID.notna().all() and d.PageName.notna().all()
    d['dt']=pd.to_datetime(d[date_col],format='mixed',dayfirst=dayfirst,errors='raise')
    if d.dt.isna().any(): raise ValueError("Missing timestamps")
    d=d[(d.dt>='2019-01-01') & (d.dt<'2020-03-01')].copy()
    print('Within date range:',len(d))
    d['clean']=d.Data.fillna('').map(tc.clean)
    d=d[d.clean.map(tc.eligible)].sort_values(['dt','Post_ID']).drop_duplicates('clean').copy()
    d['split']='train'
    d.loc[d.dt>='2019-09-18','split']='validation'
    d.loc[d.dt>='2019-12-01','split']='test'
    n=d.loc[d.split=='train','PageName'].value_counts()
    return d.loc[d.PageName.isin(n[n>=50].index),['Post_ID','PageName','dt','split']]

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--date')
    parser.add_argument('--dayfirst',action='store_true')
    args=parser.parse_args()
    raw=pd.read_csv(fetch(),dtype={'Post_ID':str})
    if not args.date:
        print('Select a full timestamp column with --date. Columns:',list(raw.columns))
    else:
        result=prepare(raw,args.date,args.dayfirst)
        print('Exploratory split only:',result.split.value_counts())
        result.to_csv(Path('data/exploratory.csv'),index=False)
