"""Shared timeline plan for the Kazakh version."""
import json, re
U = "/root/.claude/uploads/71f529d4-5de4-50bc-9804-44771ad2f5df/"
S = "/tmp/claude-0/s/127559753884/scratchpad/"
K = S + "kz/"
SP = 1.1   # speech speed-up (same as the Russian cut)
FPS = 30

F_HOOK = U + "694cecda-IMG_6879.MOV"
F_BODY = U + "da2edf3f-IMG_6873.MOV"
F_CTA = U + "14dc8aa8-IMG_6874.MOV"
J = {"h": K + "694cecda-IMG_6879.json", "b": K + "da2edf3f-IMG_6873.json", "c": K + "14dc8aa8-IMG_6874.json"}

# label, file, src start, src end, silence after (src seconds)
SEGS = [
    ("h1", F_HOOK, 2.30, 3.55, 0.0),
    ("h2", F_HOOK, 3.75, 6.70, 0.0),
    ("h3", F_HOOK, 7.50, 9.25, 0.0),
    ("h4", F_HOOK, 9.75, 12.80, 0.0),
    ("h5", F_HOOK, 12.95, 15.05, 0.30),
    ("b1", F_BODY, 1.20, 19.70, 0.20),
    ("b2", F_BODY, 22.40, 38.80, 0.25),
    ("c", F_CTA, 1.25, 17.30, 0.0),
]
TL = {}     # label -> timeline start
cum = 0.0
for lab, f, ss, se, gap in SEGS:
    TL[lab] = cum / SP
    cum += (se - ss) + gap
VOICE_END = cum / SP
VID_END = VOICE_END + 0.35
SEG = {s[0]: s for s in SEGS}


def T(lab, t):
    """timeline time of source time t inside segment lab"""
    return TL[lab] + (t - SEG[lab][2]) / SP


HOOK_END = T("h5", SEG["h5"][3])

# ---- inserts: (timeline start, file, in-point, zoom0, zoom1)  ('PHOTO' = facade still)
FAC = U + "6738cef0-image.jpg"
def f(n): return U + n
SHOTS = [
    (HOOK_END,        f("545c5dc7-IMG_5531.mp4"), 0.4, 1.0, 1.06),
    (T("b1", 4.00),   f("488d30b9-7098857c8c5a4bb5a18082548c21e1cb.mp4"), 21.0, 1.0, 1.05),
    (T("b1", 5.15),   f("488d30b9-7098857c8c5a4bb5a18082548c21e1cb.mp4"), 64.0, 1.0, 1.05),
    (T("b1", 6.35),   f("c5b96947-IMG_4628.mp4"), 19.0, 1.0, 1.05),
    (T("b1", 7.40),   f("b56a4333-IMG_4627.mp4"), 4.0, 1.0, 1.06),
    (T("b1", 10.15),  f("4ecc86ae-IMG_4642.mp4"), 5.0, 1.0, 1.06),
    (T("b1", 12.95),  f("98fafcbb-IMG_5509.mp4"), 0.3, 1.0, 1.06),
    (T("b1", 15.40),  f("1f1b36e4-IMG_4920.mp4"), 0.5, 1.0, 1.06),
    (T("b1", 17.55),  f("8b662d8f-IMG_5512.mp4"), 4.0, 1.0, 1.06),
    (T("b2", 22.40),  f("5e32cce4-IMG_5529.mp4"), 2.0, 1.0, 1.05),
    (T("b2", 24.30),  f("2d6a25ec-IMG_4927.mp4"), 0.5, 1.0, 1.05),
    (T("b2", 26.55),  f("451e1ef7-IMG_4612.mp4"), 6.0, 1.0, 1.06),
    (T("b2", 30.30),  f("aaff865b-IMG_5239.mp4"), 0.5, 1.0, 1.06),
    (T("b2", 33.20),  f("cf3fa4de-IMG_4593.mp4"), 3.0, 1.0, 1.05),
    (T("b2", 34.35),  f("fed3d822-IMG_4573.mp4"), 12.0, 1.0, 1.05),
    (T("b2", 35.65),  f("e83090f3-IMG_4625.mp4"), 1.5, 1.0, 1.06),
    (T("c", 1.25),    f("008823b2-IMG_5513.mp4"), 2.0, 1.0, 1.06),
    (T("c", 4.95),    "PHOTO", 0, 1.12, 1.0),
    (T("c", 7.65),    f("40f6dccc-IMG_4575.mp4"), 0.5, 1.0, 1.06),
    (T("c", 9.00),    f("b268b708-IMG_5523.mp4"), 3.3, 1.0, 1.06),
    (T("c", 11.90),   f("5ff0527e-IMG_4640.mp4"), 20.0, 1.0, 1.06),
    (T("c", 14.50),   "PHOTO", 0, 1.0, 1.10),
]

# ---- transitions between inserts: (xfade name, overlap frames, even)
_cyc = ["slideleft", "zoomin", "smoothleft", "slideright", "wipeleft", "fadewhite", "smoothright"]
TR = []
for _k in range(len(SHOTS)):
    if _k == 0: TR.append(("fadewhite", 8))
    elif _k == len(SHOTS) - 1: TR.append(("zoomin", 8))
    else: TR.append((_cyc[(_k - 1) % len(_cyc)], 6))
TR = [(n, ov if n == "fadewhite" else 0) for n, ov in TR]   # only white flashes, other cuts are hard
CUTS = [round(sh[0] * FPS) for sh in SHOTS]       # cut frame of each insert

# overlay times
T_ADDR = T("c", 4.95)
T_CTA = T("c", 7.65)
T_END = T("c", 14.50)

# ---- music
N_BARS = max(1, round((VID_END - 0.9 - HOOK_END) / 2.0))
BAR = (VID_END - 0.9 - HOOK_END) / N_BARS
BPM = 240.0 / BAR
DROP_BAR = 7
END_BAR = DROP_BAR + N_BARS
OFFSET = DROP_BAR * BAR - HOOK_END

# ---- subtitles from word timestamps
PUNCT = ".,?!:;"
def load_words(key):
    d = json.load(open(J[key]))
    out = []
    for w in d["words"]:
        if w["type"] != "word": continue
        out.append([w["text"], w["start"], w["end"]])
    return out

def prep(words):
    """merge number words, brand, drop fillers"""
    out = []; i = 0
    low = lambda s: s.lower().strip(PUNCT + "-–— ")
    while i < len(words):
        t, s, e = words[i]
        if t.strip() in ("-", "–", "—"):      # stray dash token -> attach to previous word
            if out: out[-1][0] += " —"
            i += 1; continue
        if low(t) in ("ааа", "аа"):
            i += 1; continue
        if low(t) == "отыз" and i + 1 < len(words) and low(words[i + 1][0]).startswith("пайыз"):
            tail = words[i + 1][0]
            p = tail[-1] if tail[-1] in PUNCT else ""
            out.append(["30%-ға" + p, s, words[i + 1][2]]); i += 2; continue
        if low(t) == "жүз" and i + 2 < len(words) and low(words[i + 1][0]) == "жиырма":
            tail = words[i + 2][0]
            p = tail[-1] if tail[-1] in PUNCT else ""
            out.append(["128" + p, s, words[i + 2][2]]); i += 3; continue
        if low(t) == "хансарай":
            p = t[-1] if t[-1] in PUNCT else ""
            out.append(["Хан Сарай" + p, s, e]); i += 1; continue
        out.append([t, s, e]); i += 1
    return out

def chunks_for(seg_label, key):
    lab, fl, ss, se, gap = SEG[seg_label]
    ws = [w for w in prep(load_words(key)) if w[1] >= ss - 0.03 and w[2] <= se + 0.06]
    chunks, cur = [], []
    def flush():
        nonlocal cur
        if cur:
            chunks.append(cur); cur = []
    for w in ws:
        if cur:
            joined = " ".join(x[0] for x in cur) + " " + w[0]
            if len(joined) > 26 or len(cur) >= 5 or (w[1] - cur[-1][2]) > 0.6:
                flush()
        cur.append(w)
        last = w[0][-1]
        if last in ".?!":
            flush()
        elif last in ",:;" and len(cur) >= 2:
            flush()
    flush()
    # glue orphan one-word chunks (e.g. "онда?", "128.") to the previous chunk
    merged = []
    for c in chunks:
        if merged and len(c) == 1 and len(c[0][0]) <= 8 and \
           len(" ".join(x[0] for x in merged[-1] + c)) <= 31 and (c[0][1] - merged[-1][-1][2]) < 0.5:
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
    chunks = merged
    res = []
    for c in chunks:
        text = " ".join(x[0] for x in c)
        res.append([text, T(seg_label, c[0][1]) - 0.04, T(seg_label, c[-1][2]) + 0.15])
    return res

def all_rows(labels_keys):
    rows = []
    for lab, key in labels_keys:
        rows += chunks_for(lab, key)
    rows.sort(key=lambda r: r[1])
    for i, r in enumerate(rows):                       # no overlaps, min length
        nxt = rows[i + 1][1] - 0.02 if i + 1 < len(rows) else VID_END
        r[2] = min(max(r[2], r[1] + 0.45), nxt)
        r[1] = max(r[1], 0.0)
    return rows

LK = [("h1", "h"), ("h2", "h"), ("h3", "h"), ("h4", "h"), ("h5", "h"), ("b1", "b"), ("b2", "b"), ("c", "c")]

if __name__ == "__main__":
    print("VOICE_END %.2f VID_END %.2f HOOK_END %.2f" % (VOICE_END, VID_END, HOOK_END))
    print("T_ADDR %.2f T_CTA %.2f T_END %.2f" % (T_ADDR, T_CTA, T_END))
    print("BPM %.2f bars %d OFFSET %.3f END_BAR %d" % (BPM, N_BARS, OFFSET, END_BAR))
    for k, v in TL.items(): print(k, round(v, 2))
    for r in all_rows(LK): print("%6.2f-%6.2f  %s" % (r[1], r[2], r[0]))
