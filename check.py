import csv,hashlib
from pathlib import Path
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==6000
assert len({(r['model'],r['fold'],r['policy'],r['budget']) for r in rows})==6000
for r in rows:
    assert 0<=int(r['found'])<=int(r['strict'])<=int(r['budget'])-int(r['ham'])
for k,g,h in [(50,228,0),(100,415,54)]:
    batch=[r for r in rows if r['model']=='char' and r['policy']=='0.75' and int(r['budget'])==k]
    assert sum(int(r['found']) for r in batch)==g and sum(int(r['ham']) for r in batch)==h
print('Consistency checks passed. Reference file byte match:',hashlib.sha256(Path('results.csv').read_bytes()).hexdigest()=='85de47776034eb001d27b831110f860163ddb2ae8bb567bf1f7685b2c30b7518')
