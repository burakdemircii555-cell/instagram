# Profil fotoğrafı ve öne çıkan kapakları üretir: python3 marka/logo_uret.py
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "..", "araclar", "fonts")
ACC = (198, 255, 0); BG = (8, 16, 24)
GLYPH = {  # 5x7 nokta matris
 "9": ["01110","10001","10001","01111","00001","00010","01100"],
 "0": ["01110","10001","10001","10001","10001","10001","01110"],
 "+": ["00000","00100","00100","11111","00100","00100","00000"],
}
def matris(text, cell, on=ACC, off=(16, 22, 22)):
    w = len(text) * 6 * cell - cell; h = 7 * cell
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ch in enumerate(text):
        for r, row in enumerate(GLYPH[ch]):
            for c, v in enumerate(row):
                x = (k * 6 + c) * cell; y = r * cell; m = cell * 0.08
                d.ellipse([x + m, y + m, x + cell - m, y + cell - m], fill=(on if v == "1" else off) + (255,))
    return im
def profil(S=1080):
    im = Image.new("RGB", (S, S), BG)
    # arka planda hafif stadyum ışığı
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse([S*0.1, S*0.05, S*0.9, S*0.85], fill=(40, 90, 70, 120))
    im.paste(glow.filter(ImageFilter.GaussianBlur(S*0.12)), (0, 0), glow.filter(ImageFilter.GaussianBlur(S*0.12)))
    d = ImageDraw.Draw(im)
    # tabela gövdesi (daire içinde güvenli alan: merkez %70)
    bw, bh = int(S*0.84), int(S*0.42); x0, y0 = (S-bw)//2, int(S*0.27)
    d.rounded_rectangle([x0+10, y0+18, x0+bw+10, y0+bh+18], radius=int(S*0.05), fill=(0, 0, 0))
    d.rounded_rectangle([x0, y0, x0+bw, y0+bh], radius=int(S*0.05), fill=(22, 26, 32), outline=(60, 68, 78), width=int(S*0.012))
    d.rounded_rectangle([x0+int(S*0.035), y0+int(S*0.035), x0+bw-int(S*0.035), y0+bh-int(S*0.035)], radius=int(S*0.03), fill=(6, 10, 12))
    m = matris("90+", int(S*0.044))
    mx, my = (S - m.width)//2, y0 + (bh - m.height)//2
    parlama = m.filter(ImageFilter.GaussianBlur(S*0.018))
    im.paste(parlama, (mx, my), parlama); im.paste(m, (mx, my), m)
    # sap
    hw = int(S*0.07); d.rounded_rectangle([(S-hw)//2, y0+bh, (S+hw)//2, int(S*0.86)], radius=int(S*0.02), fill=(22, 26, 32), outline=(60, 68, 78), width=int(S*0.01))
    d.rectangle([(S-hw)//2+int(S*0.012), y0+bh+int(S*0.06), (S+hw)//2-int(S*0.012), y0+bh+int(S*0.075)], fill=ACC)
    return im
def kapak(etiket, sembol, S=1080):
    im = Image.new("RGB", (S, S), BG); d = ImageDraw.Draw(im)
    d.ellipse([S*0.12, S*0.12, S*0.88, S*0.88], outline=ACC, width=int(S*0.018))
    f = ImageFont.truetype(os.path.join(F, "Inter-ExtraBold.otf"), int(S*(0.38 if len(sembol) == 1 else 0.3)))
    w = d.textlength(sembol, font=f); d.text(((S-w)/2, S*0.5 - f.size*0.62), sembol, font=f, fill=ACC)
    return im
if __name__ == "__main__":
    p = profil(); p.save(os.path.join(D, "profil_fotografi.png"))
    # dairesel önizleme (Instagram görünümü, küçük boy)
    mask = Image.new("L", p.size, 0); ImageDraw.Draw(mask).ellipse([0, 0, *p.size], fill=255)
    on = Image.new("RGBA", p.size, (255, 255, 255, 0)); on.paste(p, (0, 0), mask)
    on.resize((320, 320), Image.LANCZOS).save(os.path.join(D, "_onizleme_daire.png"))
    on.resize((110, 110), Image.LANCZOS).save(os.path.join(D, "_onizleme_kucuk.png"))
    os.makedirs(os.path.join(D, "one_cikanlar"), exist_ok=True)
    for ad, s in [("inanmasi_zor", "!?"), ("bu_futbolcu_kim", "?"), ("kural_dosyasi", "§"), ("unutulmaz_geceler", "★"), ("sence", "VS")]:
        kapak(ad, s).save(os.path.join(D, "one_cikanlar", ad + ".png"))
    print("ok")
