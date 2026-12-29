"""Validate the published aggregate results without loading any posts."""
import csv
from pathlib import Path
root=Path(__file__).parent/'results'
def rows(name):
    with (root/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def check(ok,msg):
    if not ok:raise ValueError(msg)
def run():
    metrics={r[0].split()[1 if r[0][0].isdigit() else 0]:r for r in rows('table_05.csv') if r[1]!='—'}
    print('system,AP,CI,F1,precision,recall,accuracy')
    for k,c,*counts in rows('table_15.csv'):
        tn,fp,fn,tp=[int(i.replace(',','')) for i in counts]
        check(tp+fn==668 and tn+fp==1587,k)
        vals=[2*tp/(2*tp+fp+fn),tp/(tp+fp),tp/(tp+fn)]
        r=metrics[k]
        check([f'{i:.3f}' for i in vals]==r[3:],k)
        print(','.join([k,*r[1:],f'{(tp+tn)/2255:.4f}']))
    check(len(metrics)==7,'missing model')
    for a,b,v in [('A','B',.0621),('D','E',.0398),('C','F',.0007)]:
        check(abs(float(metrics[b][1])-float(metrics[a][1])-v)<.00011,'AP rounding')
    check(all(float(r[-1])>0 for r in rows('table_06.csv')),'sensitivity')
if __name__=='__main__':run()
