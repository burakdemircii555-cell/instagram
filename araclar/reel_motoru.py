# Genel Reels motoru: python3 reel_motoru.py sahne.json cikti.mp4 [kapak_saniyesi]
# kapak_saniyesi verilirse MP4 yerine o anın PNG karesi kaydedilir.
import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + os.sep
def font(name, size): return ImageFont.truetype(F + name, size)
ACC = (198, 255, 0)      # neon yeşil
WHITE = (255, 255, 255)
GREY = (170, 182, 196)

# --- Sahne verisi (JSON'dan) ---
import json
SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
BRAND = SPEC.get("marka", "UZATMA DAKİKASI")
HOOK = (SPEC["hook"]["ust"], SPEC["hook"]["vurgu"], SPEC["hook"]["alt"])
ITEMS = [(s["rozet"], s["baslik"], s["satir1"], s["satir2"], s.get("alt_bilgi", "")) for s in SPEC["sahneler"]]
CTA = (SPEC["cta"]["soru"], SPEC["cta"]["buton"], SPEC["cta"]["alt"])
T_HOOK, T_ITEM, T_CTA = SPEC.get("sure_hook", 3.0), SPEC.get("sure_sahne", 5.0), SPEC.get("sure_cta", 3.5)
# Sahne bazında süre: sahnede "sure" varsa o, yoksa sure_sahne (seslendir.py doldurur)
DURS = [float(sc.get("sure", T_ITEM)) for sc in SPEC["sahneler"]]
STARTS = [T_HOOK + sum(DURS[:k]) for k in range(len(DURS))]
T_BODY = sum(DURS)
TOTAL = T_HOOK + T_BODY + T_CTA
# Seslendirme dosyası (JSON'un bulunduğu klasöre göre göreli yol)
SES = SPEC.get("ses_dosyasi")
if SES: SES = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), SES)

# --- Arka plan (bir kez çizilir) ---
def make_bg():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(8 + 6*t), int(20 + 24*t), int(28 + 8*t)))
    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    c = (255, 255, 255, 22)
    ld.rectangle([60, 140, W-60, H-140], outline=c, width=4)
    ld.line([(60, H//2), (W-60, H//2)], fill=c, width=4)
    ld.ellipse([W//2-190, H//2-190, W//2+190, H//2+190], outline=c, width=4)
    ld.rectangle([W//2-300, 140, W//2+300, 480], outline=c, width=4)
    ld.rectangle([W//2-300, H-480, W//2+300, H-140], outline=c, width=4)
    bg = Image.alpha_composite(bg.convert("RGBA"), lines)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-200, 500, W+200, 1500], fill=(198, 255, 0, 26))
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(160)))
    return bg

BG = make_bg()

# --- Görsel arka planlar (isteğe bağlı): bölümde "gorsel" varsa yavaş yakınlaşan/kayan fotoğraf ---
from PIL import ImageEnhance
JDIR = os.path.dirname(os.path.abspath(sys.argv[1]))
_GOLGE = Image.new("L", (1, H))
for _y in range(H):
    _t = _y / H  # üst ve alt koyu, orta biraz daha açık: yazı her yerde okunur
    _GOLGE.putpixel((0, _y), int(165 + 70 * min(1, abs(_t - 0.45) * 2.4)))
_GOLGE = _GOLGE.resize((W, H))
_KATMAN = Image.new("RGBA", (W, H), (6, 14, 20, 0)); _KATMAN.putalpha(_GOLGE)
_CACHE = {}
def _gorsel(bolum):
    ad = bolum.get("gorsel")
    if not ad: return None
    if ad not in _CACHE:
        im = Image.open(os.path.join(JDIR, ad)).convert("RGB")
        k = max(W * 1.18 / im.width, H * 1.18 / im.height)  # kaydırma payı için %18 büyük
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        _CACHE[ad] = ImageEnhance.Color(im).enhance(1.08)
    return _CACHE[ad]
HAREKETLER = ["yakin", "uzak", "sag", "sol"]
def bg_for(bolum, p, idx):
    im = _gorsel(bolum)
    if im is None: return BG.copy()
    hk = bolum.get("hareket") or HAREKETLER[idx % 4]
    p = max(0.0, min(1.0, p))
    z = {"yakin": 1.0 - 0.14 * p, "uzak": 0.86 + 0.14 * p}.get(hk, 0.9)  # görünen pencere oranı
    cw = int(im.width * z)
    ch = int(cw * H / W)
    if ch > im.height: ch = im.height; cw = int(ch * W / H)
    mx, my = im.width - cw, im.height - ch
    fx = {"sag": p, "sol": 1 - p}.get(hk, 0.5)
    x, y = int(mx * fx), int(my * 0.5)
    fr = im.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR).convert("RGBA")
    return Image.alpha_composite(fr, _KATMAN)

def ease(t):  # easeOutCubic, 0..1
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_c(layer, y, text, f, fill, alpha=1.0, dy=0, maxw=900, gap=1.18):
    d = ImageDraw.Draw(layer)
    lines = wrap(d, text, f, maxw)
    a = int(255 * max(0, min(1, alpha)))
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y + dy), ln, font=f, fill=fill + (a,))
        y += int(f.size * gap)
    return y

def brand_bar(layer, frac):
    d = ImageDraw.Draw(layer)
    f = font("Inter-Bold.otf", 34)
    w = d.textlength(BRAND, font=f)
    d.text(((W - w) / 2, 200), BRAND, font=f, fill=GREY + (255,))
    d.rounded_rectangle([140, 262, W-140, 270], radius=4, fill=(255, 255, 255, 40))
    d.rounded_rectangle([140, 262, 140 + int((W-280) * frac), 270], radius=4, fill=ACC + (255,))

def frame(t):
    if t < T_HOOK:
        img = bg_for(SPEC["hook"], t / T_HOOK, 0)
    elif t < T_HOOK + T_BODY:
        _i = max(k for k in range(len(STARTS)) if STARTS[k] <= t)
        img = bg_for(SPEC["sahneler"][_i], (t - STARTS[_i]) / DURS[_i], _i + 1)
    else:
        img = bg_for(SPEC["cta"], (t - T_HOOK - T_BODY) / T_CTA, len(DURS) + 1)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    brand_bar(L, t / TOTAL)
    if t < T_HOOK:
        p = t / 0.45
        y = text_c(L, 640, HOOK[0], font("Inter-ExtraBold.otf", 92), WHITE, ease(p), dy=int(60*(1-ease(p))))
        s = ease((t - 0.25) / 0.4)
        f2 = font("Inter-ExtraBold.otf", int(150 * (0.6 + 0.4 * s)))
        text_c(L, y + 10, HOOK[1], f2, ACC, s)
        text_c(L, 1180, HOOK[2], font("Inter-SemiBold.otf", 54), WHITE, ease((t - 0.8) / 0.5), maxw=820)
    elif t < T_HOOK + T_BODY:
        i = max(k for k in range(len(STARTS)) if STARTS[k] <= t)
        lt = t - STARTS[i]
        num, title, l1, l2, yr = ITEMS[i]
        out = 1 - ease((lt - (DURS[i] - 0.3)) / 0.3)  # çıkış
        d = ImageDraw.Draw(L)
        s = ease(lt / 0.35)
        k = 0.5 + 0.5 * s
        cx, cy = W // 2, 520
        fn = font("Inter-ExtraBold.otf", int((130 if len(num) <= 2 else 70) * k))
        nw = d.textlength(num, font=fn)
        r = int(120 * k); hw = max(r, nw / 2 + 50 * k)
        d.rounded_rectangle([cx-hw, cy-r, cx+hw, cy+r], radius=r, fill=ACC + (int(255*out),))
        d.text((cx - nw/2, cy - fn.size*0.62), num, font=fn, fill=(10, 22, 30, int(255*out)))
        a1 = ease((lt - 0.2) / 0.4) * out
        y = text_c(L, 730, title, font("Inter-ExtraBold.otf", 86), WHITE, a1, dy=int(40*(1-a1)), maxw=920)
        a2 = ease((lt - 0.7) / 0.4) * out
        y = text_c(L, y + 50, l1, font("Inter-SemiBold.otf", 56), WHITE, a2, maxw=880)
        a3 = ease((lt - 1.8) / 0.4) * out   # vurucu cümle gecikmeli gelir
        y = text_c(L, y + 10, l2, font("Inter-Bold.otf", 58), ACC, a3, dy=int(30*(1-a3)), maxw=880)
        text_c(L, max(y + 70, 1380), yr, font("Inter-Medium.otf", 42), GREY, a2)
    else:
        lt = t - (T_HOOK + T_BODY)
        a = ease(lt / 0.4)
        y = text_c(L, 720, CTA[0], font("Inter-ExtraBold.otf", 84), WHITE, a, dy=int(40*(1-a)), maxw=900)
        b = ease((lt - 0.4) / 0.4)
        d = ImageDraw.Draw(L)
        f = font("Inter-ExtraBold.otf", 64)
        tw = d.textlength(CTA[1], font=f)
        bx0, by0 = (W - tw)/2 - 50, y + 60
        d.rounded_rectangle([bx0, by0, bx0 + tw + 100, by0 + 120], radius=60, fill=ACC + (int(255*b),))
        d.text(((W - tw)/2, by0 + 22), CTA[1], font=f, fill=(10, 22, 30, int(255*b)))
        text_c(L, by0 + 210, CTA[2], font("Inter-SemiBold.otf", 50), GREY, ease((lt - 0.9)/0.4))
    return Image.alpha_composite(img, L).convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        *(["-i", SES] if SES else ["-f", "lavfi", "-t", str(TOTAL), "-i", "anullsrc=r=44100:cl=stereo"]),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("ok", OUT, n, "frames")
