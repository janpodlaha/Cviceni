# 3. krok: zjednodušení, kraťasy, textury, váhy kostí -> ../../postava.js
import bpy,numpy as np,json,base64,io,sys,time
from scipy.spatial import cKDTree
from PIL import Image
from prep import prep
from sculpt import normals,L
import xatlas,scipy.sparse as sp
t0=time.time()
P,B,u,WM,names,jn,out=prep()
z=np.load('s1.npz');hv=z['v'];ht=z['t'];nm=z['names'];bid=z['bid'];hn=normals(hv,ht)
s0=np.load('s0.npz')['v'].astype(float)
def decim(v,t,n):
    bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('m');m.vertices.add(len(v));m.vertices.foreach_set('co',np.asarray(v,'f').ravel());m.loops.add(len(t)*3);m.loops.foreach_set('vertex_index',np.asarray(t,'i').ravel());m.polygons.add(len(t));m.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype='i'));m.update();m.validate()
    o=bpy.data.objects.new('o',m);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(t);bpy.ops.object.modifier_apply(modifier='d');d=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');m=o.data
    a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);b=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',b);return a.reshape(-1,3).astype(float),b.reshape(-1,3)
lv,lt=decim(hv,ht,42000);print('low',len(lv),len(lt),time.time()-t0)
ln=normals(lv,lt)
# ---- kratasy: vyhlazeny povrch, odsazeni
H=jn['upperleg01.L'][0];K=jn['lowerleg01.L'][0]
def cutf(v):  # <0 uvnitr
    ax=np.abs(v[:,0]);p=np.c_[ax,v[:,1:]];d=(K-H)/np.linalg.norm(K-H);tl=(p-H)@d
    return np.maximum(np.maximum(v[:,1]-(1.045-.02*np.clip(v[:,2]/.1,-1,1)),tl-.185),ax-.3)
La=L(s0,ht);sv=hv*.5+s0*.5
reg=np.clip(-(cutf(s0)-.05)/.03,0,1)
for _ in range(90):sv=sv+.6*reg[:,None]*(La@sv-sv)
sn=normals(sv,ht)
for _ in range(10):sn=La@sn
sn/=np.linalg.norm(sn,axis=1)[:,None]
sv=np.where((np.einsum('ij,ij->i',hv-sv,sn)>0)[:,None],hv,sv)  # nikdy pod telem
for _ in range(14):sv=sv+.5*reg[:,None]*(La@sv-sv)
sv=sv+sn*.0068
# presny rez podle hranice
c=cutf(sv);neg=c[ht]<0;k=neg.sum(1);keep=[ht[k==3]];nv=[sv];cnt0=len(sv);ed={}
def cutp(a,b):
    global cnt0
    q=(min(a,b),max(a,b))
    if q not in ed:
        t=c[a]/(c[a]-c[b]);nv.append((sv[a]+(sv[b]-sv[a])*t)[None]);ed[q]=cnt0;cnt0+=1
    return ed[q]
add=[]
for f,ng in zip(ht[(k==1)|(k==2)],neg[(k==1)|(k==2)]):
    if ng.sum()==1:
        i=int(np.argmax(ng));a,b,d=f[i],f[(i+1)%3],f[(i+2)%3];add.append((a,cutp(a,b),cutp(a,d)))
    else:
        i=int(np.argmin(ng));a,b,d=f[i],f[(i+1)%3],f[(i+2)%3];p,q=cutp(a,b),cutp(a,d);add+=[(p,b,d),(p,d,q)]
sv=np.vstack(nv);ft=np.vstack(keep+[np.array(add)]);us=np.unique(ft);mp=np.full(len(sv),-1);mp[us]=range(len(us))
shv,sht=decim(sv[us],mp[ft],9000)
# lem dovnitr
e=np.r_[sht[:,[0,1]],sht[:,[1,2]],sht[:,[2,0]]];key=np.sort(e,1);uq,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True);be=e[cnt[inv.ravel()]==1]
shn=normals(shv,sht);bi=np.unique(be);mp=np.full(len(shv),-1);mp[bi]=np.arange(len(bi))+len(shv);shv=np.r_[shv,shv[bi]-shn[bi]*.007];sht=np.r_[sht,np.c_[be[:,1],be[:,0],mp[be[:,0]]],np.c_[be[:,1],mp[be[:,0]],mp[be[:,1]]]]
print('kratasy',len(shv),len(sht))
# telo pod kratasy pryc
cl=cutf(lv);lt=lt[~(cl[lt]<-.009).all(1)]
lv=lv-ln*(np.clip((.006-cl)/.006,0,1)*.005)[:,None]
us=np.unique(lt);mp=np.full(len(lv),-1);mp[us]=range(len(us));lv=lv[us];ln=ln[us];lt=mp[lt]
# ---- UV
at=xatlas.Atlas();at.add_mesh(lv.astype('f'),lt.astype('uint32'),ln.astype('f'));co=xatlas.ChartOptions();co.max_iterations=2;co.normal_deviation_weight=1.0;co.max_cost=6.;po=xatlas.PackOptions();po.resolution=2048;po.padding=5;po.bilinear=True;po.create_image=False
at.generate(co,po);vm,ix,uv=at[0];print('uv',len(vm),at.chart_count,at.utilization,time.time()-t0)
V=lv[vm];N=ln[vm];T=ix.astype(int)
# ---- rasterizace UV
R=2048;px=uv*R;tri=np.full((R,R),-1,'i');bc=np.zeros((R,R,3),'f')
for i,f in enumerate(T):
    a,b,c=px[f];x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,R);y1=min(y1,R)
    X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(d)<1e-9:continue
    w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w2=1-w0-w1;m=(w0>=-.002)&(w1>=-.002)&(w2>=-.002)
    tri[y0:y1,x0:x1][m]=i;bc[y0:y1,x0:x1][m]=np.stack([w0,w1,w2],-1)[m]
yy,xx=np.where(tri>=0);ti=tri[yy,xx];w=bc[yy,xx];pos=np.einsum('ij,ijk->ik',w,V[T[ti]]);nn=np.einsum('ij,ijk->ik',w,N[T[ti]]);nn/=np.linalg.norm(nn,axis=1)[:,None];print('texely',len(pos)/R/R,time.time()-t0)
tr=cKDTree(hv);d,j=tr.query(pos,k=4,workers=2);wk=1/(d+2e-4)**2
ok=np.einsum('ikj,ij->ik',hn[j],nn)>.1;wk=wk*ok+1e-9;wk/=wk.sum(1)[:,None];tn=np.einsum('ik,ikj->ij',wk,hn[j]);tn/=np.linalg.norm(tn,axis=1)[:,None]
bad=np.einsum('ij,ij->i',tn,nn)<.35;tn[bad]=nn[bad];print('bad',bad.sum())
# dutiny (rychy) ve dvou meritkach
hh=z['D']+z['ST']
def cav(it):
    x=hh.copy()
    for _ in range(it):x=La@x
    return x-hh
c1=cav(5);c2=cav(70);ao=1-np.clip(c1/.00035,-.3,1)*.34-np.clip(c2/.0016,-.3,1)*.5
ao=np.clip(ao,.25,1.18);A=np.einsum('ik,ik->i',wk,ao[j]);print('ao',np.percentile(ao,[1,5,25,50,75,99]))
# tecny prostor jako three.js perturbNormal2Arb
f=T[ti];e1=V[f[:,1]]-V[f[:,0]];e2=V[f[:,2]]-V[f[:,0]];g1=uv[f[:,1]]-uv[f[:,0]];g2=uv[f[:,2]]-uv[f[:,0]]
fn=np.cross(e1,e2);ar=np.einsum('ij,ij->i',fn,fn)[:,None]
gu=(np.cross(e2,fn)*g1[:,:1]+np.cross(fn,e1)*g2[:,:1])/ar;gv=(np.cross(e2,fn)*g1[:,1:]+np.cross(fn,e1)*g2[:,1:])/ar
gu-=nn*np.einsum('ij,ij->i',gu,nn)[:,None];gv-=nn*np.einsum('ij,ij->i',gv,nn)[:,None]
sc=1/np.sqrt(np.maximum((gu**2).sum(1),(gv**2).sum(1)))[:,None];Tg=gu*sc;Bg=gv*sc
MX=np.stack([Tg,Bg,nn],-1);ab=np.linalg.solve(MX,tn[...,None])[...,0];ab/=np.linalg.norm(ab,axis=1)[:,None]
def dil(img,mask,n=8):
    m=mask.copy();im=img.astype('f')
    for _ in range(n):
        acc=np.zeros_like(im);cn=np.zeros(m.shape,'f')
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
            s=np.roll(im,(dy,dx),(0,1));k=np.roll(m,(dy,dx),(0,1));acc+=s*(k[...,None] if im.ndim==3 else k);cn+=k
        new=(~m)&(cn>0);im[new]=(acc[new]/(cn[new][:,None] if im.ndim==3 else cn[new]));m|=new
    return im
mask=tri>=0;NM=np.full((R,R,3),127.5,'f');NM[...,2]=255;NM[yy,xx]=(ab*.5+.5)*255;NM=dil(NM,mask)
AO=np.full((R,R),200.,'f');AO[yy,xx]=A/1.2*255;AO=dil(AO,mask)
GR=['','df','ds','dr','pec','lat','trap','abs','obl','bic','tri','fore','quad'];al={'bic2':'bic'}
gi=np.array([GR.index(al.get(g,g)) if al.get(g,g) in GR else 0 for _,g in nm]);hid=np.where(bid>=0,gi[bid],0)
ID=np.zeros((R,R),'f');ID[yy,xx]=hid[j[:,0]];ID=dil(ID,mask).round()
def flip(a):return a   # uv.y pocitano od horniho radku, textura flipY=false
Image.fromarray(np.clip(NM,0,255).astype('uint8')).save('normal.jpg',quality=86,subsampling=0)
Image.fromarray(np.clip(AO,0,255).astype('uint8')).resize((1024,1024),Image.BOX).save('ao.jpg',quality=88)
Image.fromarray((ID[::2,::2]*16).astype('uint8')).save('id.png',optimize=True)
# ---- vahy
BN=['gp','ga','gc','gh']+[b+s for s in'LR' for b in('k','u1','u2','u3','f1','f2','f3','hd','t','c','ft')]
bx={n:i for i,n in enumerate(BN)}
def mapw(n):
    s=n[-1] if n[-2:] in('.L','.R') else '';b=n[:-2] if s else n
    if b in('root','pelvis'):return{'gp':1}
    sp_={'spine05':{'gp':.7,'ga':.3},'spine04':{'gp':.3,'ga':.7},'spine03':{'ga':1},'spine02':{'ga':.3,'gc':.7},'spine01':{'gc':1},'breast':{'gc':1},'neck01':{'gc':.65,'gh':.35},'neck02':{'gc':.35,'gh':.65},'neck03':{'gc':.1,'gh':.9}}
    if b in sp_:return sp_[b]
    if b=='clavicle':return{'k'+s:.75,'gc':.25}
    if b=='shoulder01':return{'k'+s:1}
    if b.startswith('upperarm'):return{'U'+s:1}
    if b.startswith('lowerarm'):return{'F'+s:1}
    if b=='wrist' or b.startswith('metacarpal') or b.startswith('finger'):return{'hd'+s:1}
    if b.startswith('upperleg'):return{'t'+s:1}
    if b.startswith('lowerleg'):return{'c'+s:1}
    if b=='foot' or b.startswith('toe'):return{'ft'+s:1}
    return{'gh':1}
ex=BN+['UL','UR','FL','FR'];ei={n:i for i,n in enumerate(ex)};C=np.zeros((len(names),len(ex)))
for i,n in enumerate(names):
    for k,q in mapw(n).items():C[i,ei[k]]+=q
WC=(WM@C)[u];Pu=P[u]
kt=cKDTree(Pu)
def skin(v,t):
    d,j=kt.query(v,k=5);w=1/(d+.002)**2;w/=w.sum(1)[:,None];W=np.einsum('ik,ikj->ij',w,WC[j])
    W[v[:,1]>1.66]=np.eye(len(ex))[ei['gh']]
    La=L(v,t)
    for _ in range(6):W=.5*W+.5*(La@W)
    O=W[:,:len(BN)].copy()
    for s,sg in(('L',1),('R',-1)):
        for g,(a,b),ks in(('U',(jn['upperarm01.'+s][0],jn['lowerarm01.'+s][0]),(.12,.5,.88)),('F',(jn['lowerarm01.'+s][0],jn['wrist.'+s][0]),(.12,.55,.95))):
            tt=np.clip((v-a)@(b-a)/((b-a)@(b-a)),0,1);q=W[:,ei[g+s]]
            lo=np.clip((tt-ks[0])/(ks[1]-ks[0]),0,1);hi=np.clip((tt-ks[1])/(ks[2]-ks[1]),0,1);p=g.lower()
            O[:,bx[p+'1'+s]]+=q*(1-lo);O[:,bx[p+'2'+s]]+=q*lo*(1-hi);O[:,bx[p+'3'+s]]+=q*hi
    i=np.argsort(-O,1)[:,:4];w=np.take_along_axis(O,i,1);w/=w.sum(1)[:,None];w8=np.floor(w*255+.5).astype(int);w8[:,0]+=255-w8.sum(1);return i.astype('u1'),w8.astype('u1')
si,sw=skin(lv,lt);si=si[vm];sw=sw[vm];ssi,ssw=skin(shv,sht);shn=normals(shv,sht)
# ---- uchop
g={}
for s in'LR':
    pts=[]
    for f in(2,3,4,5):
        a=jn[f'finger{f}-1.{s}'];b=jn[f'finger{f}-2.{s}'];c=jn[f'finger{f}-3.{s}'];pts.append(np.mean([a[0],a[1],b[1],c[1]],0))
    g[s]=np.mean(pts,0)
J={k:[jn[n][e].round(5).tolist() for n in(m,)][0] for k,m,e in(('SL','upperarm01.L',0),('EL','lowerarm01.L',0),('WL','wrist.L',0),('HL','upperleg01.L',0),('KL','lowerleg01.L',0),('AL','foot.L',0),('CL','clavicle.L',0))}
J['row']=out['L'][0].round(5).tolist();J['grip']=g['L'].round(5).tolist();print(J)
def q16(a,lo,hi):return np.round((a-lo)/(hi-lo)*65535).astype('<u2')
lo=np.minimum(V.min(0),shv.min(0));hi=np.maximum(V.max(0),shv.max(0));buf=b'';acc={}
def put(n,a):
    global buf
    a=np.ascontiguousarray(a);
    while len(buf)%4:buf+=b'\0'
    acc[n]=[len(buf),a.size,a.dtype.str[1:]];buf+=a.tobytes()
put('p',q16(V,lo,hi));put('n',np.round(N*127).astype('i1'));put('uv',np.round(uv*65535).astype('<u2'));put('si',si);put('sw',sw);put('i',T.astype('<u2'))
put('sp',q16(shv,lo,hi));put('sn',np.round(shn*127).astype('i1'));put('ssi',ssi);put('ssw',ssw);put('six',sht.astype('<u2'))
b64=lambda b:base64.b64encode(b).decode()
js='/* Postava: tvar těla vychází z MakeHuman (CC0), svaly domodelované pro tuto aplikaci. Generovaný soubor, neupravovat ručně. */\nself.BODY='+json.dumps({'lo':lo.tolist(),'hi':hi.tolist(),'acc':acc,'bones':BN,'J':J,'groups':GR})+';\nBODY.bin="'+b64(buf)+'";\n'+''.join(f'BODY.{k}="data:image/{m};base64,{b64(open(f,"rb").read())}";\n' for k,m,f in(('normal','jpeg','normal.jpg'),('ao','jpeg','ao.jpg'),('id','png','id.png')))
import pathlib;open(pathlib.Path(__file__).resolve().parents[2]/'postava.js','w',encoding='utf-8').write(js);print('js',len(js)/1e6,'verts',len(V),'t',time.time()-t0)
