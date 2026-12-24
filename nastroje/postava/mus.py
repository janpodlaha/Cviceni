# popis svalů: poloha, šířka, výška a směr vláken
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf
H=np.array([.113,.973,-.004]);K=np.array([.152,.53,.032]);A=np.array([.202,.074,.019])
S=np.array([.211,1.443,.022]);E=np.array([.388,1.246,.02]);W=np.array([.525,1.116,.213])
def nrm(v):return v/np.linalg.norm(v)
class Surf:
    def __init__(s,v,n):
        k=v[:,0]>-.02;s.v=v[k];s.n=n[k];s.tree=cKDTree(s.v)
    def ray(s,o,d,first=True,rad=.004):
        r=s.v-o;a=r@d;p=np.linalg.norm(r-a[:,None]*d,axis=1);k=(p<rad)&(a>0)&((s.n@d)>0)
        if not k.any():return s.ray(o,d,first,rad*1.6)
        q=a[k];i=np.where(k)[0][q.argmin() if first else q.argmax()];return s.v[i]
    # z pohledu zepredu/zezadu
    def F(s,x,y):
        return s.ray(np.array([x,y,-1.]),np.array([0,0,1.]),False)
    def B(s,x,y):
        return s.ray(np.array([x,y,1.]),np.array([0,0,-1.]),False)
    def cyl(s,a,b,ref,t,th):
        ax=nrm(b-a);z=nrm(ref-(ref@ax)*ax);l=np.cross(ax,z)   # viz nize smysl
        if s.lat@l<0:l=-l
        r=np.radians(th);return s.ray(a+(b-a)*t,nrm(np.cos(r)*z+np.sin(r)*l))
    def arm(s,t,th):s.lat=np.array([.744,.668,0]);return s.cyl(S,E,np.array([0,0,1.]),t,th)
    def fore(s,t,th):s.lat=np.array([.76,.65,0]);return s.cyl(E,W,np.array([-.38,.45,.81]),t,th)
    def leg(s,t,th):s.lat=np.array([1.,0,0]);return s.cyl(H,K,np.array([0,0,1.]),t,th)
    def shin(s,t,th):s.lat=np.array([1.,0,0]);return s.cyl(K,A,np.array([0,0,1.]),t,th)
    def T(s,y,th):s.lat=np.array([1.,0,0]);r=np.radians(th);return s.ray(np.array([0.004,y,.02]),np.array([np.sin(r),0,np.cos(r)]))
    def neck(s,t,th):r=np.radians(th);return s.ray(np.array([0.,1.50+.15*t,.012+.03*t]),np.array([np.sin(r),0,np.cos(r)]))
def muscles(q):
    F,B,arm,fore,leg,shin,T,neck=q.F,q.B,q.arm,q.fore,q.leg,q.shin,q.T,q.neck
    M=[];mm=.001
    # (jmeno, skupina, vyska mm, vlakna mm, [ ([body],[polosirky mm]) ])
    def m(n,g,h,st,*strands):M.append((n,g,h*mm,st*mm,strands))
    m('delt_f','df',4.5,.45,([F(.125,1.492),F(.17,1.475),arm(.12,28),arm(.32,48),arm(.52,74)],[8,14,16,13,5]),([F(.165,1.5),arm(.0,52),arm(.22,58),arm(.5,76)],[8,13,13,6]))
    m('delt_s','ds',4.5,.45,([F(.192,1.503),arm(.02,76),arm(.25,78),arm(.53,80)],[9,14,14,6]),([B(.2,1.5),arm(.02,100),arm(.25,97),arm(.52,84)],[9,13,13,6]))
    m('delt_r','dr',4.5,.45,([B(.17,1.488),arm(.02,124),arm(.22,117),arm(.5,90)],[9,14,14,6]),([B(.125,1.462),arm(.0,150),arm(.2,137),arm(.46,98)],[8,14,14,6]))
    m('serr','obl',3.2,.3,*[([T(1.338-.031*i,86-3*i),T(1.327-.033*i,68-3*i),T(1.308-.034*i,52-2*i)],[10,10,5]) for i in range(5)])
    m('scm','neck',4,.35,([F(.012,1.485),neck(.12,28),neck(.45,58),neck(.95,100)],[4,7,9,11]),([F(.05,1.492),neck(.25,55),neck(.6,74)],[5,7,7]))
    m('hyoid','neck',2.2,.3,([neck(.02,8),neck(.4,12),neck(.8,14)],[5,7,8]))
    m('scal','neck',2.5,.3,([neck(.05,88),neck(.35,102),neck(.75,122)],[8,9,9]))
    m('clav','bone',3,0,([F(.022,1.487),F(.07,1.494),F(.12,1.503),F(.175,1.508)],[7,5,5,6]))
    # paze
    m('bic_l','bic',5,.4,([arm(.24,22),arm(.45,17),arm(.66,15),arm(.84,8),arm(.97,2)],[8,16,17,11,4]))
    m('bic_s','bic',5,.4,([arm(.24,-14),arm(.45,-22),arm(.66,-20),arm(.84,-10),arm(.97,-2)],[8,16,17,11,4]))
    m('brach','bic2',4,.35,([arm(.5,66),arm(.72,54),arm(.95,38)],[6,11,7]),([arm(.6,-58),arm(.78,-50),arm(.97,-32)],[5,9,6]))
    m('corac','bic2',3,.3,([arm(.1,-52),arm(.3,-55),arm(.48,-62)],[7,9,4]))
    m('tri_lat','tri',5.5,.45,([arm(.2,138),arm(.42,122),arm(.62,122),arm(.78,136)],[8,18,18,8]))
    m('tri_long','tri',5.5,.45,([arm(.14,206),arm(.38,196),arm(.58,192),arm(.76,180)],[10,19,18,8]))
    m('tri_med','tri',3.5,.35,([arm(.58,238),arm(.76,228),arm(.93,212)],[7,11,6]),([arm(.7,112),arm(.83,122),arm(.95,138)],[5,8,5]))
    m('tri_ten','tri',1.6,.25,([arm(.66,158),arm(.82,168),arm(1.0,176)],[8,12,9]))
    m('brrad','fore',5,.4,([arm(.78,72),fore(.02,52),fore(.25,30),fore(.5,16),fore(.92,8)],[7,14,15,9,4]))
    m('ecr','fore',4.5,.4,([arm(.9,92),fore(.08,82),fore(.3,64),fore(.55,48),fore(.95,36)],[6,11,12,7,4]))
    m('edc','fore',4,.4,([fore(.02,112),fore(.22,102),fore(.5,92),fore(.95,82)],[6,11,10,5]))
    m('ecu','fore',4,.4,([fore(.05,142),fore(.28,136),fore(.55,130),fore(.97,125)],[7,11,9,4]))
    m('fcu','fore',4,.4,([fore(.0,222),fore(.25,205),fore(.55,212),fore(.95,226)],[7,13,10,4]))
    m('fds','fore',4,.4,([fore(.02,254),fore(.27,248),fore(.55,254),fore(.95,264)],[7,12,10,5]))
    m('fcr','fore',4.2,.4,([fore(.0,282),fore(.25,288),fore(.55,292),fore(.95,300)],[7,12,9,4]))
    m('pront','fore',4,.35,([arm(.96,-60),fore(.12,318),fore(.32,350)],[7,11,5]))
    # panev a nohy
    m('ilio','add',3.5,.4,([F(.115,1.045),F(.085,.985),leg(.12,-22),leg(.24,-40)],[9,14,13,6]),([F(.055,.97),leg(.1,-42),leg(.2,-58)],[10,13,7]))
    m('tfl','quad',4,.4,([T(1.06,66),leg(.02,66),leg(.2,76)],[8,14,7]))
    m('itb','ten',1.4,.2,([leg(.22,92),leg(.55,96),leg(.95,84)],[8,9,7]))
    m('sart','quad',3.6,.35,([T(1.055,56),leg(.08,28),leg(.24,-6),leg(.42,-42),leg(.62,-74),leg(.85,-98),shin(.02,-92),shin(.1,-62)],[6,10,11,11,11,10,8,5]))
    m('rf','quad',6,.5,([leg(.04,42),leg(.2,24),leg(.42,14),leg(.65,8),leg(.86,3)],[7,16,22,19,8]))
    m('vl','quad',6,.5,([leg(.14,70),leg(.38,60),leg(.62,50),leg(.82,40),leg(.95,26)],[11,25,25,17,7]))
    m('vm','quad',6.5,.5,([leg(.4,-20),leg(.6,-30),leg(.78,-38),leg(.91,-36),leg(1.0,-22)],[6,15,20,17,7]))
    m('add','add',5,.45,([F(.035,.94),leg(.12,-52),leg(.3,-72),leg(.5,-84)],[9,17,21,9]),([leg(.02,-82),leg(.2,-100),leg(.42,-108)],[9,15,10]))
    m('grac','add',3.2,.35,([leg(.14,-118),leg(.45,-112),leg(.75,-116),leg(1.0,-112)],[9,11,9,5]))
    m('bf','ham',6,.5,([leg(.14,166),leg(.38,152),leg(.65,140),leg(.88,126),shin(.03,112)],[12,21,18,10,5]))
    m('st','ham',6,.5,([leg(.14,186),leg(.4,192),leg(.66,204),leg(.88,222),shin(.02,240)],[11,19,15,8,4]))
    m('sm','ham',4,.4,([leg(.45,224),leg(.68,228),leg(.92,218)],[8,13,8]))
    m('pat','bone',5,0,([leg(.965,2),leg(1.0,2)],[20,20]))
    m('ta','calf',4.5,.4,([shin(.09,34),shin(.3,26),shin(.55,14),shin(.8,-4),shin(.97,-22)],[7,14,11,6,4]))
    m('edl','calf',3.5,.35,([shin(.1,58),shin(.35,50),shin(.65,38),shin(.97,8)],[6,9,8,4]))
    m('per','calf',4,.35,([shin(.08,86),shin(.32,82),shin(.6,88),shin(.85,108),shin(.99,124)],[6,11,10,6,4]))
    m('gas_l','calf',6,.45,([leg(.94,152),shin(.12,146),shin(.28,146),shin(.42,154)],[10,21,23,10]))
    m('gas_m','calf',6.5,.45,([leg(.94,208),shin(.12,218),shin(.3,220),shin(.47,210)],[10,22,25,11]))
    m('sol','calf',4.5,.35,([shin(.28,108),shin(.48,118),shin(.68,138),shin(.82,160)],[8,13,11,6]),([shin(.32,262),shin(.52,248),shin(.7,226),shin(.83,204)],[7,13,11,6]))
    m('ach','ten',3,.2,([shin(.52,180),shin(.7,180),shin(.86,180),shin(1.02,180)],[13,10,7,8]))
    return M
# svaly trupu jako plochy: pohled F zepredu, B zezadu, C rozvinuty valec (uhel, vyska)
POLY=[
 ('pec_c','pec','F',4.5,.4,.022,[(.010,1.474),(.05,1.482),(.10,1.490),(.14,1.484),(.185,1.455),(.212,1.43),(.205,1.417),(.15,1.424),(.08,1.434),(.010,1.446)],(.235,1.418)),
 ('pec_s','pec','F',7,.45,.034,[(.007,1.445),(.08,1.433),(.15,1.423),(.208,1.416),(.212,1.40),(.195,1.375),(.165,1.345),(.125,1.317),(.08,1.302),(.035,1.303),(.012,1.325)],(.24,1.412)),
 ('abs0','abs','F',5.5,.2,.017,[(.004,1.296),(.03,1.302),(.055,1.292),(.060,1.262),(.058,1.247),(.03,1.243),(.004,1.247)],None),
 ('abs1','abs','F',5.5,.2,.017,[(.004,1.241),(.03,1.237),(.060,1.241),(.066,1.215),(.064,1.189),(.035,1.184),(.004,1.188)],None),
 ('abs2','abs','F',5.5,.2,.017,[(.004,1.182),(.035,1.178),(.065,1.183),(.068,1.155),(.066,1.127),(.035,1.121),(.004,1.126)],None),
 ('abs3','abs','F',5,.3,.02,[(.003,1.119),(.035,1.115),(.066,1.12),(.064,1.06),(.052,1.0),(.03,.945),(.012,.925),(.003,.925)],(.012,.6)),
 ('obl','obl','C',4,.5,.03,[(37,1.245),(50,1.285),(62,1.262),(80,1.225),(97,1.185),(106,1.14),(106,1.10),(82,1.082),(60,1.05),(44,1.02),(39,1.06),(37,1.13)],'diag'),
 ('lat','lat','C',5.5,.5,.03,[(174,1.30),(150,1.345),(128,1.362),(106,1.372),(94,1.36),(93,1.31),(98,1.24),(107,1.17),(122,1.12),(143,1.098),(158,1.115),(163,1.16),(170,1.22)],(84,1.43)),
 ('erect','low','C',5,.4,.022,[(177.5,1.02),(168,1.03),(158,1.06),(155,1.10),(161,1.15),(168,1.21),(172,1.27),(177.5,1.28)],(168,2.2)),
 ('trap','trap','B',5,.5,.032,[(.003,1.60),(.035,1.59),(.052,1.555),(.10,1.520),(.165,1.504),(.178,1.489),(.13,1.466),(.098,1.45),(.062,1.40),(.032,1.335),(.004,1.255)],(.165,1.478)),
 ('trap_f','trap','F',3.5,.35,.014,[(.047,1.585),(.066,1.553),(.11,1.524),(.17,1.509),(.10,1.506),(.066,1.512),(.05,1.535)],(.2,1.505)),
 ('infra','trap','B',4.5,.45,.022,[(.088,1.437),(.13,1.455),(.175,1.464),(.205,1.445),(.175,1.41),(.135,1.378),(.098,1.352),(.08,1.375)],(.215,1.45)),
 ('teres','lat','B',4.5,.4,.016,[(.102,1.348),(.135,1.372),(.175,1.404),(.2,1.415),(.21,1.39),(.175,1.358),(.14,1.337),(.112,1.328)],(.24,1.42)),
 ('gmax','glut','B',7,.55,.04,[(.006,1.055),(.028,1.088),(.07,1.106),(.112,1.07),(.148,1.0),(.172,.93),(.168,.868),(.12,.878),(.06,.888),(.02,.905),(.006,.95)],(.2,.85)),
 ('gmed','glut','C',5,.45,.026,[(68,1.09),(90,1.115),(120,1.118),(138,1.092),(122,1.04),(107,.98),(96,.93),(86,.965),(76,1.03)],(96,.88)),
]
def polyfield(v,n,view,pts,ins,Rw):
    P=np.array(pts,float)
    if view=='C':
        th=np.degrees(np.arctan2(v[:,0],v[:,2]-.02));X=np.c_[th*.0023,v[:,1]];P=P*[.0023,1];ok=(v[:,0]<.205)&(v[:,1]<1.385)&(v[:,1]>.9);I=None if ins is None or ins=='diag' else np.array(ins)*[.0023,1]
    else:
        X=v[:,:2];ok=n[:,2]*(1 if view=='F' else -1)>-.12;I=None if ins is None else np.array(ins)
        if view=='F':ok&=v[:,2]>-.02
        else:ok&=v[:,2]<.06
    # zaoblit obrys
    Q=[];m=len(P)
    for i in range(m):
        p0,p1,p2,p3=P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,14,endpoint=False):
            cr=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3);Q.append(.55*cr+.45*(p1+(p2-p1)*t))
    Q=np.array(Q);lo=Q.min(0)-.03;hi=Q.max(0)+.03;ok&=(X>lo).all(1)&(X<hi).all(1);k=np.where(ok)[0];x=X[k]
    from matplotlib.path import Path
    ins_=Path(Q).contains_points(x);d,_=cKDTree(np.vstack([Q+(np.roll(Q,-1,0)-Q)*f for f in(0,.25,.5,.75)])).query(x)
    e=np.where(ins_,1-np.minimum(d/Rw,1),1+d/Rw)
    if I is None:lat=x[:,0]
    elif isinstance(I,str):lat=(x[:,0]*.75+x[:,1]*.66)
    else:
        r=x-I;lat=np.unwrap(np.arctan2(r[:,1],r[:,0])) if 0 else np.arctan2(r[:,1],r[:,0]);lat=np.where(lat<-1.57,lat+6.2832,lat)*np.linalg.norm(P.mean(0)-I)
    if view=='C' and ins=='diag':lat=x[:,0]*.62+x[:,1]*.78
    return k,e,lat,(np.linalg.norm(x-I,axis=1) if I is not None and not isinstance(I,str) else x[:,1])
def spline(P,w,step=.0015):
    P=np.array(P);w=np.array(w,float);n=len(P)
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[];ow=[]
    for i in range(n-1):
        p0,p1,p2,p3=Q[i:i+4];k=max(3,int(np.linalg.norm(p2-p1)/step))
        for t in np.linspace(0,1,k,endpoint=False):
            out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3));s=t*t*(3-2*t);ow.append(w[i]*(1-s)+w[i+1]*s)
    out.append(P[-1]);ow.append(w[-1]);return np.array(out),np.array(ow)
def field(v,n):
    """pro body v (x>=0) vrati posunuti, id svalu, okraj"""
    q=Surf(v,n);M=muscles(q);N=len(v)
    HH=np.zeros(N);poly=np.full(N,-1.);best=np.full(N,9.);second=np.full(N,9.);bid=np.full(N,-1);D=np.zeros(N);ST=np.zeros(N)
    rng=np.random.default_rng(3)
    for mi,(name,g,h,st,strands) in enumerate(M):
        idx={} ;acc=np.zeros(N);hl=np.zeros(N);near=np.full(N,9.);lat=np.zeros(N);along=np.zeros(N)
        for P,w in strands:
            c,cw=spline(P,np.array(w)*.001*(1.32 if g not in('bone','ten') else 1.1))
            for _ in range(4):
                _,i=q.tree.query(c);c=gf(q.v[i],7,axis=0,mode='nearest')
            _,i=q.tree.query(c);cn=gf(q.n[i],5,axis=0,mode='nearest');cn/=np.linalg.norm(cn,axis=1)[:,None];tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-12
            u=np.arange(len(c))*.0015;ln=u[-1];fe=np.clip(np.minimum(u,ln-u)/min(.03,ln*.33),0,1);fe=fe*fe*(3-2*fe);fe=np.ones_like(fe) if g=='bone' else fe;hh=(cw/cw.max())**.6*fe;tr=cKDTree(c);d,j=tr.query(v,distance_upper_bound=cw.max()*2.4);k=np.where(np.isfinite(d))[0];j=j[k]
            ok=np.einsum('ij,ij->i',n[k],cn[j])>.25;k=k[ok];j=j[ok]
            r=v[k]-c[j];b=np.cross(tg[j],cn[j]);side=np.einsum('ij,ij->i',r,b);al=np.einsum('ij,ij->i',r,tg[j])
            e=np.sqrt(side**2+al**2)/cw[j];fj=np.clip(fe[j]*1.05,0,1)**.7;e=np.where(e<1,1-(1-e)*fj,e+.4*(1-fj))
            acc[k]+=np.maximum(1-e*e*.5,0)**6 if len(strands)>1 else 0
            better=e<near[k];kk=k[better];near[kk]=e[better];lat[kk]=side[better]+rng.uniform(0,.004);along[kk]=j[better]*.0015;hl[kk]=hh[j[better]]
        if len(strands)>1: em=np.where(near<1,np.minimum(near,np.sqrt(np.maximum(0,2*(1-np.minimum(acc,1.)**(1/6))))),near)
        else: em=near
        lam=.0052;ph=lat/lam+.35*np.sin(along/.021+lat*300)+.2*np.sin(along/.009)
        s=(np.abs(np.sin(np.pi*ph))**.6-.6)*st*np.clip((1.25-em)*2.5,0,1)
        w=em<best;second[w]=best[w];ww=~w&(em<second);second[ww]=em[ww];best[w]=em[w];bid[w&(em<1.45)]=mi;bid[w&(em>=1.45)]=-1
        HH=np.where(w,1.4*h*hl*(1-(.14*np.minimum(near,1)**2 if len(strands)>1 else 0)),HH);ST=np.where(w,s,ST)
    names=[(m[0],m[1]) for m in M]
    for name,g,view,h,st,Rw,pts,ins in POLY:
        mi=len(names);names.append((name,g));k,e,lat,al=polyfield(v,n,view,pts,ins,Rw);em=np.full(N,9.);em[k]=e;la=np.zeros(N);la[k]=lat;a=np.zeros(N);a[k]=al
        prof=np.maximum(0,1-np.minimum(em,1)**2.1)**.85
        big=.5+.5*np.cos(2*np.pi*la/(.024 if name in('obl','lat','gmax','trap') else .02))   # svazky
        prof=prof*(1-(.2 if g!='abs' else 0)*(1-big)*np.clip((1-em)*2,0,1))
        ph=la/.0052+.35*np.sin(a/.021+la*260)+.2*np.sin(a/.009);s=(np.abs(np.sin(np.pi*ph))**.6-.6)*st*.001*np.clip((1-em)*3,0,1)
        w=em<best;second[w]=best[w];ww=~w&(em<second);second[ww]=em[ww];best[w]=em[w];bid[w&(em<1.05)]=mi;HH=np.where(w,h*.0012,HH);poly=np.where(w,prof,poly);ST=np.where(w,s,ST)
    b=np.clip((second-best)/.9,0,1);gr=1-np.exp(-4.5*b)
    D=np.where(poly>=0,HH*poly,HH*(.56*np.exp(-1.0*best**2)+.5*np.exp(-.5*best**2)*gr))
    return D,ST,bid,best,second,names
