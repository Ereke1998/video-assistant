import numpy as np, sys
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; BPM=122.0; BEAT=60/BPM; BAR=BEAT*4; DUR=float(sys.argv[2]) if len(sys.argv)>2 else 54.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(3)
def hz(m): return 440*2**((m-69)/12)
def add(s,t,pan=0,g=1):
    i=int(t*SR)
    if i>=N: return
    s=s[:N-i]*g
    L[i:i+len(s)]+=s*np.sqrt((1-pan)/2)*1.41; R[i:i+len(s)]+=s*np.sqrt((1+pan)/2)*1.41
def env(n,a=.004,d=.4):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def filt(x,k,f,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def bell(m,dur=1.2):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*7)*np.sin(2*np.pi*f*3.5*t))+.3*np.sin(2*np.pi*f*2*t))*env(n,.001,.35)
def piano(m,dur=1.0,d=.45):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*k*.9) for k,a in [(1,1),(2,.5),(3,.25),(4,.1)])*env(n,.003,d)
def bass(m,dur):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return filt(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t),'lowpass',350)*env(n,.005,dur*.7)
def kick():
    n=int(.3*SR);t=np.arange(n)/SR;f=48+120*np.exp(-t*32);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def clap():
    n=int(.22*SR);x=filt(rng.standard_normal(n),'bandpass',[900,3200]);t=np.arange(n)/SR
    return x*(np.exp(-t*28)+.5*np.exp(-np.maximum(t-.012,0)*25)*(t>.012))*.6
def hat(d=.03):
    n=int(.1*SR);return filt(rng.standard_normal(n),'highpass',7500)*np.exp(-np.arange(n)/SR/d)*.45
def sleigh():
    n=int(.28*SR);t=np.arange(n)/SR
    x=filt(rng.standard_normal(n),'bandpass',[4500,9500])*(np.sin(2*np.pi*55*t)**2*.6+.4)
    return x*np.exp(-t*14)*.7
mel=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),
     (77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2)]
chords=[(48,[60,64,67])]*4+[(41,[57,60,65])]*2+[(48,[60,64,67]),(43,[59,62,67])]
nb=int(DUR/BAR)+1
for b in range(nb):
    t0=b*BAR
    if t0>=DUR: break
    cb=b%8; root,ch=chords[cb]
    intro=b<2
    for m in ch: add(piano(m,BAR,.8),t0,g=.12 if intro else .15)
    for k in range(4):
        tb=t0+k*BEAT
        add(bass(root if k%2==0 else root+7,BEAT*.9),tb,g=.55 if not intro else .3)
        if not intro:
            add(kick(),tb,g=.8)
            if k%2==1: add(clap(),tb,g=.45)
            add(hat(),tb+BEAT/2,g=.5)
        for h in (0,.5):
            add(sleigh(),tb+h*BEAT,pan=.35 if h else -.35,g=.28 if not intro else .2)
t=0.0
for r in range(int(DUR/(16*BEAT))+1):
    base=r*8*BAR; tt=0
    for m,d in mel:
        add(bell(m),base+tt*BEAT,pan=.2,g=.3)
        if r>=1: add(bell(m+12,.9),base+tt*BEAT+.012,pan=-.25,g=.1)
        tt+=d
# fade out last 2.5 s, fade in .3
fo=int(2.5*SR); w=np.ones(N); w[-fo:]=np.linspace(1,0,fo)**1.5; w[:int(.3*SR)]=np.linspace(0,1,int(.3*SR))
st=np.stack([L*w,R*w],1); st/=np.abs(st).max()*1.05
wavfile.write(sys.argv[1],SR,(st*32767).astype(np.int16))
