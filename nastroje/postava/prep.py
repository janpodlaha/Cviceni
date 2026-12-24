# měřítko 1,8 m, kostra, sevření prstů kolem osy
import json,numpy as np
from base import *
R=lambda a,t:(lambda c,s,a:np.eye(3)*c+s*np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])+(1-c)*np.outer(a,a))(np.cos(t),np.sin(t),a/np.linalg.norm(a))
def nrm(v):return v/np.linalg.norm(v)
def prep(mix=MIX):
    V,F,FT,VT,G=body(mix)
    B=[f for f,g in zip(F,G) if g=='body'];u=np.unique(np.concatenate(B))
    s=1.8/np.ptp(V[u,1]);y0=V[u,1].min();V=(V-[0,y0,0])*s
    S=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    J=lambda n:V[S['joints'][S['bones'][n[0]][n[1]]]].mean(0)
    jt={b:(J((b,'head')),J((b,'tail'))) for b in S['bones']}
    par={b:S['bones'][b]['parent'] for b in S['bones']}
    # vahy
    names=list(S['bones']);ix={n:i for i,n in enumerate(names)};WM=np.zeros((len(V),len(names)))
    for n,l in W.items():
        for i,w in l: WM[int(i),ix[n]]=w
    WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
    # prsty kolem osy: retez rotaci
    M={n:np.eye(4) for n in names};grip={}
    def rot(n,axis,ang):
        h=(M[par[n]]@np.r_[jt[n][0],1])[:3] if False else None
    out={}
    for sd,sg in(('L',1),('R',-1)):
        k=[jt[f'finger{i}-1.{sd}'][0] for i in(2,3,4,5)];wr=jt['wrist.'+sd][0];el=jt['lowerarm01.'+sd][0]
        row=nrm(k[0]-k[3]);fd=nrm(np.mean(k,0)-wr);pn=nrm(np.cross(row,fd))*sg   # smer dlane
        # ma mirit k ohybu prstu
        tip=np.mean([jt[f'finger{i}-3.{sd}'][1] for i in(2,3,4,5)],0)
        if np.dot(tip-np.mean(k,0),pn)<0: pn=-pn
        out[sd]=(row,fd,pn)
        H={}
        def chain(bones,angs,axis):
            T=np.eye(4)
            for b,a,ax in zip(bones,angs,axis):
                h=(T@np.r_[jt[b][0],1])[:3];A=np.eye(4);A[:3,:3]=R(ax if len(ax)==3 else ax,np.radians(a));A[:3,3]=h-A[:3,:3]@h;T=A@T;M[b]=T
        for i,(a1,a2,a3) in zip((2,3,4,5),((58,88,48),(62,90,50),(64,90,52),(66,88,52))):
            f=[f'finger{i}-{j}.{sd}' for j in(1,2,3)];d=nrm(jt[f[0]][1]-jt[f[0]][0]);ax=nrm(np.cross(d,pn))
            # nejdriv srovnat rozevreni prstu do smeru dlane
            flat=nrm(d-np.dot(d,row)*row);c=np.cross(d,flat);ang=np.arcsin(min(1,np.linalg.norm(c)));
            T0=np.eye(4)
            if ang>1e-4:
                h=jt[f[0]][0];T0[:3,:3]=R(c,ang*.9);T0[:3,3]=h-T0[:3,:3]@h
            ax=nrm(np.cross(flat,pn));T=T0
            for b,a in zip(f,(a1,a2,a3)):
                h=(T@np.r_[jt[b][0],1])[:3];A=np.eye(4);A[:3,:3]=R(ax,np.radians(a));A[:3,3]=h-A[:3,:3]@h;T=A@T;M[b]=T
        # palec pres prsty
        f=[f'finger1-{j}.{sd}' for j in(1,2,3)];T=np.eye(4)
        d=nrm(jt[f[1]][1]-jt[f[0]][0]);
        want=nrm(.62*fd+.62*pn-.1*row);c=np.cross(d,want);A=np.eye(4);h=jt[f[0]][0];A[:3,:3]=R(c,np.arcsin(min(1,np.linalg.norm(c)))*.95);A[:3,3]=h-A[:3,:3]@h;T=A@T;M[f[0]]=T
        ax=nrm(np.cross(want,-row))
        for b,a in((f[1],38),(f[2],48)):
            h=(T@np.r_[jt[b][0],1])[:3];A=np.eye(4);A[:3,:3]=R(ax,np.radians(a));A[:3,3]=h-A[:3,:3]@h;T=A@T;M[b]=T
    MM=np.array([M[n] for n in names]);Vh=np.c_[V,np.ones(len(V))]
    P=np.einsum('vb,bij,vj->vi',WM,MM,Vh)[:,:3]
    jn={b:tuple((M[b]@np.r_[x,1])[:3] for x in jt[b]) for b in names}
    return P,B,u,WM,names,jn,out
if __name__=='__main__':
    P,B,u,WM,names,jn,out=prep()
    for n in('root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L','upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L','foot.L'):print(n,jn[n][0].round(3),jn[n][1].round(3))
    print(out['L'])
    from rend import render
    m=np.full(len(P),-1);m[u]=range(len(u));f=[[m[i] for i in q] for q in B]
    c=jn['finger3-1.L'][0];render([(P[u],f,None)],'v2.png',[0,60,-60,150],res=(500,500),target=(c[0],-c[2],c[1]),dist=.75)
