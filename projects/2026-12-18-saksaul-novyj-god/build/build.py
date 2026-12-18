import subprocess, os, sys
U="/root/.claude/uploads/71f529d4-5de4-50bc-9804-44771ad2f5df/"
SRC={"a7":"a7c22fee-IMG_6908.mp4","766":"766dc5d8-IMG_6909.mp4","6ef":"6efae0dc-IMG_6910.MOV","567":"567546a7-IMG_6911.mp4","750":"75039ae1-IMG_6912.mp4"}
W="/tmp/claude-0/s/127559753884/scratchpad/sak/build/"
os.makedirs(W,exist_ok=True)
# (src, start, end, [(text, src_start)])
P=[
("a7",3.10,5.95,[("А ВЫ ЕЩЁ ПЛАНИРУЕТЕ",3.10),("ВСТРЕЧАТЬ НОВЫЙ ГОД У ПЛИТЫ?",4.28)]),
("a7",6.10,16.05,[("ЗАЧЕМ ТРАТИТЬ ВЕСЬ ДЕНЬ",6.10),("НА ГОТОВКУ,",7.9),("ПЕРЕЖИВАТЬ ЗА",8.95),("ПРАЗДНИЧНЫЙ СТОЛ",9.68),("И ПОТОМ МЫТЬ",10.9),("ГОРЫ ПОСУДЫ,",11.92),("ЕСЛИ МОЖНО ПРОСТО",13.17),("КРАСИВО ОТДОХНУТЬ И",14.34)]),
("766",29.0,30.55,[("НАСЛАЖДАТЬСЯ ПРАЗДНИКОМ?",29.0)]),
("766",30.70,37.75,[("ДАВАЙТЕ ЗАБУДЕМ",30.7),("О ДОМАШНИХ ХЛОПОТАХ",31.74),("И УСТРОИМ СЕБЕ",33.1),("ПО-НАСТОЯЩЕМУ ЯРКУЮ",34.7),("НОВОГОДНЮЮ НОЧЬ!",36.6)]),
("6ef",1.10,7.95,[("БОГАТЫЙ ПРАЗДНИЧНЫЙ СТОЛ",1.1),("ЗАЖИГАТЕЛЬНАЯ МУЗЫКА",3.0),("ТАНЦЫ И ВЕСЕЛЬЕ",4.62),("ДУШЕВНАЯ АТМОСФЕРА И",6.3)]),
("567",12.30,14.20,[("МОРЕ ПОЛОЖИТЕЛЬНЫХ ЭМОЦИЙ!",12.3)]),
("750",1.60,6.10,[("ПРЕДСТАВЬТЕ:",1.6),("ЛЮБИМЫЕ ЛЮДИ РЯДОМ,",2.5),("ВКУСНЫЕ УГОЩЕНИЯ НА СТОЛЕ,",4.2)]),
("750",28.55,37.90,[("МУЗЫКА, СМЕХ,",28.55),("БОЙ КУРАНТОВ",29.8),("И РАДОСТНОЕ НАСТРОЕНИЕ!",31.0),("ПУСТЬ НОВЫЙ 2027 ГОД",32.58),("НАЧНЁТСЯ НЕ С ГОТОВКИ",35.14),("НА КУХНЕ,",37.08)]),
("750",38.15,39.95,[("А С НАСТОЯЩЕГО ПРАЗДНИКА!",38.15)]),
("750",40.05,42.75,[("ЗВОНИТЕ И БРОНИРУЙТЕ",40.05),("СТОЛИКИ ПРЯМО СЕЙЧАС!",41.32)]),
("750",42.95,44.35,[("РЕСТОРАН «САКСАУЛ»",42.95)]),
("750",44.40,47.10,[("ВАШ НОВОГОДНИЙ ПРАЗДНИК",44.4),("НАЧИНАЕТСЯ ЗДЕСЬ!",45.9)]),
]
def run(c): subprocess.run(c,check=True)
def fmt(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
if sys.argv[1]=="video":
    for i,(s,a,b,_) in enumerate(P):
        run(["ffmpeg","-y","-v","error","-ss",str(a),"-t",str(b-a),"-i",U+SRC[s],
         "-vf","scale=1080:1920:flags=lanczos,setsar=1,fps=60,format=yuv420p",
         "-af",f"highpass=f=80,afade=t=in:d=0.012,afade=t=out:st={b-a-0.012:.3f}:d=0.012,aresample=48000",
         "-c:v","libx264","-preset","ultrafast","-qp","0","-c:a","pcm_s16le","-ar","48000","-ac","2",W+f"p{i}.mkv"])
    open(W+"list.txt","w").write("".join(f"file 'p{i}.mkv'\n" for i in range(len(P))))
    run(["ffmpeg","-y","-v","error","-f","concat","-i",W+"list.txt","-c","copy",W+"cat.mkv"])
if sys.argv[1]=="subs":
    t0=0;ev=[]
    for s,a,b,ch in P:
        for k,(txt,st) in enumerate(ch):
            en=ch[k+1][1] if k+1<len(ch) else b
            ev.append((t0+st-a,t0+en-a-0.02,txt))
        t0+=b-a
    hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Inter Display Black,58,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,4.5,2,2,60,60,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    from PIL import ImageFont
    f=ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",58)
    out=hdr
    for a,b,t in ev:
        w=f.getlength(t)+len(t)
        sc=min(100,940/w*100)
        sc_s=f"\\fscx{sc:.0f}\\fscy{sc:.0f}"
        out+=f"Dialogue: 0,{fmt(a)},{fmt(b)},S,,0,0,0,,{{\\pos(540,1580){sc_s}\\fad(60,60)\\t(0,120,\\fscx{sc*1.0:.0f})}}{t}\n"
    open("subtitles-saksaul.ass","w").write(out)
    open("subtitles-saksaul.srt","w").write("".join(f"{i+1}\n{fmt(a).replace('.',',')}0 --> {fmt(b).replace('.',',')}0\n{t}\n\n" for i,(a,b,t) in enumerate(ev)))
if sys.argv[1]=="final":
    run(["ffmpeg","-y","-v","error","-i",W+"cat.mkv","-vf",f"ass=subtitles-saksaul.ass:fontsdir=/usr/share/fonts/opentype/inter",
     "-af","equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=9",
     "-c:v","libx264","-preset","slow","-crf","16","-maxrate","12M","-bufsize","24M","-pix_fmt","yuv420p",
     "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",sys.argv[2]])
