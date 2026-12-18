import re, sys
src=open(sys.argv[1]).read()
rows=eval(src[src.index("rows = ")+7:src.index("]\ndef t")+1])
def ts(s): return f"{int(s//3600)}:{int(s//60)%60:02}:{s%60:05.2f}"
GOLD=r"{\c&H5CCBFF&}"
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
Style: KZ,Inter Display ExtraBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,5,3,2,60,60,0,1
Style: RU,Inter Display SemiBold,50,&H00D8F0FF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,4,2,8,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
pop=r"{\fad(40,0)\fscx88\fscy88\t(0,110,\fscx100\fscy100)}"
for s,e,ru,kz in rows:
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},KZ,,0,0,0,,{pop}{{\\pos(540,880)}}"+hl(kz,"&HFFFFFF&"))
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},RU,,0,0,0,,{pop}{{\\pos(540,892)}}"+hl(ru,"&HD8F0FF&"))
open(sys.argv[2],"w").write(hdr+"\n".join(ev)+"\n")
