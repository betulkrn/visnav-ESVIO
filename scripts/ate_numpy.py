# Historical one-off ATE/RPE script: TartanGround downtown-p2000, 10 Hz GT, epoch 1735689600.
# Needs DATA_ROOT and RUNS_ROOT. Usage: python3 ate_numpy.py <EXP-ID> [...]  (general: ate.py)
import numpy as np, sys, os
DATA=os.environ["DATA_ROOT"].rstrip("/")+"/"
RUNS=os.environ["RUNS_ROOT"].rstrip("/")+"/"
gt=np.loadtxt(DATA+"10-interim/tartanground/downtown-p2000/pose_lcam_front.txt")
tg=1735689600.0+0.1*np.arange(len(gt))
def umeyama(X,Y,scale):
    mx,my=X.mean(0),Y.mean(0); Xc,Yc=X-mx,Y-my
    S=Yc.T@Xc/len(X); U,D,Vt=np.linalg.svd(S); W=np.eye(3)
    if np.linalg.det(U)*np.linalg.det(Vt)<0: W[2,2]=-1
    R=U@W@Vt; s=(D*np.diag(W)).sum()/Xc.var(0).sum() if scale else 1.0
    t=my-s*R@mx; return s,R,t
for run in sys.argv[1:]:
    e=np.genfromtxt(RUNS+run+"/esvio_result_no_loop.csv",delimiter=",",skip_header=1)[:,:4]
    te=e[:,0]*1e-9; P=e[:,1:4]
    idx=np.round((te-1735689600.0)/0.1).astype(int); ok=(idx>=0)&(idx<len(gt))&(np.abs(tg[np.clip(idx,0,len(gt)-1)]-te)<0.02)
    P=P[ok]; G=gt[idx[ok],:3]; T=te[ok]
    L=np.linalg.norm(np.diff(G,axis=0),axis=1).sum()
    print("\n##",run,"matched",ok.sum(),"/",len(te),"duration %.1f s"%(T[-1]-T[0]),"GT path length %.1f m"%L)
    for sc in (False,True):
        s,R,t=umeyama(P,G,sc); A=(s*(R@P.T)).T+t; err=np.linalg.norm(A-G,axis=1)
        rmse=np.sqrt((err**2).mean())
        print(("Sim3" if sc else "SE3 ")+" align: scale=%.3f  ATE RMSE=%.2f m  mean=%.2f  max=%.2f  final=%.2f m  RMSE/path=%.2f %%"%(s,rmse,err.mean(),err.max(),err[-1],100*rmse/L))
        # RPE trans: 10 m and 1 s segments (displacement error in aligned world frame)
        cum=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))])
        for d in (10.0,):
            r=[]
            for i in range(len(G)):
                j=np.searchsorted(cum,cum[i]+d)
                if j>=len(G): break
                r.append(np.linalg.norm((A[j]-A[i])-(G[j]-G[i]))/(cum[j]-cum[i]))
            r=np.array(r); print("     RPE trans (%d m segment): mean=%.2f %%  RMSE=%.2f %%  n=%d"%(d,100*r.mean(),100*np.sqrt((r**2).mean()),len(r)))
        k=10; dd=np.linalg.norm((A[k:]-A[:-k])-(G[k:]-G[:-k]),axis=1)
        print("     RPE trans (1 s): RMSE=%.3f m"%np.sqrt((dd**2).mean()))
    # scale: ESVIO path length / GT
    Le=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); print("   ESVIO path length %.1f m  -> ratio %.3f"%(Le,Le/L))
    # error over time (SE3)
    s,R,t=umeyama(P,G,False); A=(R@P.T).T+t; err=np.linalg.norm(A-G,axis=1)
    q=len(err)//4; print("   SE3 error mean per quarter:", " ".join("%.2f"%err[i*q:(i+1)*q].mean() for i in range(4)))
