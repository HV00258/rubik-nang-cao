import numpy as np, glob, math
from PIL import Image, ImageDraw
SW=128
def prep(path):
    im=Image.open(path).convert('RGB'); W,H=im.size
    sh=round(H*SW/W); a=np.asarray(im.resize((SW,sh),Image.BILINEAR)).astype(float)
    return im,a,W/SW
def grad(a):
    g=np.zeros(a.shape[:2])
    for c in range(3):
        x=a[:,:,c]; gx=np.zeros_like(x); gy=np.zeros_like(x)
        gx[1:-1,1:-1]=(x[:-2,2:]+2*x[1:-1,2:]+x[2:,2:])-(x[:-2,:-2]+2*x[1:-1,:-2]+x[2:,:-2])
        gy[1:-1,1:-1]=(x[2:,:-2]+2*x[2:,1:-1]+x[2:,2:])-(x[:-2,:-2]+2*x[:-2,1:-1]+x[:-2,2:])
        g+=np.hypot(gx,gy)
    d=g.copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1): d=np.maximum(d,np.roll(np.roll(g,dy,0),dx,1))
    return d/(np.percentile(g,95)+1e-6)
def integ(x): return np.pad(x.cumsum(0).cumsum(1),((1,0),(1,0)))
def rect(I,x0,y0,x1,y1): return I[y1,x1]-I[y0,x1]-I[y1,x0]+I[y0,x0]
def detect(a):
    h,w,_=a.shape; G=grad(a)
    I=[integ(a[:,:,c]) for c in range(3)]; I2=[integ(a[:,:,c]**2) for c in range(3)]
    m=min(w,h); best=None
    for s in range(int(.3*m),int(.97*m)+1,max(2,m//40)):
        step=max(1,s//16); c=s/3
        ts=np.linspace(0.06,0.94,14)
        for y0 in range(0,h-s,step):
            for x0 in range(0,w-s,step):
                U=0
                for i in range(3):
                    for j in range(3):
                        xa=int(x0+j*c+.22*c); xb=int(x0+j*c+.78*c); ya=int(y0+i*c+.22*c); yb=int(y0+i*c+.78*c)
                        n=max(1,(xb-xa)*(yb-ya)); v=0
                        for k in range(3):
                            S=rect(I[k],xa,ya,xb,yb); S2=rect(I2[k],xa,ya,xb,yb); v+=max(0,S2/n-(S/n)**2)
                        U+=math.sqrt(v/3)
                U/=9
                xs=x0+ts*s; ys=y0+ts*s
                Eo=(G[int(y0),xs.astype(int)].mean()+G[min(h-1,int(y0+s)),xs.astype(int)].mean()+G[ys.astype(int),int(x0)].mean()+G[ys.astype(int),min(w-1,int(x0+s))].mean())/4
                Ei=(G[int(y0+c),xs.astype(int)].mean()+G[int(y0+2*c),xs.astype(int)].mean()+G[ys.astype(int),int(x0+c)].mean()+G[ys.astype(int),int(x0+2*c)].mean())/4
                sc=Eo+0.5*Ei-U/12
                if best is None or sc>best[0]: best=(sc,x0,y0,s,Eo,Ei,U)
    return best
if __name__=='__main__':
    import sys
    fs=sorted(glob.glob(sys.argv[1]))
    for f in fs:
        im,a,k=prep(f); b=detect(a)
        sc,x0,y0,s,Eo,Ei,U=b
        print(f.split('/')[-1], 'score %.2f Eo %.2f Ei %.2f U %.1f'%(sc,Eo,Ei,U), 'box',[round(v*k) for v in (x0,y0,s)])
        d=ImageDraw.Draw(im); X0,Y0,S=x0*k,y0*k,s*k
        d.rectangle([X0,Y0,X0+S,Y0+S],outline=(255,0,0),width=3)
        for t in (1,2): d.line([X0+S*t/3,Y0,X0+S*t/3,Y0+S],fill=(255,0,0)); d.line([X0,Y0+S*t/3,X0+S,Y0+S*t/3],fill=(255,0,0))
        im.save('out_'+f.split('/')[-1])

def refine(a,G,b):
    h,w,_=a.shape; sc0,x0,y0,s,*_=b
    cx,cy=x0+s/2,y0+s/2; best=None
    us=(np.arange(5)+.5)/5*0.5+0.25
    ts=np.linspace(0.06,0.94,14)
    def samp(X,Y,arr):
        X=np.clip(X.astype(int),0,w-1); Y=np.clip(Y.astype(int),0,h-1); return arr[Y,X]
    for ang in np.radians(np.arange(-15,15.1,2.5)):
        ca,sa=math.cos(ang),math.sin(ang)
        for k in (0.94,0.97,1,1.03,1.06):
            S=s*k
            for dx in (-2,-1,0,1,2):
                for dy in (-2,-1,0,1,2):
                    ccx,ccy=cx+dx,cy+dy
                    def P(u,v):  # u,v in [0,1] face coords
                        X=(u-.5)*S; Y=(v-.5)*S
                        return ccx+X*ca-Y*sa, ccy+X*sa+Y*ca
                    U=0
                    for i in range(3):
                        for j in range(3):
                            uu,vv=np.meshgrid((j+us)/3,(i+us)/3)
                            X,Y=P(uu.ravel(),vv.ravel()); px=np.stack([samp(X,Y,a[:,:,c]) for c in range(3)],1)
                            U+=math.sqrt(px.var(0).mean())
                    U/=9
                    Eo=0;Ei=0
                    for t in (0,1):
                        X,Y=P(ts,np.full_like(ts,t)); Eo+=samp(X,Y,G).mean(); X,Y=P(np.full_like(ts,t),ts); Eo+=samp(X,Y,G).mean()
                    for t in (1/3,2/3):
                        X,Y=P(ts,np.full_like(ts,t)); Ei+=samp(X,Y,G).mean(); X,Y=P(np.full_like(ts,t),ts); Ei+=samp(X,Y,G).mean()
                    Eo/=4;Ei/=4
                    uu,vv=np.meshgrid(np.linspace(.08,.92,12),np.linspace(.08,.92,12)); uu=uu.ravel();vv=vv.ravel()
                    keep=(np.abs(uu*3-np.round(uu*3))>.22)&(np.abs(vv*3-np.round(vv*3))>.22)
                    X,Y=P(uu[keep],vv[keep]); Gi=samp(X,Y,G).mean()
                    sc=Eo+0.5*Ei-U/12-Gi
                    if best is None or sc>best[0]: best=(sc,ccx,ccy,S,ang,Eo,Ei,U,Gi)
    return best
