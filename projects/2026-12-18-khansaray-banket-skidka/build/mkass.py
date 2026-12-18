import re, sys
src=open(sys.argv[1]).read()
rows=eval(src[src.index("rows = ")+7:src.index("]\ndef t")+1])
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02}:{s%60:05.2f}"
GOLD=r"{\c&H00E5FF&}"
def hl(txt, base):
    return re.sub(r"(\S*30%\S*|«?Хан Сарай»?|«?ХАН САРАЙ»?|WhatsApp\S*|WHATSAPP\S*|ТОҚТА!|СТОП!)", lambda m: GOLD+m.group(1)+"{\\c"+base+"}", txt)
hdr=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: KZ,Inter Display Black,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,4.5,2,2,60,60,0,1
Style: RU,Inter Display SemiBold,42,&H00F0F0F0,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,3.5,1.5,8,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
from PIL import ImageFont
FK=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',58)
FR=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf',42)
def sc(txt,f,sp=0):
    w=f.getlength(txt)+sp*len(txt); return min(100,int(940/w*100))
def anim(k):
    return r"{\fad(60,40)\fscx%d\fscy%d\t(0,100,\fscx%d\fscy%d)\t(100,180,\fscx%d\fscy%d)}"%(k*0.9,90,k*1.03,103,k,100)
ev=[]
for s_,e_,ru,kz in rows:
    K=ru.upper(); a=sc(K,FK,1); b=sc(kz,FR); kz,ru=ru,kz
    ev.append(f"Dialogue: 1,{ts(s_)},{ts(e_)},KZ,,0,0,0,,{anim(a)}{{\\pos(540,1572)}}"+hl(K,"&HFFFFFF&"))
    ev.append(f"Dialogue: 1,{ts(s_)},{ts(e_)},RU,,0,0,0,,{anim(b)}{{\\pos(540,1584)}}"+ru)
open(sys.argv[2],"w").write(hdr+"\n".join(ev)+"\n")
