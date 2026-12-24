# načtení základního těla MakeHuman a namíchání typu postavy (MIX)
import numpy as np,json,sys,pathlib
D=str(pathlib.Path(__file__).resolve().parent/'makehuman/makehuman/data')+'/'
def load():
    V=[];F=[];FT=[];VT=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]];F.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 for x in q]);G.append(g)
    return np.array(V),F,FT,np.array(VT),G
def target(n):
    i=[];d=[]
    for l in open(D+'targets/'+n+'.target'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split();i.append(int(p[0]));d.append([float(x) for x in p[1:4]])
    return np.array(i,int),np.array(d,float).reshape(-1,3)
def body(mix):
    V,F,FT,VT,G=load()
    for n,w in mix.items():
        i,d=target(n);V[i]+=d*w
    return V,F,FT,VT,G
MIX={'macrodetails/caucasian-male-young':1,'macrodetails/universal-male-young-maxmuscle-averageweight':.75,'macrodetails/universal-male-young-averagemuscle-averageweight':.25,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':.8}
if __name__=='__main__':
    V,F,FT,VT,G=body(MIX)
    from collections import Counter
    print(len(V),Counter(G).most_common(6));B=[f for f,g in zip(F,G) if g=='body'];u=np.unique(np.concatenate(B));print(len(u),len(B),V[u].min(0),V[u].max(0))
    W=json.load(open(D+'rigs/default_weights.mhw'));print(list(W['weights'].keys()))
    np.save('V.npy',V)
