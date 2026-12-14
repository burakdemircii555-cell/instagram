# Telifsiz fon müziği: kodla bestelenir, seslendirmenin altına kısık sesle karıştırılır.
# Kullanım: python3 araclar/fon_muzik.py sahneler/reel_XX.json [--ruh epik|gerilim|nostalji|enerjik] [--seviye 0.18]
# Çıktı: sahneler/reel_XX_muzik.wav (yalnız müzik), sahneler/reel_XX_mix.wav (konuşma + müzik)
# JSON'a yazar: "muzik": {ruh, seviye}, "ses_konusma" (konuşma dosyası), "ses_dosyasi" -> mix.
# Konuşma varken müzik otomatik kısılır (sidechain ducking). Seslendirme yeniden yapılırsa bu araç da yeniden çalıştırılmalı.
import argparse, json, os, subprocess, sys, wave, zlib
import numpy as np

SR = 44100
NOTA = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
# akor: (kök, minör mü)
RUHLAR = {
    "epik":     dict(bpm=96,  akorlar=[("D", 1), ("A#", 0), ("F", 0), ("C", 0)], davul="epik"),
    "gerilim":  dict(bpm=88,  akorlar=[("A", 1), ("F", 0), ("D", 1), ("E", 0)], davul="nabiz"),
    "nostalji": dict(bpm=74,  akorlar=[("C", 0), ("G", 0), ("A", 1), ("F", 0)], davul="yok"),
    "enerjik":  dict(bpm=118, akorlar=[("E", 1), ("C", 0), ("G", 0), ("D", 0)], davul="dort"),
}

def hz(nota, oktav):
    return 440.0 * 2 ** ((NOTA[nota] + 12 * (oktav + 1) - 69) / 12)

def akor_notalari(kok, minor, oktav=3):
    f = hz(kok, oktav)
    return [f, f * 2 ** ((3 if minor else 4) / 12), f * 2 ** (7 / 12)]

def zarf(n, atak, birak):
    e = np.ones(n)
    a = max(1, int(atak * SR)); r = max(1, int(birak * SR))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r)
    return e

def pad(frekanslar, n):
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for f in frekanslar:
        for k, amp in ((1, 1.0), (2, 0.35), (3, 0.15), (4, 0.06)):
            for kan, det in ((0, -0.15), (1, 0.15)):  # stereo genişlik için hafif akort kayması
                out[:, kan] += amp * np.sin(2 * np.pi * (f * k + det * k) * t)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t)
    return out * lfo[:, None] / len(frekanslar)

def pluck(f, n):  # piyano/çan benzeri kısa nota
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)
    return s * np.exp(-t * 4.5)

def kick(n):
    t = np.arange(n) / SR
    f = 45 + 80 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def hat(n, rnd):
    t = np.arange(n) / SR
    g = rnd.standard_normal(n)
    g = np.diff(g, prepend=0)  # tiz geçiren
    return g * np.exp(-t * 60) * 0.25

def tom(n, f=95):
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * (1 - 0.25 * t)) * np.exp(-t * 7)

def ekle(buf, sig, bas, kanal=None, gain=1.0):
    i = int(bas * SR)
    if i >= len(buf): return
    sig = sig[: len(buf) - i]
    if kanal is None: buf[i:i + len(sig)] += gain * (sig if sig.ndim == 2 else sig[:, None])
    else: buf[i:i + len(sig), kanal] += gain * sig

def besteleyin(ruh, sure, tohum, dongu=False):
    R = RUHLAR[ruh]; rnd = np.random.default_rng(tohum)
    beat = 60 / R["bpm"]; bar = 4 * beat
    n = int(sure * SR)
    muz = np.zeros((n, 2))
    nbar = int(np.ceil(sure / bar))
    for b in range(nbar):
        kok, minor = R["akorlar"][b % len(R["akorlar"])]
        notalar = akor_notalari(kok, minor)
        t0 = b * bar
        m = int(bar * SR) + int(0.6 * SR)
        ekle(muz, pad(notalar, m) * zarf(m, 0.5, 0.8)[:, None] * 0.5, t0)
        # bas: kök, bir oktav aşağı
        f_bas = notalar[0] / 2
        for v in range(4 if R["davul"] in ("dort", "nabiz") else 2):
            mb = int(beat * SR * (1 if R["davul"] in ("dort", "nabiz") else 2))
            tb = np.arange(mb) / SR
            ekle(muz, np.sin(2 * np.pi * f_bas * tb) * np.exp(-tb * 3) * 0.45, t0 + v * mb / SR)
        # arpej (pluck), bir oktav yukarı
        arp = [notalar[0] * 2, notalar[1] * 2, notalar[2] * 2, notalar[1] * 2]
        adim = beat / (2 if ruh in ("enerjik", "gerilim") else 1)
        for k in range(int(bar / adim)):
            ekle(muz, pluck(arp[k % 4], int(0.9 * SR)), t0 + k * adim, kanal=k % 2, gain=0.22)
        # davul
        for v in range(4):
            tv = t0 + v * beat
            if R["davul"] == "dort":
                ekle(muz, kick(int(0.4 * SR)), tv, gain=0.8)
                ekle(muz, hat(int(0.1 * SR), rnd), tv + beat / 2, gain=0.6)
            elif R["davul"] == "nabiz":
                if v % 2 == 0: ekle(muz, kick(int(0.4 * SR)), tv, gain=0.6)
                for h in range(2): ekle(muz, hat(int(0.06 * SR), rnd), tv + h * beat / 2, gain=0.35)
            elif R["davul"] == "epik":
                if v == 0: ekle(muz, kick(int(0.5 * SR)), tv, gain=0.9)
                if v == 2: ekle(muz, tom(int(0.5 * SR)), tv, gain=0.6)
                if v == 3 and b % 2 == 1:
                    ekle(muz, tom(int(0.3 * SR), 120), tv, gain=0.4); ekle(muz, tom(int(0.3 * SR), 110), tv + beat / 2, gain=0.4)
    # başta yumuşak giriş, sonda çıkış (döngü bitişli videoda kısa: başa sarınca kopukluk olmasın)
    muz *= (zarf(n, 0.08, 0.25) if dongu else zarf(n, 1.2, 2.0))[:, None]
    return muz / (np.abs(muz).max() + 1e-9) * 0.89

def wav_yaz(yol, x):
    with wave.open(yol, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--ruh", choices=list(RUHLAR))
    ap.add_argument("--seviye", type=float, help="müzik seviyesi (0.05-0.35, varsayılan 0.18)")
    a = ap.parse_args()
    d = json.load(open(a.json, encoding="utf-8"))
    jdir = os.path.dirname(os.path.abspath(a.json))
    ad = os.path.splitext(os.path.basename(a.json))[0]
    eski = d.get("muzik", {})
    ruh = a.ruh or eski.get("ruh") or "epik"
    seviye = a.seviye or eski.get("seviye") or 0.18
    konusma = d.get("ses_konusma") or d.get("ses_dosyasi")
    if not konusma or konusma.endswith("_mix.wav"):
        sys.exit("Önce seslendirme yapılmalı: python3 araclar/seslendir.py " + a.json)
    sure = d.get("sure_hook", 3.0) + sum(float(s.get("sure", d.get("sure_sahne", 5.0))) for s in d["sahneler"]) + d.get("sure_cta", 3.5)
    muz = besteleyin(ruh, sure + (0.0 if d.get("dongu") else 0.5), zlib.crc32(ad.encode()), bool(d.get("dongu")))
    m_yol = os.path.join(jdir, ad + "_muzik.wav"); wav_yaz(m_yol, muz)
    mix_ad = ad + "_mix.wav"
    # konuşma: 44.1k stereo; müzik: seviye + hafif yankı, konuşma varken kısılır
    filtre = (f"[0:a]aresample={SR},pan=stereo|c0=c0|c1=c0,asplit=2[k][kz];"
              f"[1:a]volume={seviye},aecho=0.8:0.6:70|140:0.22|0.12[m];"
              f"[m][kz]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=500[md];"
              f"[k][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(jdir, konusma), "-i", m_yol,
                    "-filter_complex", filtre, "-map", "[o]", "-ar", str(SR), os.path.join(jdir, mix_ad)], check=True)
    d["ses_konusma"] = konusma
    d["ses_dosyasi"] = mix_ad
    d["muzik"] = {"ruh": ruh, "seviye": seviye}
    json.dump(d, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(a.json, "a").write("\n")
    print(f"ok {mix_ad} ruh={ruh} seviye={seviye} sure={sure:.1f}sn")

if __name__ == "__main__":
    main()
