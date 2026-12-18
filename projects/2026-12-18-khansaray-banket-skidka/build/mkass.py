import re, sys
src=open(sys.argv[1]).read()
rows=eval(src[src.index("rows = ")+7:src.index("]\ndef t")+1])
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02}:{s%60:05.2f}"
GOLD=r"{\c&H4AD2FF&}"
def hl(txt, base):
    return re.sub(r"(\S*30%\S*|«?Хан Сарай»?|WhatsApp\S*|ТОҚТА!|СТОП!)", lambda m: GOLD+m.group(1)+"{\\c"+base+"}", txt)
hdr=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: KZ,Inter Display Bold,54,&H00FFFFFF,&H00FFFFFF,&H64000000,&H64000000,0,0,0,0,100,100,0,0,3,12,0,2,60,60,0,1
Style: RU,Inter Display Medium,40,&H008AE0FF,&H00FFFFFF,&H64000000,&H64000000,0,0,0,0,100,100,0,0,3,10,0,8,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
pop=r"{\fad(80,40)}"
for s,e,ru,kz in rows:
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},KZ,,0,0,0,,{pop}{{\\move(540,1548,540,1538,0,120)}}"+hl(kz,"&HFFFFFF&"))
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},RU,,0,0,0,,{pop}{{\\move(540,1570,540,1560,0,120)}}"+ru)
open(sys.argv[2],"w").write(hdr+"\n".join(ev)+"\n")
