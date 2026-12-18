import numpy as np, sys
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
BPM = 120.0
BEAT = 60 / BPM
BAR = BEAT * 4
DUR = 50.0
OFFSET = 0.3          # music time = video time + OFFSET  -> drop (bar 7, 14.0s) at video 13.7
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * gain
    L[i:i+len(s)] += s * np.sqrt((1 - pan) / 2) * 1.41
    R[i:i+len(s)] += s * np.sqrt((1 + pan) / 2) * 1.41
def env(n, a=0.005, d=0.4):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)
def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)

def piano(m, dur=1.2, d=0.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(a * np.sin(2*np.pi*f*k*t*(1+0.0004*k)) * np.exp(-t*k*0.8) for k, a in [(1,1),(2,.5),(3,.25),(4,.12),(5,.06)])
    return s * env(n, 0.003, d)
def bell(m, dur=1.5):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t + 2.0*np.exp(-t*6)*np.sin(2*np.pi*f*3.5*t))
    return s * env(n, 0.001, 0.45)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 9)
def clap():
    n = int(0.25 * SR); x = rng.standard_normal(n)
    x = filt(x, 'bandpass', [900, 3000]); t = np.arange(n)/SR
    e = np.exp(-t*25) + 0.6*np.exp(-np.maximum(t-0.012,0)*25)*(t>0.012) + 0.4*np.exp(-np.maximum(t-0.024,0)*18)*(t>0.024)
    return x * e * 0.6
def hat(d=0.04):
    n = int(0.12 * SR); x = filt(rng.standard_normal(n), 'highpass', 7000)
    return x * np.exp(-np.arange(n)/SR/d) * 0.5
def bass(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*2*f*t) + 0.15*np.sign(np.sin(2*np.pi*f*t))
    return filt(s, 'lowpass', 400) * env(n, 0.005, dur*0.8)
def pad(ms, dur):
    n = int(dur * SR); t = np.arange(n)/SR
    s = sum(np.sin(2*np.pi*hz(m)*t*(1+dv)) for m in ms for dv in (-0.003, 0.003))
    s = filt(s, 'lowpass', 1800)
    a = np.minimum(t/0.4, 1) * np.minimum((dur - t)/0.3, 1).clip(0, 1)
    return s * a / len(ms)
def riser(dur=2.0):
    n = int(dur*SR); t = np.arange(n)/SR
    x = filt(rng.standard_normal(n), 'highpass', 2000) * (t/dur)**2
    return x * 0.5

# C – G – Am – F (bright festive), voicings
prog = [(48, [60,64,67,72]), (43, [59,62,67,71]), (45, [60,64,69,72]), (41, [60,65,69,72])]
mel = [[76,79,84,79],[74,79,83,79],[76,81,84,81],[77,81,84,77]]

nbars = int(DUR / BAR) + 1
DROP_BAR = 7          # 14.0s
END_BAR = 24          # 48.0s final hit
for b in range(nbars):
    t0 = b * BAR
    if t0 >= DUR: break
    root, ch = prog[b % 4]
    full = DROP_BAR <= b < END_BAR
    if b >= END_BAR:
        for m in ch: add(piano(m, 3.0, 1.2), t0, gain=0.22)
        add(piano(root+12, 3.0, 1.2), t0, gain=0.3)
        for m in (84, 88, 91): add(bell(m, 2.5), t0, pan=0.3, gain=0.18)
        add(kick(), t0, gain=0.9); add(clap(), t0, gain=0.5)
        break
    add(pad(ch, BAR), t0, gain=0.10 if full else 0.08)
    # piano: half notes in intro, offbeat 8th stabs in full
    if full:
        for k in range(8):
            if k % 2 == 1 or k == 0:
                for m in ch: add(piano(m, 0.4, 0.15), t0 + k*BEAT/2, gain=0.12)
    else:
        for k in (0, 2):
            for m in ch: add(piano(m, 2.2, 0.9), t0 + k*BEAT, gain=0.11)
    # bells melody (8ths)
    for k in range(8):
        if full or k % 2 == 0:
            add(bell(mel[b % 4][k % 4] + (0 if k < 4 else 0)), t0 + k*BEAT/2, pan=0.35*(1 if k%2 else -1), gain=0.07 if full else 0.05)
    # shaker / sleigh 16ths
    for k in range(16):
        add(hat(0.02), t0 + k*BEAT/4, pan=0.4, gain=(0.10 if k % 2 else 0.05) * (1 if full else 0.6))
    if full:
        for k in range(4):
            add(kick(), t0 + k*BEAT, gain=0.85)
            add(hat(0.05), t0 + k*BEAT + BEAT/2, pan=-0.2, gain=0.35)
            add(bass(root, BEAT/2*0.9), t0 + k*BEAT + BEAT/2, gain=0.35)
        for k in (1, 3): add(clap(), t0 + k*BEAT, gain=0.55)
    elif b >= 3:   # soft kick from bar 3
        for k in (0, 2): add(kick(), t0 + k*BEAT, gain=0.35)
        add(bass(root, BAR*0.9), t0, gain=0.2)
add(riser(2.0), DROP_BAR*BAR - 2.0, gain=0.5)

# sidechain pump in full section
t = np.arange(N)/SR
ph = (t % BEAT) / BEAT
pump = np.where((t >= DROP_BAR*BAR) & (t < END_BAR*BAR), 0.75 + 0.25*np.minimum(ph/0.35, 1), 1.0)
L *= pump; R *= pump
st = np.stack([L, R], 1)
st = st[int(OFFSET*SR):]
st /= np.abs(st).max() / 0.9
wavfile.write(sys.argv[1], SR, (st*32767).astype(np.int16))
