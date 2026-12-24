# 2. krok: vymodelování svalů na tělo -> s1.npz
import numpy as np,trimesh,scipy.sparse as sp
from mus import field
z=np.load('s0.npz');v=z['v'].astype(float);t=z['t']
def normals(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v)
    for i in range(3):
        for k in range(3):n[:,k]+=np.bincount(t[:,i],f[:,k],len(v))
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def L(v,t):
    n=len(v);e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1
    return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
if __name__=='__main__':
    n=normals(v,t);La=L(v,t);ns=n.copy()
    for _ in range(6):ns=La@ns
    ns/=np.linalg.norm(ns,axis=1)[:,None]
    m=np.where(v[:,0]<0,-1.,1.)[:,None]*[1,0,0]+[0,1,1]
    D,ST,bid,best,second,names=field(v*m,ns*m)
    for _ in range(2):D=.5*D+.5*(La@D)
    low=v
    for _ in range(12):low=low+.5*(La@low-low)
    x=low+ns*(D+ST-.0012)[:,None]
    np.savez('s1.npz',v=x,t=t,bid=bid,best=best,D=D,ST=ST,names=np.array(names))
    print(names.__len__())
