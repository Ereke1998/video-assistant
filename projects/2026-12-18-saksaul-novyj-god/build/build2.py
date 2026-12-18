import sys, subprocess, os
a=sys.argv[:]; sys.argv=["x","none"]
from build import P, fmt, U, W
sys.argv=a
import glob
def src(p): return glob.glob(U+p+"*")[0]
SP="/tmp/claude-0/s/127559753884/scratchpad/"
# b-roll windows: (t0,t1,clip prefix,ss in clip)
B=[(11.2,12.8,"4ecc86",3.0),
   (18.9,20.0,"98fafc",0.3),(20.0,21.4,"aaff86",1.5),
   (21.45,22.35,"221078",1.0),(22.35,23.25,"8b662d",2.0),
   (23.3,24.9,"451e1e",2.5),
   (24.95,26.5,"5e32cc",3.0),
   (26.55,28.25,"11cb4e",1.0),
   (28.3,30.1,"cf3fa4",2.0),
   (31.1,32.7,"545c5d",1.5),(32.8,34.6,"8b662d",6.0),
   (34.7,35.9,"b56a43",3.0),(35.95,37.1,"d13d2f",3.0),(37.15,38.7,"5e32cc",14.0),
   (44.15,45.8,"5ff052",6.0)]
import os
if os.environ.get("NOBROLL"): B=[]
TOT=sum(b-a for _,a,b,_ in P)
# speaker shots in gaps
shots=[]; t=0.0; zi=0
def addsp(a,b):
    global zi
    n=max(1,round((b-a)/(1.9 if not B else 2.3))); d=(b-a)/n
    for k in range(n):
        shots.append(("sp",a+k*d,a+(k+1)*d,zi)); zi+=1
for (a,b,c,ss) in B:
    if a>t+0.05: addsp(t,a)
    shots.append(("br",a,b,c,ss)); t=b
if TOT>t+.05: addsp(t,TOT)
ZS=[1.0,1.16]
def vf_sp(sh):
    _,a,b,zi=sh; z0=ZS[zi%2]; d=b-a
    return (f"trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,"
            f"scale=w='1080*({z0}+0.06*t/{d:.3f})':h='1920*({z0}+0.06*t/{d:.3f})':eval=frame:flags=bicubic,"
            f"crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)*0.40',setsar=1,fps=60,format=yuv420p")
def render_shots():
    parts=[]
    for i,sh in enumerate(shots):
        out=W+f"s{i}.mkv"
        if sh[0]=="sp":
            cmd=["ffmpeg","-y","-v","error","-i",W+"cat.mkv","-an","-vf",vf_sp(sh)]
        else:
            _,a,b,c,ss=sh; d=b-a
            vf=(f"scale=1080:1920:flags=lanczos,setsar=1,fps=60,"
                f"scale=w='1080*(1+0.08*t/{d:.3f})':h='1920*(1+0.08*t/{d:.3f})':eval=frame:flags=bicubic,"
                f"crop=1080:1920,setsar=1,format=yuv420p,eq=saturation=1.08:contrast=1.04")
            cmd=["ffmpeg","-y","-v","error","-ss",str(ss),"-t",f"{d:.3f}","-i",src(c),"-an","-vf",vf]
        cmd+=["-frames:v",str(round((sh[2]-sh[1])*60)+1),"-c:v","libx264","-preset","ultrafast","-qp","0",out]
        subprocess.run(cmd,check=True); parts.append(out)
    open(W+"list2.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",W+"list2.txt","-c","copy",W+"v2.mkv"],check=True)
def subs():
    t0=0;ev=[]
    for s,a,b,ch in P:
        for k,(txt,st) in enumerate(ch):
            en=ch[k+1][1] if k+1<len(ch) else b
            ev.append((t0+st-a,t0+en-a-0.02,txt))
        t0+=b-a
    from PIL import ImageFont
    f=ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",56)
    out="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Inter Display Black,56,&H00FFFFFF,&H000000FF,&H001E1EC8,&H00000000,0,0,0,0,100,100,0.5,0,3,14,0,5,60,60,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    for a,b,t in ev:
        w=f.getlength(t)+len(t)*.5+30
        sc=min(100,900/w*100)
        out+=f"Dialogue: 0,{fmt(a)},{fmt(b)},S,,0,0,0,,{{\\pos(540,1560)\\fad(50,40)\\fscx{sc*.8:.0f}\\fscy{sc*.8:.0f}\\t(0,130,\\fscx{sc:.0f}\\fscy{sc:.0f})}}{t}\n"
    open("subtitles-saksaul-v2.ass","w").write(out)
    open("subtitles-saksaul-v2.srt","w").write("".join(f"{i+1}\n{fmt(a).replace('.',',')}0 --> {fmt(b).replace('.',',')}0\n{t}\n\n" for i,(a,b,t) in enumerate(ev)))
def final(dest):
    sf=SP+"sfx/"
    subprocess.run(["ffmpeg","-y","-v","error","-i",W+"cat.mkv","-vn","-af","equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5,apad=whole_dur=%.3f,atrim=0:%.3f"%(TOT,TOT),"-ar","48000",W+"voice.wav"],check=True)
    ins=["-i",W+"v2.mkv","-i",W+"voice.wav","-i",SP+"ny.wav","-i",sf+"whoosh.mp3","-i",sf+"ding.mp3"]
    starts=[sh[1] for sh in shots if sh[0]=="br"]
    fc=["[1:a]asplit[v1][v2]",
        "[2:a]volume=0.5[m]","[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[md]",
        ]
    if starts: fc.append(f"[3:a]volume=0.55,asplit={len(starts)}"+"".join(f"[w{i}]" for i in range(len(starts))))
    lab=""
    for i,s in enumerate(starts):
        fc.append(f"[w{i}]adelay={int(max(0,s-0.12)*1000)}|{int(max(0,s-0.12)*1000)}[x{i}]"); lab+=f"[x{i}]"
    fc.append(f"[4:a]volume=0.5,adelay={int((TOT-3.2)*1000)}|{int((TOT-3.2)*1000)}[d]")
    fc.append(f"[v1][md]{lab}[d]amix=inputs={3+len(starts)}:normalize=0:duration=longest[a0];[a0]apad=whole_dur=60,atrim=0:55,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    fc.append("[0:v]tpad=stop_mode=clone:stop_duration=1,ass=subtitles-saksaul-v2.ass:fontsdir=/usr/share/fonts/opentype/inter[v]")
    subprocess.run(["ffmpeg","-y","-v","error",*ins,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-t",f"{TOT:.3f}",
      "-c:v","libx264","-preset","slow","-crf","17","-maxrate","11M","-bufsize","22M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
      "-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",dest],check=True)
if __name__=="__main__":
    m=sys.argv[1]
    if m=="shots": render_shots()
    if m=="subs": subs()
    if m=="final": final(sys.argv[2])
