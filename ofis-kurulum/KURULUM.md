# 3D Kedi Ofisi kurulumu (kendi bilgisayarında)

Ofis, açık kaynak **ajan-ofisi** projesiyle çalışır: https://github.com/selmakcby/ajan-ofisi
Bu klasördeki 3 dosya onu bizim ekibe göre ayarlar: `ajanlar.json`, `kopru.json`, `CLAUDE.md`.

> Lisans: PolyForm Noncommercial. Kişisel ve ticari olmayan kullanım serbest. Kanal para kazanmaya başlarsa
> proje sahibinden GitHub üzerinden izin istemek gerekir.

## Gerekenler
- **Mac veya Linux.** Windows'ta WSL (Ubuntu) içinde çalışır; aşağıdaki "Windows" adımlarını uygula.
- Python 3.10+, ffmpeg, tmux, Claude Code (`claude` komutu, giriş yapılmış)
- Mac'te tek komutla:
  ```bash
  brew install python ffmpeg tmux
  ```

## Windows: önce WSL (bir kez, yaklaşık 15 dakika)
1. Başlat menüsünde **PowerShell**'e sağ tıkla → **Yönetici olarak çalıştır**, sonra:
   ```powershell
   wsl --install -d Ubuntu
   ```
   Bilgisayarı yeniden başlat. Açılışta Ubuntu penceresi gelir, bir kullanıcı adı ve şifre belirle.
2. Bundan sonraki **bütün komutları Ubuntu penceresinde** çalıştır (Başlat → "Ubuntu"). Gerekli araçlar:
   ```bash
   sudo apt update && sudo apt install -y python3 python3-pip python3-pil ffmpeg tmux git curl
   ```
3. Claude Code'u Ubuntu'nun içine kur ve giriş yap (Windows'taki Claude uygulaması bu iş için yetmez):
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   ```bash
   claude
   ```
   İlk açılışta tarayıcıda giriş yapmanı ister. Giriş bitince `/exit` yazıp çık.
4. Aşağıdaki 1-3. adımlara devam et. `pip install` hata verirse atla: `python3-pil` paketi zaten Pillow'u kurdu.
   Ofisi Windows'taki normal tarayıcında (Chrome/Edge) http://127.0.0.1:8796 adresinden açabilirsin.
   Videolar Windows Gezgini'nde `\\wsl$\Ubuntu\home\<kullanıcı-adın>\instagram-futbol\videolar` yolunda.

## 1. Kanal projesini indir
Depo özel (private) olduğu için önce GitHub'a bir kez giriş yap (sorulara Enter ile varsayılanı seç, tarayıcıda onayla):
```bash
sudo apt install -y gh && gh auth login
```
Sonra deponu ana klasörüne indir. Yol tam olarak `~/instagram-futbol` olmalı:
```bash
git clone https://github.com/burakdemircii555-cell/instagram.git ~/instagram-futbol
```
```bash
python3 -m pip install -r ~/instagram-futbol/requirements.txt
```

## 2. Ofisi indir ve bizim ayarları kopyala
```bash
git clone https://github.com/selmakcby/ajan-ofisi.git ~/ajan-ofisi
```
```bash
cp ~/instagram-futbol/ofis-kurulum/ajanlar.json ~/instagram-futbol/ofis-kurulum/kopru.json ~/instagram-futbol/ofis-kurulum/CLAUDE.md ~/ajan-ofisi/
```

## 3. Ofisi başlat
```bash
cd ~/ajan-ofisi && python3 sunucu.py
```
Tarayıcıda aç: http://127.0.0.1:8796

Ajanları terminalde canlı izlemek istersen ikinci bir terminalde:
```bash
tmux attach -t ofis
```

## Kullanım
- **Kediye tıkla → hazır görev:** Her ajanın butonu sıradaki işi kendisi bulur.
  Sıra: Fikir Ajanı → (fikirleri oku, onayla) → Senarist → Doğrulayıcı → Video Üretici → Yayın Editörü.
- **Alttaki kutudan Koordinatöre yaz:** Örneğin "Fikirler onaylandı, 4 senaryoyu yazın" ya da "#03 RED aldı, düzeltin".
- **Pazar:** Instagram istatistik ekran görüntülerini `~/instagram-futbol/analiz/girdi/` klasörüne koy, Analist'e "Haftalık rapor" ver.
- Çıktılar: videolar `videolar/`, yayın metinleri `yayin/`. Videoyu telefona at, Instagram'da sesi ekleyip paylaş.
- Boşta hiçbir ajan çalışmaz, token harcanmaz.

## Sorun olursa
- Ajan "kurulmadı" görünüyorsa proje `~/instagram-futbol` yolunda değildir. `ajanlar.json` içindeki `cwd` yollarını düzelt.
- Video üretilmiyorsa: `ffmpeg -version` ve `python3 -c "import PIL"` komutlarını dene.
- Kendi açtığın Claude Code oturumları (`~/instagram-futbol` içinde) ofiste Koordinatör'ün masasında görünür.
