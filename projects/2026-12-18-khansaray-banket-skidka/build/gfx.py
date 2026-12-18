import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W = 1080
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
BLACK = "InterDisplay-Black.otf"; XB = "InterDisplay-ExtraBold.otf"; MED = "InterDisplay-Medium.otf"; SB = "InterDisplay-SemiBold.otf"

def gold_grad(w, h):
    stops = [(0, (255, 244, 200)), (0.35, (240, 200, 110)), (0.55, (196, 140, 50)), (0.7, (250, 214, 130)), (1, (170, 115, 40))]
    g = Image.new("RGB", (1, h))
    for y in range(h):
        p = y / max(h - 1, 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= p <= b:
                t = (p - a) / (b - a); g.putpixel((0, y), tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))); break
    return g.resize((w, h))

def text_layer(txt, fnt, fill="gold", squeeze=1.0, spacing=0, stroke=0, shadow=True, glow=None):
    """returns RGBA image of text with effects, horizontally squeezed"""
    # measure with letter spacing
    chars = list(txt)
    widths = [fnt.getlength(c) for c in chars]
    tw = int(sum(widths) + spacing * (len(chars) - 1)) + 40
    asc, desc = fnt.getmetrics(); th = asc + desc + 40
    mask = Image.new("L", (tw, th), 0); d = ImageDraw.Draw(mask)
    x = 20
    for c, wdt in zip(chars, widths):
        d.text((x, 20), c, font=fnt, fill=255); x += wdt + spacing
    if squeeze != 1.0:
        mask = mask.resize((int(tw * squeeze), th), Image.LANCZOS)
    tw, th = mask.size
    pad = 30
    out = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0); m.paste(mask, (pad, pad))
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(10))
        out.paste(Image.new("RGBA", out.size, (0, 0, 0, 255)), (0, 0), sh.point(lambda v: int(v * 0.75)))
    if glow:
        gl = m.filter(ImageFilter.GaussianBlur(18))
        out.paste(Image.new("RGBA", out.size, glow + (255,)), (0, 0), gl.point(lambda v: int(v * 0.6)))
    if stroke:
        st = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
        out.paste(Image.new("RGBA", out.size, (70, 40, 5, 255)), (0, 0), st)
    if fill == "gold":
        out.paste(gold_grad(*out.size).convert("RGBA"), (0, 0), m)
    else:
        out.paste(Image.new("RGBA", out.size, fill), (0, 0), m)
    return out

def trim(l):
    return l.crop(l.getchannel("A").getbbox())
def in_pill(p, layers, gap=4):
    layers=[trim(l) for l in layers]; h=sum(l.height for l in layers)+gap*(len(layers)-1)
    y=30+(p.height-60-h)//2-3
    for l in layers:
        p.alpha_composite(l, ((p.width-l.width)//2, y)); y+=l.height+gap
    return p
def arrow(size=60):
    a=Image.new("RGBA",(size*2,size+40),(0,0,0,0)); ImageDraw.Draw(a).polygon([(size//2,20),(size*3//2,20),(size,20+size*0.8)],fill=(255,255,255,255)); return a
def center(canvas, layer, y):
    canvas.alpha_composite(layer, ((canvas.width - layer.width) // 2, y))
    return y + layer.height

# ---------- main promo plate (persistent, like ref) ----------
H = 640
c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
y = 0
l1 = text_layer("ҚАҢТАР–АҚПАН  ·  ЯНВАРЬ–ФЕВРАЛЬ", font(MED, 38), fill=(255, 255, 255, 255), spacing=3)
y = center(c, l1, y) - 50
l2 = text_layer("ДО −30%", font(BLACK, 230), fill="gold", squeeze=0.82, stroke=3, glow=(255, 190, 80))
y = center(c, l2, y) - 75
l3 = text_layer("НА БАНКЕТЫ · БАНКЕТТЕРГЕ", font(XB, 50), fill="gold", squeeze=0.9, stroke=2)
y = center(c, l3, y) - 48
l4 = text_layer("ТОЙ  |  ҚЫЗ ҰЗАТУ  |  ЮБИЛЕЙ  |  КОРПОРАТИВ", font(SB, 33), fill=(255, 255, 255, 255), spacing=1)
y = center(c, l4, y)
c = c.crop((0, 0, W, y)); c.save(f"{OUT}/plate.png"); print("plate h", y)

# ---------- brand top ----------
c = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
y = center(c, text_layer("ХАН САРАЙ", font(BLACK, 92), fill="gold", squeeze=0.88, stroke=2, glow=(255, 190, 80)), 0) - 62
y = center(c, text_layer("БАНКЕТНЫЙ ЗАЛ · БАНКЕТ ЗАЛЫ", font(MED, 30), fill=(255, 255, 255, 255), spacing=4), y)
c.crop((0, 0, W, y)).save(f"{OUT}/brand.png")

# ---------- big -30% hit (00:10–13.7) ----------
c = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
y = center(c, text_layer("−30%", font(BLACK, 300), fill="gold", squeeze=0.85, stroke=4, glow=(255, 180, 60)), 0)
c.crop((0, 0, W, y)).save(f"{OUT}/minus30.png")

# ---------- STOP badge ----------
c = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
y = center(c, text_layer("СТОП! · ТОҚТА!", font(BLACK, 120), fill=(255, 255, 255, 255), squeeze=0.85, stroke=0, glow=(230, 30, 40)), 0)
c.crop((0, 0, W, y)).save(f"{OUT}/stop.png")

# ---------- address plate ----------
def pill(w, h, fill, r=None):
    p = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    sh = Image.new("L", p.size, 0); ImageDraw.Draw(sh).rounded_rectangle((30, 36, 30 + w, 36 + h), r or h // 2, fill=170)
    p.paste(Image.new("RGBA", p.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), r or h // 2, fill=fill)
    return p
c = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
y = center(c, text_layer("📍 МЕКЕНЖАЙ · АДРЕС".replace("📍 ", ""), font(SB, 36), fill=(255, 255, 255, 255), spacing=4), 0) - 40
y = center(c, text_layer("ТӨЛЕ БИ, 128", font(BLACK, 110), fill="gold", squeeze=0.85, stroke=3, glow=(255, 190, 80)), y) - 50
y = center(c, text_layer("УЛ. ТОЛЕ БИ, 128", font(SB, 38), fill=(255, 255, 255, 255), spacing=3), y)
c.crop((0, 0, W, y)).save(f"{OUT}/address.png")

# ---------- CTA WhatsApp ----------
c = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
p = pill(880, 150, (37, 211, 102, 255))
t1 = text_layer("WhatsApp-қа жазыңыз", font(BLACK, 58), fill=(255, 255, 255, 255), shadow=False)
t2 = text_layer("Пишите в WhatsApp", font(SB, 40), fill=(255, 255, 255, 235), shadow=False)
in_pill(p, [t1, t2], gap=10)
y = center(c, p, 0) - 20
y = center(c, text_layer("КҮНІ + ҚОНАҚ САНЫ", font(XB, 52), fill="gold", stroke=2), y) - 50
y = center(c, text_layer("ДАТА + КОЛИЧЕСТВО ГОСТЕЙ", font(SB, 36), fill=(255, 255, 255, 255), spacing=2), y) - 30
y = center(c, arrow(60), y + 10)
c.crop((0, 0, W, y)).save(f"{OUT}/cta.png")

# ---------- end card ----------
c = Image.new("RGBA", (W, 600), (0, 0, 0, 0))
y = center(c, text_layer("ДО −30%", font(BLACK, 170), fill="gold", squeeze=0.85, stroke=3, glow=(255, 190, 80)), 0) - 60
y = center(c, text_layer("ҚАҢТАР–АҚПАН · ЯНВАРЬ–ФЕВРАЛЬ", font(XB, 42), fill=(255, 255, 255, 255), spacing=2), y) - 10
y = center(c, in_pill(pill(700, 110, (37, 211, 102, 255)), [text_layer("WhatsApp", font(BLACK, 58), fill=(255, 255, 255, 255), shadow=False)]), y)
y = center(c, arrow(50), y)
c.crop((0, 0, W, y)).save(f"{OUT}/endcard.png")
print("ok")
