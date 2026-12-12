# UZATMA DAKİKASI: Instagram futbol kanalı

Türkçe, yüzsüz futbol Reels kanalı. Strateji ve kurallar: KANAL_STRATEJISI.md.
Ana Claude oturumu **koordinatördür**; işi .claude/agents/ altındaki ajanlara dağıtır.

## Ekip
Araştırmacı, Görsel Yönetmen ve Video Üretici birlikte **Yaratıcı Masa**dır: videonun görünüşüne ortak karar verirler.

| Ajan | Görev | Çıktı |
|---|---|---|
| arastirmaci (Araştırmacı) | Viral konuları ve çok izlenen örnekleri araştırır, haftalık 4 fikir + hook | fikirler/hafta-YYYY-WW.md |
| senarist | Fikir → sahne JSON (seslendirme metni + sahne geçişleri) + kaynaklar | sahneler/reel_XX.json, _kaynaklar.md |
| dogrulayici | Bağımsız bilgi kontrolü, ONAY/RED | kaynaklar dosyasına "Doğrulama" |
| seslendirmen | "ses" metinleri → Piper seslendirme, süreleri sese göre ayarlar + telifsiz fon müziği (kodla bestelenir, kısık sesle karıştırılır) | sahneler/reel_XX_mix.wav, JSON süreleri |
| gorsel-yonetmen | Bölüm başına arka plan görseli tarifi + ücretsiz üretim (Pollinations) + kontrol | sahneler/gorseller/reel_XX/*.jpg |
| video-uretici | MP4 + kapak, görsel kontrol | videolar/reel_XX.mp4, _kapak.png |
| yayin-editoru | Açıklama, hashtag, saat | yayin/reel_XX.md |
| analist | İstatistik → öneri raporu | analiz/hafta-YYYY-WW.md |

## "Bu haftanın videolarını hazırla" akışı
1. arastirmaci → 4 fikri kullanıcıya göster, onay al (değişiklik isterse düzelt).
2. Her onaylı fikir için (fikirler birbirinden bağımsız; paralel çalıştırılabilir):
   senarist → dogrulayici (RED ise senariste geri gönder, en fazla 2 tur) → seslendirmen ‖ **Yaratıcı Masa** → yayin-editoru.
   Yaratıcı Masa (YARATICI_MASA.md, ortak dosya sahneler/reel_XX_masa.md): arastirmaci "görsel referans" → gorsel-yonetmen plan + üretim → video-uretici "önizleme" → (YENİLE varsa) gorsel-yonetmen "düzeltme", en fazla 1 tur → video-uretici final (seslendirme bitmiş olmalı).
   Koordinatör masa dosyasını kullanıcıya özetler; görsel kararlar bu üçlünün işidir.
3. Kullanıcıya videoları, kapakları ve yayın paketlerini dosya olarak gönder.

## "İstatistikleri getirdim" akışı
analist → raporu özetle → bir sonraki arastirmaci çalışmasında rapor kullanılır.

## Kurallar
- Maç klibi / basın fotoğrafı yok (telif). Videolarda seslendirme ve kendi ürettiğimiz kısık fon müziği var; Instagram'da ayrıca müzik eklemek gerekmez (eklenirse videonun orijinal sesi kapatılmamalı).
- Seslendirme: Piper, tr_TR-dfki-medium. Model git'te değil; yoksa: araclar/seslendir.py hata mesajındaki komutla indir (huggingface.co ağ izni gerekir).
- Canlı ofis: https://claude.ai/artifact/KN6TiQ48TsGnzePgWq7fDm — koordinatör her adımda ofis/durum belgesini db_write ile günceller (aktif: koord|fikir|senarist|dogru|ses|video|yayin|analist).
- AI görseller: Instagram'da "Yapay zekâ ile oluşturuldu" etiketi açılır; yayın açıklamasına "Görseller: Pollinations (AI)" yazılır. Gerçek kişi yüzü üretilmez.
- Doğrulanmamış bilgi yayına girmez.
- Video numaraları sıralı: videolar/ içindeki en büyük numara + 1.
