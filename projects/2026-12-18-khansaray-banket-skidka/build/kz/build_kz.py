import sys, os, re, subprocess
from kzplan import *
from PIL import ImageFont

stage = sys.argv[1]
SEGDIR = S + "seg_kz/"
OUT = S + "out_kz/"
os.makedirs(SEGDIR, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)

# ------------------------------------------------------------------ subtitles
def ts(s): return f"{int(s // 3600)}:{int(s // 60) % 60:02}:{s % 60:05.2f}"
def srt_ts(s):
    ms = round(s * 1000); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

def make_subs():
    rows = all_rows(LK)
    FK = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 58)
    GOLD = r"{\c&H00E5FF&}"
    def hl(t):
        return re.sub(r"(\S*30%\S*|ХАН САРАЙ|WHATSAPP\S*)", lambda m: GOLD + m.group(1) + r"{\c&HFFFFFF&}", t)
    def anim(k):
        return r"{\fad(60,40)\fscx%d\fscy90\t(0,100,\fscx%d\fscy103)\t(100,180,\fscx%d\fscy100)}" % (k * 0.9, k * 1.03, k)
    hdr = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: KZ,Inter Display Black,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,4.5,2,2,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt = [], []
    for i, (text, a, b) in enumerate(rows, 1):
        up = text.upper()
        w = FK.getlength(up) + len(up)
        k = min(100, int(940 / w * 100))
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},KZ,,0,0,0,,{anim(k)}{{\\pos(540,1580)}}" + hl(up))
        srt.append(f"{i}\n{srt_ts(a)} --> {srt_ts(b)}\n{up}\n")
    open(S + "subs_kz.ass", "w").write(hdr + "\n".join(ev) + "\n")
    open(S + "subs_kz.srt", "w").write("\n".join(srt))
    print("subs", len(rows))

# ------------------------------------------------------------------ video
GR = "unsharp=5:5:0.3:5:5:0.0"
def render_video():
    for fn in os.listdir(SEGDIR): os.remove(SEGDIR + fn)
    END_F = round(VID_END * FPS)
    HE = TR[0][1] // 2                                   # hook tail extension (frames) for the first transition
    # 1) hook: hard jump-cuts, concatenated into one clip
    hl = []
    hs_ = [round(TL[l] * FPS) for l in ("h1", "h2", "h3", "h4", "h5")] + [CUTS[0]]
    for i, lab in enumerate(("h1", "h2", "h3", "h4", "h5")):
        n = hs_[i + 1] - hs_[i] + (HE if lab == "h5" else 0)
        out = f"{SEGDIR}h{i}.mp4"; hl.append(f"file '{out}'")
        vf = f"setpts=(PTS-STARTPTS)/{SP},fps=30,scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.3:5:5:0.0"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(SEG[lab][2]), "-i", F_HOOK, "-an", "-vf", vf, "-frames:v", str(n),
             "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "yuv420p", "-r", "30", out])
    open(SEGDIR + "hook.txt", "w").write("\n".join(hl) + "\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", SEGDIR + "hook.txt", "-c", "copy", SEGDIR + "00_hook.mp4"])
    # 2) inserts, each rendered with half of the overlap on both sides
    files = [SEGDIR + "00_hook.mp4"]
    for k, (st, src, inp, z0, z1) in enumerate(SHOTS):
        hs = TR[k][1] // 2
        he = TR[k + 1][1] // 2 if k + 1 < len(SHOTS) else 0
        nxt = CUTS[k + 1] if k + 1 < len(SHOTS) else END_F
        n = nxt - CUTS[k] + hs + he
        d = n / FPS
        if src == "PHOTO":
            args = ["-loop", "1", "-i", FAC]
            vf = (f"scale=2880:3840:flags=lanczos,crop=2160:3840:360:0,"
                  f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        else:
            args = ["-ss", f"{max(0, inp - hs / FPS):.3f}", "-i", src]
            zoom = f"scale=w='trunc(1080*({z0}+({z1}-{z0})*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920,setsar=1"
            vf = f"fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{zoom},{GR}"
        out = f"{SEGDIR}{k + 1:02d}.mp4"; files.append(out)
        run(["ffmpeg", "-v", "error", "-y", *args, "-an", "-vf", vf, "-frames:v", str(n), "-c:v", "libx264",
             "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "yuv420p", "-r", "30", out])
        print(k, TR[k][0], round(st, 2), n, os.path.basename(str(src))[:14], flush=True)
    # 3) group hard-cut neighbours, then xfade (white flash) only between groups
    OV = [0] + [TR[k][1] for k in range(len(SHOTS))]
    groups = [[files[0]]]; first = [0]
    for i in range(1, len(files)):
        if OV[i] > 0:
            groups.append([files[i]]); first.append(i)
        else:
            groups[-1].append(files[i])
    gfiles = []
    for j, g in enumerate(groups):
        if len(g) == 1:
            gfiles.append(g[0]); continue
        lst = f"{SEGDIR}g{j}.txt"; open(lst, "w").write("\n".join(f"file '{x}'" for x in g) + "\n")
        out = f"{SEGDIR}grp{j}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out]); gfiles.append(out)
    ins = []
    for fl in gfiles: ins += ["-i", fl]
    parts, prev = [], "0:v"
    for j in range(1, len(gfiles)):
        i = first[j]; ov = OV[i]
        off = (CUTS[i - 1] - ov / 2) / FPS
        parts.append(f"[{prev}][{j}:v]xfade=transition=fadewhite:duration={ov / FPS:.4f}:offset={off:.4f}[x{j}]")
        prev = f"x{j}"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(parts), "-map", f"[{prev}]", "-c:v", "libx264",
         "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "yuv420p", "-r", "30", OUT + "video_tr.mp4"])

# ------------------------------------------------------------------ audio
def build_voice():
    ins = {F_HOOK: 0, F_BODY: 1, F_CTA: 2}
    args = []
    for p in ins: args += ["-i", p]
    parts, names = [], []
    for i, (lab, fl, ss, se, gap) in enumerate(SEGS):
        d = se - ss
        parts.append(f"[{ins[fl]}:a]atrim=start={ss}:end={se},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=sample_fmts=fltp:channel_layouts=mono,afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.3f}:d=0.012[v{i}]")
        names.append(f"[v{i}]")
        if gap > 0:
            parts.append(f"anullsrc=r=48000:cl=mono,atrim=duration={gap}[g{i}]"); names.append(f"[g{i}]")
    fc = ";".join(parts) + ";" + "".join(names) + f"concat=n={len(names)}:v=0:a=1,atempo={SP}[vo]"
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[vo]", "-c:a", "pcm_s16le", OUT + "voice_raw.wav"])

def sfx_events():
    ev = [("stop", 0.40, -6), ("pop", T("h4", 11.50), -6), ("impact", T("h5", 13.05), -5),
          ("whoosh", HOOK_END - 0.10, -7),
          ("shimmer", T("b2", 24.30), -11), ("shimmer", T("b2", 30.30), -11),
          ("pop", T_ADDR, -8),
          ("click", T("c", 7.70), -8), ("ding", T("c", 9.00), -10)]
    for k in range(1, len(SHOTS) - 1):                 # soft whooshes on transitions (no ending sounds)
        if TR[k][1] > 0:
            ev.append(("whoosh", CUTS[k] / FPS - 0.12, -12))
    return ev

def build_audio():
    build_voice()
    run([sys.executable, S + "music_kz.py", OUT + "music.wav", f"{OFFSET:.4f}", "999", f"{VID_END + OFFSET + 2.0:.2f}", f"{BPM:.4f}"])
    SF = S + "sfx/"
    ev = sfx_events()
    args = ["-i", OUT + "voice_raw.wav", "-i", OUT + "music.wav"]
    for n in sorted({e[0] for e in ev}): args += ["-i", SF + n + ".mp3"]
    idx = {n: i + 2 for i, n in enumerate(sorted({e[0] for e in ev}))}
    parts = [f"[0:a]highpass=f=80,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,"
             f"loudnorm=I=-16:TP=-2,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={VID_END:.3f},asplit=2[voc][vsc]",
             f"[1:a]aformat=channel_layouts=stereo,aresample=48000,volume=-4dB,atrim=0:{VID_END:.3f},afade=t=out:st={VID_END - 2.2:.3f}:d=2.2[mus]",
             "[mus][vsc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350[md]"]
    # split each sfx source as many times as used
    from collections import Counter
    cnt = Counter(e[0] for e in ev); used = Counter()
    for n, c in cnt.items():
        if c > 1:
            parts.append(f"[{idx[n]}:a]asplit={c}" + "".join(f"[{n}{j}]" for j in range(c)))
    labels = []
    for j, (n, t, db) in enumerate(ev):
        src = f"[{n}{used[n]}]" if cnt[n] > 1 else f"[{idx[n]}:a]"
        used[n] += 1
        parts.append(f"{src}aformat=channel_layouts=stereo,aresample=48000,adelay={int(t * 1000)}:all=1,volume={db}dB[s{j}]")
        labels.append(f"[s{j}]")
    parts.append("[voc][md]" + "".join(labels) + f"amix=inputs={2 + len(labels)}:normalize=0:duration=first,"
                 f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:{VID_END:.3f}[aout]")
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(parts), "-map", "[aout]", "-c:a", "pcm_s16le", OUT + "mix.wav"])

# ------------------------------------------------------------------ final
def final(dest):
    G = S + "gfx_kz/"
    t_out = T_ADDR - 0.12
    fc = f"""
[1]scale=1080:1920:flags=lanczos,format=rgba,colorchannelmixer=aa=0.85[sp];
[2]format=rgba,scale=iw*0.75:-1:flags=lanczos,fade=in:st=0:d=0.3:alpha=1,fade=out:st={t_out - 0.15:.2f}:d=0.15:alpha=1[br];
[3]format=rgba,scale=iw*0.58:-1:flags=lanczos,fade=in:st=0:d=0.3:alpha=1,fade=out:st={t_out - 0.15:.2f}:d=0.15:alpha=1[pl];
[4]format=rgba,scale=iw*0.7:-1:flags=lanczos,fade=in:st=0.35:d=0.06:alpha=1,fade=out:st=1.05:d=0.12:alpha=1[stp];
[5]format=rgba,scale=iw*0.8:-1:flags=lanczos,fade=in:st={T_ADDR:.2f}:d=0.15:alpha=1,fade=out:st={T_CTA - 0.2:.2f}:d=0.15:alpha=1[ad];
[6]format=rgba,scale=iw*0.7:-1:flags=lanczos,fade=in:st={T_CTA:.2f}:d=0.15:alpha=1,fade=out:st={T_END - 0.2:.2f}:d=0.15:alpha=1[cta];
[7]format=rgba,scale=iw*0.65:-1:flags=lanczos,fade=in:st={T_END:.2f}:d=0.2:alpha=1[end];
[0][sp]overlay=0:0[v2];
[v2][pl]overlay=(W-w)/2:200:enable='lt(t,{t_out:.2f})'[v3];
[v3][br]overlay=(W-w)/2:1280:enable='lt(t,{t_out:.2f})'[v4];
[v4][stp]overlay=(W-w)/2:700:enable='between(t,0.3,1.2)'[v6];
[v6][ad]overlay=(W-w)/2:1150:enable='between(t,{T_ADDR - 0.05:.2f},{T_CTA:.2f})'[v7];
[v7][cta]overlay=(W-w)/2:1080:enable='between(t,{T_CTA - 0.05:.2f},{T_END:.2f})'[v8];
[v8][end]overlay=(W-w)/2:1030:enable='gte(t,{T_END - 0.05:.2f})'[v9];
[v9]ass=subs_kz.ass:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p[vout]"""
    L = f"-loop 1 -t {VID_END:.2f} -i"
    cmd = (f"cd {S} && ffmpeg -v error -y -i {OUT}video_tr.mp4 -i sparkle_kz.mov "
           f"{L} {G}brand.png {L} {G}plate.png {L} {G}stop.png {L} {G}address.png {L} {G}cta.png {L} {G}endcard.png "
           f"-i {OUT}mix.wav -filter_complex \"{fc}\" -map \"[vout]\" -map 8:a -t {VID_END:.2f} "
           f"-c:v libx264 -preset slow -crf 17 -profile:v high -level 4.2 -maxrate 12M -bufsize 24M -r 30 "
           f"-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k "
           f"-movflags +faststart {dest}")
    run(["bash", "-c", cmd])

if stage == "subs": make_subs()
elif stage == "video": render_video()
elif stage == "audio": build_audio()
elif stage == "final": final(sys.argv[2])
