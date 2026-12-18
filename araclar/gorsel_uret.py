# Görsel üretimi (ücretsiz, Pollinations):
#   python3 araclar/gorsel_uret.py sahneler/reel_XX.json            # tarifi olup görseli olmayanlar
#   python3 araclar/gorsel_uret.py sahneler/reel_XX.json --yenile s3 # bir bölümü yeni tohumla yeniden üret
# Her bölümdeki (hook, sahneler[i], cta) "gorsel_tarif" (İngilizce prompt) okunur, görsel
# sahneler/gorseller/reel_XX/<bolum>.jpg olarak kaydedilir ve JSON'a "gorsel" yolu yazılır.
# Not: ücretsiz sürüm görsele "pollinations.ai" filigranı koyar; filigran gizlenmez, yayın açıklamasında kaynak belirtilir.
# Ücretsiz sınır ağ başına 45 sn'de 1 görseldir; araç istekler arasında 50 sn bekler, sınırı aşmaya çalışmaz.
import argparse, json, os, sys, time, urllib.parse, urllib.request, zlib

URL = "https://image.pollinations.ai/prompt/{p}?width=1080&height=1920&seed={s}&model=flux"
STIL = (", cinematic photorealistic sports photography, dramatic lighting, shallow depth of field, "
        "vertical 9:16 composition, no text, no letters, no logos, no identifiable faces")


def indir(tarif, tohum, hedef):
    url = URL.format(p=urllib.parse.quote(tarif + STIL), s=tohum)
    for deneme in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "reels-gorsel/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                veri = r.read()
            if veri[:3] != b"\xff\xd8\xff":
                raise ValueError("JPEG değil")
            with open(hedef, "wb") as f:
                f.write(veri)
            return
        except Exception as e:
            print(f"  deneme {deneme + 1} başarısız: {e}")
            time.sleep(60)  # ücretsiz sınır: ağ başına 45 sn'de 1 görsel
    sys.exit(f"görsel indirilemedi: {hedef}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--yenile", nargs="*", default=[], help="yeniden üretilecek bölümler: hook s1 s2 ... cta")
    a = ap.parse_args()
    spec = json.load(open(a.json, encoding="utf-8"))
    taban = os.path.splitext(os.path.basename(a.json))[0]
    jdir = os.path.dirname(os.path.abspath(a.json))
    klasor = os.path.join(jdir, "gorseller", taban)
    os.makedirs(klasor, exist_ok=True)
    bolumler = [("hook", spec["hook"])] + [(f"s{i + 1}", s) for i, s in enumerate(spec["sahneler"])] + [("cta", spec["cta"])]
    for ad, b in bolumler:
        if not b.get("gorsel_tarif"):
            continue
        yol = os.path.join(klasor, f"{ad}.jpg")
        if ad in a.yenile:
            b["gorsel_tohum"] = int(b.get("gorsel_tohum", 0)) + 101
        elif b.get("gorsel") and os.path.exists(os.path.join(jdir, b["gorsel"])):
            continue
        tohum = int(b.setdefault("gorsel_tohum", zlib.crc32((taban + ad).encode()) % 9000 + 1))
        print(f"{ad}: üretiliyor (tohum {tohum})")
        indir(b["gorsel_tarif"], tohum, yol)
        b["gorsel"] = os.path.relpath(yol, jdir)
        kaydet(a.json, spec)  # her görselden sonra kaydet: sonraki biri başarısız olsa da kayıt kaybolmaz
        time.sleep(50)  # ücretsiz sınıra uy (45 sn'de 1 görsel)
    kaydet(a.json, spec)
    print("tamam:", klasor)


def kaydet(yol, spec):
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
