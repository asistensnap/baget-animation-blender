import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dasar import *; from concurrent.futures import ThreadPoolExecutor
D=np.load(SP+'l_tutup.npy'); ts=[0.0,0.25,1.5,2.95,4.0,5.6,7.2,7.5,7.75]
with ThreadPoolExecutor(4) as ex: F=list(ex.map(bingkai,ts))
np.savez(SP+'latar_f.npz',**{f't{i}':f for i,f in enumerate(F)})
for t,f in zip(ts,F):
    p,e,c=sejajar(D,f,(1290,300,1430,1300)); print(t,'geser latar kanan',p[2:].round(2),'selisih',round(e,2))
# peta beda antar bingkai: gelap = selalu latar
S=np.stack([kecil(f,4) for f in F]+[kecil(D,4)]); v=(S.max(0)-S.min(0)).max(-1); A=kecil(D,4).copy(); 
B=np.repeat(np.clip(v*3,0,255)[...,None],3,2)
for X in (A,B):
    for g in range(0,360,25): X[:,g]=X[:,g]*.6+90
    for g in range(0,640,25): X[g]=X[g]*.6+90
simpan(np.hstack([A,B,kecil(F[7],4)])[:470],SP+'latar1.png')
