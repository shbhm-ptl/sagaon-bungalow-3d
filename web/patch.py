import json,sys,numpy as np;from scipy.spatial import cKDTree
j=json.load(open('out/scene.json'));P=j['parts'];V=np.fromfile('out/v.bin',np.float32).reshape(-1,10)
if sys.argv[1]=='geo':
    g=np.arange(361).reshape(19,19);b=np.unique(np.r_[g[0],g[-1],g[:,0],g[:,-1]]);i=c=0
    while i<len(P)-1:
        a,d=P[i],P[i+1]
        if a['n']==361 and d['n']==361 and a['m']==d['m']:
            A=V[a['v0']+b,:3];D=V[d['v0']+b,:3]
            if np.linalg.norm(A-D,axis=1).max()<.02:m=(A+D)/2;V[a['v0']+b,:3]=m;V[d['v0']+b,:3]=m;c+=1;i+=2;continue
        i+=1
    g=np.arange(5005).reshape(55,91);b=np.unique(np.r_[g[0],g[-1],g[:,0],g[:,-1]]);inn=np.setdiff1d(np.arange(5005),b);h=0
    for p in P:
        if p['n']==5005 and j['mats'][p['m']]['n']=='velvet':
            X=V[p['v0']:p['v0']+5005,:3];B=X[b].astype(float);w,e=np.linalg.eigh(np.cov(B.T));n=e[:,0];n=n*np.sign((X[inn].mean(0)-B.mean(0))@n);X[b]-=(n*1.45*.0254).astype(np.float32);h+=1
    V.tofile('out/v.bin');print('pillows',c,'headboards',h)
else:
    for s in(0,1):
        l=np.load(f'out/lv{s}.npy').reshape(-1,3)
        for i,p in enumerate(P):
            if p['n']==5005 and j['mats'][p['m']]['n']=='velvet':
                G=l[p['v0']:p['v0']+5005].reshape(55,91,3)
                for r in(1,0):k=r+1;G[r,:]=np.maximum(G[r,:],G[k,:]);G[-1-r,:]=np.maximum(G[-1-r,:],G[-1-k,:]);G[:,r]=np.maximum(G[:,r],G[:,k]);G[:,-1-r]=np.maximum(G[:,-1-r],G[:,-1-k])
                l[p['v0']:p['v0']+5005]=G.reshape(-1,3);q=P[i+1];a=slice(q['v0'],q['v0']+q['n']);e=l[a];m=e.mean(1);X=V[a,:3];ok=m>.3*np.median(m[m>1e-4]);d,k=cKDTree(X[ok]).query(X[~ok]);e[~ok]=e[ok][k]*.9;l[a]=e;print('light',s,(~ok).sum())
        np.save(f'out/lv{s}.npy',l.reshape(-1))
    # plain storage rooms: soften the wall light so no patches show
    from scipy.ndimage import gaussian_filter as G
    AW,AH=j['atlas'];RN=j['roomNames'];names=[m['n'] for m in j['mats']];L=np.load('out/lm0.npy').reshape(AH,AW,3);done=set()
    for p in P:
        if RN[p['r']] not in('closet5','closet4','closet3','store','storage','tank','hall3') or names[p['m']]!='paint':continue
        u=V[p['v0']:p['v0']+p['n'],8:10]
        if u[:,0].max()<0:continue
        x0,y0=np.floor(u.min(0)*[AW,AH]).astype(int);x1,y1=np.ceil(u.max(0)*[AW,AH]).astype(int);k=(x0,y0,x1,y1)
        if k in done:continue
        done.add(k);a=L[y0:y1,x0:x1];w=(a.sum(2)>1e-4).astype(np.float32);b=G(w,9)+1e-6
        for c in range(3):s=G(a[...,c]*w,9)/b;m=np.median(a[...,c][w>0]) if w.any() else 0;a[...,c]=np.where(w>0,s*.85+np.minimum(a[...,c],m*2.5)*.15,s)
    np.save('out/lm0.npy',L.reshape(-1));print('soft walls',len(done))
