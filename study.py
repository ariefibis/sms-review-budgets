"""Run with python study.py [path/to/sms.tsv]. No raw text is exported."""
import csv, hashlib, re, sys, urllib.request
from pathlib import Path
import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import CountVectorizer,TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold

url='https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv'
raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=40).read()
if hashlib.sha256(raw).hexdigest()!='7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d':
    raise ValueError('Different data snapshot')
labels,docs=zip(*(r.split('\t',1) for r in raw.decode().split('\n') if r))
y=np.array(labels)=='spam'
x=np.array(docs)
assert (len(y),sum(y))==(5574,747)
masked=np.array([re.sub(r'\d+',' NUM ',s.lower()) for s in docs])
B=CountVectorizer(binary=True,token_pattern=r'(?u)\b\w+\b').fit_transform(masked)
size=B.getnnz(axis=1)
def partition(threshold):
    edges=B@B.T
    edges.setdiag(0)
    edges.eliminate_zeros()
    a,b=edges.nonzero()
    edges.data[:]=(edges.data>=threshold*(size[a]+size[b]-edges.data))
    edges.eliminate_zeros()
    return connected_components(edges,directed=False)[1]
g=partition(.65)
strict=partition(.85)
print('groups, positive groups, mixed, largest, empty',len(set(g)),len(set(g[y])),len(set(g[y])&set(g[~y])),np.bincount(g).max(),sum(size==0))
def promote(order,keys):
    seen=set()
    first,rest=[],[]
    for i in order:
        (rest if keys[i] in seen else first).append(i)
        seen.add(keys[i])
    return first+rest
def diverse(order,V,t):
    first,rest=[],[]
    sims=(V[order]@V[order].T).toarray()
    blocked=np.zeros(len(order),bool)
    for k,i in enumerate(order):
        if blocked[k]:
            rest.append(i)
        else:
            first.append(i)
            blocked |= sims[k]>=t
        if len(first)==100: break
    return first+rest
with open('results.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow('fold model budget policy test spam groups AP found ham unique strict'.split())
    for fold,(train,test) in enumerate(StratifiedGroupKFold(5,shuffle=True,random_state=42).split(x,y,g)):
        assert not set(g[train])&set(g[test])
        V=TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2).fit_transform(x[test])
        for name,options in [('word',{}),('char',dict(analyzer='char',ngram_range=(3,5)))]:
            vec=TfidfVectorizer(min_df=2,**options)
            model=LogisticRegression(max_iter=1000,solver='liblinear',random_state=42).fit(vec.fit_transform(x[train]),y[train])
            score=model.decision_function(vec.transform(x[test]))
            ap=average_precision_score(y[test],score)
            order=np.argsort(-score,kind='stable')
            queues={'score':order,'exact':promote(order,x[test]),'mask':promote(order,masked[test])}
            for t in [.6,.75,.9]:
                queues[str(t)]=diverse(order,V,t)
            for policy,q in queues.items():
                for k in range(1,101):
                    ids=test[q[:k]]
                    assert len(set(ids))==k
                    pos=ids[y[ids]]
                    w.writerow([fold,name,k,policy,len(test),sum(y[test]),len(set(g[test][y[test]])),round(ap,6),len(set(g[pos])),k-len(pos),len(set(x[pos])),len(set(strict[pos]))])
