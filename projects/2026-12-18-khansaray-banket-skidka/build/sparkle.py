import numpy as np, sys, subprocess
W,H,FPS,DUR=540,960,30,48.6
n=int(FPS*DUR); rng=np.random.default_rng(3)
P=90
x=rng.uniform(0,W,P); y=rng.uniform(0,H,P); vy=rng.uniform(8,30,P); vx=rng.uniform(-6,6,P)
ph=rng.uniform(0,2*np.pi,P); fr=rng.uniform(1.5,4,P); sz=rng.uniform(1.0,3.2,P)
yy,xx=np.mgrid[-12:13,-12:13]
def sprite(s):
    r=np.hypot(xx,yy)
    core=np.exp(-(r/s)**2)
    rays=np.exp(-(np.abs(xx)/(s*0.35))**2)*np.exp(-(np.abs(yy)/(s*3.5))**2)+np.exp(-(np.abs(yy)/(s*0.35))**2)*np.exp(-(np.abs(xx)/(s*3.5))**2)
    return np.clip(core+0.7*rays,0,1)
spr=[sprite(s) for s in sz]
col=np.array([255,215,130],float)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","qtrle",sys.argv[1]],stdin=subprocess.PIPE)
for f in range(n):
    t=f/FPS
    a=np.zeros((H+24,W+24),float)
    cx=((x+vx*t)%W).astype(int); cy=((y+vy*t)%H).astype(int)
    tw=np.clip(np.sin(ph+fr*t*2*np.pi),0,1)**2
    for i in range(P):
        if tw[i]<0.02: continue
        a[cy[i]:cy[i]+25,cx[i]:cx[i]+25]=np.maximum(a[cy[i]:cy[i]+25,cx[i]:cx[i]+25],spr[i]*tw[i])
    a=a[12:12+H,12:12+W]
    img=np.zeros((H,W,4),np.uint8)
    w=np.clip(a*1.5,0,1)[...,None]
    img[...,:3]=(col*(1-w*0.5)+255*w*0.5).astype(np.uint8)
    img[...,3]=(np.clip(a,0,1)*235).astype(np.uint8)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
