# Latar bersih + topeng Bu Yati
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dasar import *
D=np.load(SP+'l_tutup.npy').copy(); F=np.load(SP+'latar_f.npz'); D[60:260,72:340]=F['t5'][60:260,72:340]; F75=F['t7']
def isi(P,n=2):
    P=np.array(P,float)*2/n; h,w=H//n,W//n; yy,xx=np.mgrid[0:h,0:w]+.5; m=np.zeros((h,w),bool)
    for (x0,y0),(x1,y1) in zip(P,np.roll(P,-1,0)):
        if y0==y1: continue
        c=((yy>=min(y0,y1))&(yy<max(y0,y1))); m^=c&(xx<x0+(yy-y0)*(x1-x0)/(y1-y0))
    return np.repeat(np.repeat(m,n,0),n,1).astype(np.float32)
def kabur(m,r):
    for ax in (0,1):
        for _ in range(2):
            p=np.pad(m,[(r+1,r) if a==ax else (0,0) for a in (0,1)],'edge'); c=np.cumsum(p,ax,dtype=np.float64); k=2*r+1
            m=((c[k:]-c[:-k]) if ax==0 else (c[:,k:]-c[:,:-k])).astype(np.float32)/k
    return m
PB=[(470,184),(420,193),(384,213),(366,246),(338,254),(298,283),(268,323),(248,366),(243,393),(233,404),(229,430),(236,470),(240,485),(239,500),(248,516),(262,514),(262,545),(215,550),(150,562),(100,583),(74,600),(74,616),(46,626),(36,750),(36,840),(72,842),(80,790),(74,738),(110,727),(152,738),(146,775),(132,810),(106,875),(80,940),(66,1010),(58,1100),(60,1280),(545,1280),(540,1100),(530,980),(522,900),(522,840),(532,790),(556,777),(620,797),(680,842),(722,874),(722,786),(700,772),(662,733),(637,712),(636,700),(628,674),(604,640),(585,618),(592,600),(590,570),(588,548),(603,530),(614,497),(616,475),(622,468),(626,440),(625,390),(616,340),(594,298),(568,284),(570,255),(556,224),(524,198)]
P75=[(400,112),(350,125),(310,150),(290,185),(250,210),(215,260),(200,320),(188,350),(195,410),(205,450),(230,470),(250,515),(200,525),(130,550),(70,600),(60,1280),(720,1280),(720,740),(630,680),(622,640),(580,590),(490,545),(478,500),(515,470),(535,450),(530,430),(550,390),(552,345),(545,330),(530,270),(500,220),(482,190),(485,160),(460,130)]
mb=isi(PB); m75=isi(P75); lb=kabur(mb,13)>.004; l75=kabur(m75,14)>.002
P=D.astype(np.float32).copy(); dkt=kabur(mb,6)<.02; bawah=(np.arange(H)>720)[:,None]; sah=np.where(bawah,kabur(mb,4)<.02,~lb); ambil75=~sah&~l75&(np.arange(W)>700)[None]; P[ambil75]=F75[ambil75]; sah|=ambil75
# sisanya: teruskan garis mendatar dari kiri dan kanan
idx=np.where(sah,np.arange(W),-1); ki=np.maximum.accumulate(idx,1); idx=np.where(sah,np.arange(W),W); ka=np.minimum.accumulate(idx[:,::-1],1)[:,::-1]; yy=np.arange(H)[:,None]; xx=np.arange(W)[None]
R=lambda i: P[yy,np.clip(i,0,W-1)]; dk,dn=(xx-ki).astype(np.float32),(ka-xx).astype(np.float32); dk[ki<0]=1e6; dn[ka>=W]=1e6; w=(dn**2/(dk**2+dn**2))[...,None]; q=2
G=R(np.maximum(ki-q,0))*w+R(np.minimum(ka+q,W-1))*(1-w); 
G=np.where(sah[...,None],P,G); B=np.dstack([kabur(G[...,c],5) for c in range(3)]); w=np.clip(kabur((~sah).astype(np.float32),6)*2-1,0,1)[...,None]; P=np.where(sah[...,None],P,G*(1-w)+B*w)
# di luar tokoh, latar bersih harus sama persis dengan gambar asli
dkt=np.where(bawah,kabur(mb,4)<.02,dkt); P[dkt]=D[dkt]
# di atas bahu kiri: teruskan latar ke bawah, bukan ke samping
for x in range(130,528):
    y=np.nonzero(dkt[900:1190,x])[0]
    if len(y): y0=900+y[-1]; P[y0-1:y0+70,x]=P[y0-6:y0-2,x].mean(0)
# topeng: pinggir rambut dari selisih dengan latar, bagian dalam selalu penuh
P=np.clip(P,0,255); sel=np.abs(D.astype(np.float32)-P).max(2); hal=kabur(sel,2); inti=np.clip((kabur(mb,8)-.93)/.07,0,1); luar=np.clip(kabur(mb,7)/.35,0,1); a=np.maximum(inti,np.clip((hal-7)/22,0,1)*luar); a=kabur(a,1); a[lb==0]=0; a[kabur(mb,6)<.02]=0
np.savez(SP+'lapisan.npz',P=np.clip(P,0,255).astype(np.uint8),D=D,a=(a*255).astype(np.uint8))
z=np.full_like(P,(255,0,255)); K=D*a[...,None]+z*(1-a[...,None])
simpan(np.hstack([kecil(P,2),kecil(K,2)])[:900],SP+'latar2.jpg')
simpan(np.hstack([(D*a[...,None]+(255,0,255)*(1-a[...,None]))[330:1130,440:1300]]),SP+'latar2b.jpg')
