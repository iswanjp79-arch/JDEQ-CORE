import math, random, statistics

def z_score(xs, t=3.0):
    if len(xs)<2: return [False]*len(xs)
    m=statistics.fmean(xs); s=statistics.pstdev(xs)
    if s==0: return [False]*len(xs)
    return [abs((x-m)/s)>t for x in xs]

def _pct(s,p):
    k=(len(s)-1)*(p/100.0); f=int(math.floor(k)); c=int(math.ceil(k))
    return s[int(k)] if f==c else s[f]*(c-k)+s[c]*(k-f)

def iqr_flags(xs, f=1.5):
    if len(xs)<4: return [False]*len(xs)
    s=sorted(xs); q1=_pct(s,25); q3=_pct(s,75); i=q3-q1
    lo,hi=q1-f*i,q3+f*i
    return [(x<lo or x>hi) for x in xs]

def _c(n):
    if n<=1: return 1.0
    return 2*(math.log(n-1)+0.5772156649)-2*(n-1)/n

class _T:
    def __init__(s,X,h,mh,rng):
        if h>=mh or len(X)<=1: s.leaf=True; s.sz=len(X); return
        s.leaf=False; f=rng.randrange(len(X[0]))
        c=[r[f] for r in X]; lo,hi=min(c),max(c)
        if lo==hi: s.leaf=True; s.sz=len(X); return
        sp=rng.uniform(lo,hi); s.f=f; s.sp=sp
        s.l=_T([r for r in X if r[f]<sp],h+1,mh,rng)
        s.r=_T([r for r in X if r[f]>=sp],h+1,mh,rng)
    def path(s,x,d=0):
        if s.leaf: return d+_c(s.sz)
        return (s.l if x[s.f]<s.sp else s.r).path(x,d+1)

class IForest:
    def __init__(s,n=100,m=256,seed=42): s.n=n; s.m=m; s.seed=seed; s.t=[]; s.c=1.0
    def fit(s,X):
        rng=random.Random(s.seed); sub=min(s.m,len(X))
        mh=int(math.ceil(math.log2(max(sub,2)))); s.c=_c(sub)
        for _ in range(s.n):
            smp=[X[rng.randrange(len(X))] for _ in range(sub)]
            s.t.append(_T(smp,0,mh,rng))
        return s
    def score(s,x):
        if not s.t: return 0.5
        a=sum(t.path(x) for t in s.t)/len(s.t)
        return 2**(-a/max(s.c,1e-9))

def _euclidean(x, y):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(x, y)))

def lof(X, k=5):
    n = len(X)
    if n <= 1: return [1.0] * n
    if n <= k: k = max(1, n - 1)
    dists = [[_euclidean(X[i], X[j]) for j in range(n)] for i in range(n)]
    knn = []
    for i in range(n):
        idx = sorted(range(n), key=lambda j: dists[i][j])[1:min(k+1, n)]
        knn.append(idx)
    k_dist = [dists[i][knn[i][-1]] for i in range(n)]
    lrd = [0.0] * n
    for i in range(n):
        reach_dist = [max(k_dist[j], dists[i][j]) for j in knn[i]]
        lrd[i] = 1.0 / (sum(reach_dist) / len(reach_dist)) if sum(reach_dist) > 0 else 1.0
    lofs = [0.0] * n
    for i in range(n):
        lofs[i] = sum(lrd[j] for j in knn[i]) / (len(knn[i]) * lrd[i]) if lrd[i] > 0 else 1.0
    return lofs

def ensemble(scores):
    if not scores: return []
    n=len(scores[0]); out=[0.0]*n
    for s in scores:
        lo,hi=min(s),max(s); rg=hi-lo if hi>lo else 1.0
        for i in range(n): out[i]+=(s[i]-lo)/rg
    return [v/len(scores) for v in out]

def precision_at_k(scores,labels,k):
    if not scores: return 0.0
    k=min(k,len(scores)); idx=sorted(range(len(scores)),key=lambda i:-scores[i])[:k]
    return sum(labels[i] for i in idx)/k

def auprc(scores,labels):
    if not scores: return 0.0
    tp_=sum(labels)
    if tp_==0: return 0.0
    order=sorted(range(len(scores)),key=lambda i:-scores[i])
    tp=fp=0; ap=0.0; pr=0.0
    for i in order:
        if labels[i]: tp+=1
        else: fp+=1
        if labels[i]: rec=tp/tp_; ap+=(tp/(tp+fp))*(rec-pr); pr=rec
    return ap