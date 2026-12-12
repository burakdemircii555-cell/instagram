# Seslendirme: python3 araclar/seslendir.py sahneler/reel_XX.json [--hiz 0.95]
# Sahne JSON'undaki "ses" alanlarını Piper ile sese çevirir, her bölümün süresini
# sesin uzunluğuna göre ayarlar (sure_hook, sahne.sure, sure_cta), tek bir ses
# kaydı (sahneler/reel_XX_ses.wav) üretir ve JSON'a "ses_dosyasi" olarak yazar.
# Sonra video her zamanki gibi üretilir: python3 araclar/reel_motoru.py ...
import argparse, base64, json, os, re, subprocess, sys, tempfile, wave, array, urllib.request

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(KOK, "araclar", "sesler", "tr_TR-dfki-medium.onnx")
MODEL_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx"

# Bölüm süresi = max(en kısa süre, ses + pay). Sahnede yazılar kademeli geldiği için pay daha uzun.
MIN = {"hook": 3.0, "sahne": 4.0, "cta": 3.5}
PAY = {"hook": 0.35, "sahne": 0.6, "cta": 0.6}
BASLA = 0.15  # her bölümde sesin başlama gecikmesi (sn)

OKUNUS = {"UEFA": "uefa", "FIFA": "fifa", "VAR": "var", "ŞL": "Şampiyonlar Ligi"}


def duzelt(metin):
    for k, v in OKUNUS.items():
        metin = re.sub(rf"\b{k}\b", v, metin)
    return metin.strip()


def sentezle(metin, hedef, hiz):
    p = subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "-f", hedef, "--length-scale", str(hiz)],
                       input=duzelt(metin).encode("utf-8"), capture_output=True)
    if p.returncode != 0:
        sys.exit("piper hatası: " + p.stderr.decode(errors="ignore")[-400:])
    with wave.open(hedef) as w:
        return w.getframerate(), w.readframes(w.getnframes())


# --- Gemini TTS (ücretsiz kota; anahtar ağ vekili tarafından x-goog-api-key başlığına eklenir) ---
GEMINI = "https://generativelanguage.googleapis.com/v1beta"
STIL = "Heyecanlı ama doğal bir Türk futbol anlatıcısı gibi, akıcı ve net oku: "
_MODEL = None


def _istek(url, govde=None):
    req = urllib.request.Request(url, data=json.dumps(govde).encode() if govde else None,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": "vekil-degistirir"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def gemini_model():
    global _MODEL
    if not _MODEL:
        adlar = [m["name"] for m in _istek(f"{GEMINI}/models?pageSize=200").get("models", []) if "tts" in m["name"]]
        if not adlar:
            sys.exit("Gemini'de TTS modeli bulunamadı")
        _MODEL = sorted(adlar, key=lambda n: ("pro" in n, "preview" in n, n))[0]  # flash, kararlı sürüm öncelikli
        print("gemini modeli:", _MODEL)
    return _MODEL


def sentezle_gemini(metin, hedef, ses):
    govde = {"contents": [{"parts": [{"text": STIL + duzelt(metin)}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": ses}}}}}
    for deneme in range(4):
        try:
            c = _istek(f"{GEMINI}/{gemini_model()}:generateContent", govde)
            pcm = base64.b64decode(c["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            return 24000, pcm
        except urllib.error.HTTPError as e:
            if e.code == 429 and deneme < 3:
                import time; time.sleep(20 * (deneme + 1)); continue
            sys.exit(f"Gemini hatası {e.code}: {e.read()[:300]!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--hiz", type=float, default=0.85, help="Piper length-scale: küçük = hızlı")
    ap.add_argument("--motor", choices=["piper", "gemini"], default=None, help="varsayılan: JSON'daki ses_motoru, yoksa piper")
    ap.add_argument("--ses", default="Charon", help="Gemini ses adı (ör. Charon, Puck, Fenrir, Kore, Orus)")
    a = ap.parse_args()
    spec0 = json.load(open(a.json, encoding="utf-8"))
    motor = a.motor or spec0.get("ses_motoru", "piper")
    if motor == "piper" and not os.path.exists(MODEL):
        sys.exit(f"Ses modeli yok: {MODEL}\nİndir: curl -L -o {MODEL} {MODEL_URL} (ve aynı adrese .json ekleyerek)")

    spec = json.load(open(a.json, encoding="utf-8"))
    bolumler = [("hook", spec["hook"])] + [("sahne", s) for s in spec["sahneler"]] + [("cta", spec["cta"])]
    eksik = [i for i, (_, b) in enumerate(bolumler) if not b.get("ses")]
    if eksik:
        sys.exit(f"'ses' alanı eksik bölümler (0=hook): {eksik}")

    parcalar, oran = [], None
    with tempfile.TemporaryDirectory() as tmp:
        for i, (tur, b) in enumerate(bolumler):
            if motor == "gemini":
                r, kare = sentezle_gemini(b["ses"], None, a.ses)
            else:
                r, kare = sentezle(b["ses"], os.path.join(tmp, f"{i}.wav"), a.hiz)
            oran = oran or r
            sn = len(kare) / 2 / r
            sure = round(max(MIN[tur], BASLA + sn + PAY[tur]), 2)
            parcalar.append((sure, kare))
            if tur == "hook": spec["sure_hook"] = sure
            elif tur == "cta": spec["sure_cta"] = sure
            else: b["sure"] = sure
            print(f"{tur:5} {sn:5.2f} sn ses -> {sure:5.2f} sn bölüm")

    toplam = sum(s for s, _ in parcalar)
    ornek = array.array("h", bytes(int(toplam * oran + oran) * 2))
    t = 0.0
    for sure, kare in parcalar:
        bas = int((t + BASLA) * oran)
        veri = array.array("h", kare)
        ornek[bas:bas + len(veri)] = veri
        t += sure
    del ornek[int(toplam * oran):]

    taban = os.path.splitext(os.path.basename(a.json))[0]
    ses_adi = f"{taban}_ses.wav"
    with wave.open(os.path.join(os.path.dirname(os.path.abspath(a.json)), ses_adi), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(oran)
        w.writeframes(ornek.tobytes())
    spec["ses_dosyasi"] = ses_adi
    spec["ses_konusma"] = ses_adi  # fon_muzik.py bunu kullanır; müzik yeniden karıştırılmalı
    spec["ses_motoru"] = motor
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"toplam {toplam:.2f} sn · {ses_adi} yazıldı, JSON güncellendi")


if __name__ == "__main__":
    main()
