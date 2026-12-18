import subprocess, os
U="/root/.claude/uploads/71f529d4-5de4-50bc-9804-44771ad2f5df/"
S="/tmp/claude-0/s/127559753884/scratchpad/"
SEG=S+"seg/"; os.makedirs(SEG,exist_ok=True)
for f in os.listdir(SEG): os.remove(SEG+f)
SHARP="unsharp=5:5:0.55:5:5:0.0"
MAIN="41c9912f-___.mp4"; FAC="6738cef0-image.jpg"
END=48.56
# (start, kind, src, src_in, z0, z1)
T=[(0.00,"m",MAIN,0.00,1.0,1.0),(0.40,"m",MAIN,0.40,1.0,1.0),(1.25,"m",MAIN,1.25,1.0,1.0),
   (5.30,"m",MAIN,5.30,1.0,1.0),(10.00,"m",MAIN,10.00,1.0,1.0),(11.50,"m",MAIN,11.50,1.0,1.0),
   (13.66,"i","aaff865b-IMG_5239.mp4",2.0,1.0,1.06),
   (15.60,"i","98fafcbb-IMG_5509.mp4",0.0,1.0,1.06),
   (17.45,"i","488d30b9-7098857c8c5a4bb5a18082548c21e1cb.mp4",18.0,1.0,1.04),
   (18.65,"i","d13d2f4f-IMG_5519.mp4",0.0,1.0,1.04),
   (19.20,"i","c5b96947-IMG_4628.mp4",9.6,1.0,1.04),
   (19.85,"i","d529ffa4-IMG_4570.mp4",5.5,1.0,1.04),
   (20.75,"i","008823b2-IMG_5513.mp4",1.0,1.0,1.06),
   (22.85,"i","5ff0527e-IMG_4640.mp4",9.0,1.0,1.06),
   (24.50,"i","2210787e-IMG_5508.mp4",0.5,1.0,1.06),
   (26.95,"i","aaff865b-IMG_5239.mp4",6.0,1.0,1.06),
   (28.40,"i","5e32cce4-IMG_5529.mp4",13.0,1.0,1.05),
   (29.65,"i","2d6a25ec-IMG_4927.mp4",0.5,1.0,1.05),
   (30.90,"i","451e1ef7-IMG_4612.mp4",4.3,1.0,1.06),
   (33.35,"i","40f6dccc-IMG_4575.mp4",0.0,1.0,1.06),
   (35.75,"i","b268b708-IMG_5523.mp4",3.3,1.0,1.06),
   (38.80,"p",FAC,0,1.12,1.0),
   (40.55,"i","5e32cce4-IMG_5529.mp4",20.0,1.0,1.06),
   (44.35,"i","e83090f3-IMG_4625.mp4",1.0,1.0,1.06),
   (46.40,"p",FAC,0,1.0,1.10)]
lst=[]
for k,(st,kind,src,sin,z0,z1) in enumerate(T):
    en=T[k+1][0] if k+1<len(T) else END
    nf=round(en*30)-round(st*30); d=nf/30
    if kind=="p":
        inp=["-loop","1","-i",U+src]
        vf=(f"scale=2880:3840:flags=lanczos,crop=2160:3840:360:0,"
            f"zoompan=z='{z0}+({z1}-{z0})*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
    elif kind=="m":
        RAW=U+"56bc2eea-IMG_6865.MOV"
        inp=["-ss",f"{3.71+1.1*sin:.3f}","-i",RAW]
        vf="setpts=(PTS-STARTPTS)/1.1,fps=30,scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.3:5:5:0.0"
    else:
        inp=["-ss",str(sin),"-i",U+src]
        vf=f"fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{SHARP}"
    out=f"{SEG}{k:02d}.mp4"; lst.append(f"file '{out}'")
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-an","-vf",vf,"-frames:v",str(nf),"-c:v","libx264","-preset","ultrafast","-qp","0","-pix_fmt","yuv420p","-r","30",out],check=True)
    print(k,st,en,nf,src[:12],flush=True)
open(SEG+"list.txt","w").write("\n".join(lst)+"\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",SEG+"list.txt","-c","copy",S+"video_base.mp4"],check=True)
