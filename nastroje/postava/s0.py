# 1. krok: hladké tělo s jednoduchou hlavou -> s0.npz
import bpy,numpy as np
from prep import prep
from skimage.measure import marching_cubes
P,B,u,WM,names,jn,out=prep()
hd=P[u];h=hd[hd[:,1]>1.60];print('hlava',h.min(0),h.max(0))
# predek a zadek krku
for y in(1.53,1.55,1.57,1.59,1.61,1.65,1.7,1.75):
    q=hd[(abs(hd[:,1]-y)<.008)&(abs(hd[:,0])<.12)];print(y,q.min(0).round(3),q.max(0).round(3))
def ell(X,c,r):
    d=(X-np.array(c))/r;k0=np.linalg.norm(d,axis=-1);k1=np.linalg.norm(d/r,axis=-1);return k0*(k0-1)/np.maximum(k1,1e-9)
def cap(X,a,b,r1,r2):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((X-a)@d)/(d@d),0,1);return np.linalg.norm(X-a-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t)
def smin(a,b,k):
    h=np.maximum(k-abs(a-b),0)/k;return np.minimum(a,b)-h*h*k/4
def mesh_sdf(f,lo,hi,h):
    ax=[np.arange(l,q+h,h) for l,q in zip(lo,hi)];X=np.stack(np.meshgrid(*ax,indexing='ij'),-1);v,t,_,_=marching_cubes(f(X),0);return v*h+lo,(t if ((lambda a:np.einsum("ij,ij->i",a[:,0],np.cross(a[:,1],a[:,2])).sum())((v*h+lo)[t])>0) else t[:,::-1])
def head(X):
    d=ell(X,(0,1.712,.026),(.074,.088,.095))
    d=smin(d,ell(X,(0,1.655,.062),(.055,.078,.062)),.05)
    d=smin(d,cap(X,(0,1.70,.112),(0,1.60,.104),.012,.018),.045)   # naznak stredu obliceje
    d=smin(d,cap(X,(0,1.50,-.005),(0,1.66,.02),.05,.055),.03)
    d=smin(d,cap(X,(0,1.612,.082),(0,1.52,.05),.036,.034),.05)
    return d
hv,hf=mesh_sdf(head,np.array([-.1,1.42,-.12]),np.array([.1,1.83,.17]),.004)
# telo bez obliceje
V=P;faces=[f for f in B if V[f,1].mean()<1.588-.55*max(0,V[f,2].mean()-.045)]
us=np.unique(np.concatenate(faces));m=np.full(len(V),-1);m[us]=range(len(us))
bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(v,f):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(x) for x in v],[],[tuple(map(int,x)) for x in f]);o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);return o
o=obj(V[us],[[m[i] for i in f] for f in faces]);bpy.context.view_layer.objects.active=o
# subdivize a zaplneni krku
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.fill_holes(sides=0);bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
md=o.modifiers.new('s','SUBSURF');md.levels=2;bpy.ops.object.modifier_apply(modifier='s')
h=obj(hv,hf);h.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
o.data.remesh_voxel_size=.0019;bpy.ops.object.voxel_remesh()
bpy.ops.object.modifier_add(type='TRIANGULATE');bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name)
me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);t=np.empty(len(me.polygons)*3,'i');me.polygons.foreach_get('vertices',t);t=t.reshape(-1,3)
print(len(v),len(t))
# vyhlazeni: celkove jemne, u hlavy vic
import scipy.sparse as sp
def lap(v,t,mask,it,lam=.5):
    n=len(v);e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;D=sp.diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1));L=D@A;x=v.astype(float).copy();w=(lam*mask)[:,None]
    for _ in range(it):x+=w*(L@x-x)
    return x
hm=np.clip((v[:,1]-1.525)/.04,0,1)*(abs(v[:,0])<.12)
v=lap(v,t,np.ones(len(v)),3);v=lap(v,t,hm,260)
import trimesh
tm=trimesh.Trimesh(v,t,process=False);c=tm.split(only_watertight=False);print([len(x.vertices) for x in c][:5]);tm=max(c,key=lambda x:len(x.vertices))
np.savez('s0.npz',v=np.asarray(tm.vertices,'f'),t=np.asarray(tm.faces,'i'))
