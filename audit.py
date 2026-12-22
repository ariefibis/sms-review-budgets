"""Exploratory v1.1 audit. Run python audit.py /path/to/sms.tsv from the repo root."""
import csv, hashlib, sys, re
from pathlib import Path
from collections import Counter
from math import comb
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

def read(path, digest):
    b = Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=digest:
        raise ValueError('Expected the v1.0 snapshot for '+str(path))
    return b.decode().splitlines()

# Validate complete published trajectories, including every adjacent depth.
rows = read('results.csv','85de47776034eb001d27b831110f860163ddb2ae8bb567bf1f7685b2c30b7518')
ref = {}
for r in csv.DictReader(rows):
    m, f, p, k = r['model'],int(r['fold']),r['policy'],int(r['budget'])
    v = np.array([int(r[x]) for x in ('found','ham','strict','unique')])
    step = v-ref.get((m,f,p,k-1),np.zeros(4))
    assert min(step)>=0 and max(step)<=1 and step[0]<=step[2] and step[1]+step[2]<=1
    ref[m,f,p,k]=v
assert len(ref)==6000
source = read(sys.argv[1],'7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d')
labels, docs = zip(*(s.split('\t',1) for s in source))
x=np.array(docs)
y=np.array(labels)=='spam'
# Independent grouping by set comparisons and union-find, in first-row order.
tokens=[set(re.findall(r'\w+',re.sub(r'\d+',' NUM ',s.lower()).lower())) for s in x]
def groups(t):
    parent=list(range(len(x)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    index={}
    for i,a in enumerate(tokens):
        candidates=set()
        for word in a:
            candidates.update(index.setdefault(word,[]))
            index[word].append(i)
        for j in candidates:
            b=tokens[j]
            if min(len(a),len(b)) < t*max(len(a),len(b)): continue
            common=len(a&b)
            if common>=t*(len(a)+len(b)-common):
                u,v=root(i),root(j)
                parent[max(u,v)]=min(u,v)
    return np.unique([root(i) for i in range(len(x))],return_inverse=True)[1]
g,h=groups(.65),groups(.85)
assert len(set(g))==4878 and len(set(g[y]))==446
def metrics(ids):
    a=ids[y[ids]]
    return np.array([len(set(g[a])),len(ids)-len(a),len(set(h[a])),len(set(x[a]))])
def expected(ids,k):
    a=ids[y[ids]]
    def coverage(z):
        return sum(1-comb(len(ids)-n,k)/comb(len(ids),k) for n in Counter(z[a]).values())
    return np.array([coverage(g),k*(len(ids)-len(a))/len(ids),coverage(h),coverage(x)])
def select(order,features,limit):
    # Greedy independent set with a score-ordered fallback.
    pool=order[:limit]
    mat=features[pool]
    good,bad=[],[]
    blocked=set()
    for j,item in enumerate(pool):
        if j in blocked:
            bad.append(item)
        else:
            good.append(item)
            if len(good)==100: break
            sims=(mat@mat[j].T).tocoo()
            blocked.update(sims.row[sims.data>=.75])
    return np.array((good+bad)[:100])
def chars():
    return TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2)
with open('sensitivity.csv','w',newline='') as file:
    w=csv.writer(file)
    w.writerow('seed depth policy groups legitimate strict strings'.split())
    for seed in (42,43,44,45,46):
        totals={}
        for f,(tr,te) in enumerate(StratifiedGroupKFold(5,shuffle=True,random_state=seed).split(x,y,g)):
            assert set(g[tr]).isdisjoint(g[te])
            vec=chars()
            clf=LogisticRegression(solver='liblinear',random_state=42,max_iter=1000).fit(vec.fit_transform(x[tr]),y[tr])
            X=vec.transform(x[te])
            rank=np.argsort(-clf.decision_function(X),kind='stable')
            B=chars().fit_transform(x[te])
            queues={'score':rank,'batch':select(rank,B,len(te)),'train':select(rank,X,len(te)),'cap100':select(rank,B,100)}
            for k in (50,75,100):
                for policy,q in queues.items():
                    a=metrics(te[q[:k]])
                    if seed==42 and policy in ('score','batch'):
                        assert np.array_equal(a,ref['char',f,'score' if policy=='score' else '0.75',k])
                    totals[k,policy]=totals.get((k,policy),0)+a
                totals[k,'random100']=totals.get((k,'random100'),0)+expected(te[rank[:100]],k)
        for (k,p),a in totals.items():
            w.writerow([seed,k,p,*np.round(a,4)])
        print(seed,'complete',flush=True)
