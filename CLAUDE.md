# UZATMA DAKİKASI: Instagram futbol kanalı

Türkçe, yüzsüz futbol Reels kanalı. Strateji ve kurallar: KANAL_STRATEJISI.md.
Ana Claude oturumu **koordinatördür**; işi .claude/agents/ altındaki ajanlara dağıtır.

## Ekip
| Ajan | Görev | Çıktı |
|---|---|---|
| fikir-ajani | Haftalık 4 fikir + hook | fikirler/hafta-YYYY-WW.md |
| senarist | Fikir → sahne JSON + kaynaklar | sahneler/reel_XX.json, _kaynaklar.md |
| dogrulayici | Bağımsız bilgi kontrolü, ONAY/RED | kaynaklar dosyasına "Doğrulama" |
| video-uretici | MP4 + kapak, görsel kontrol | videolar/reel_XX.mp4, _kapak.png |
| yayin-editoru | Açıklama, hashtag, saat | yayin/reel_XX.md |
| analist | İstatistik → öneri raporu | analiz/hafta-YYYY-WW.md |

## "Bu haftanın videolarını hazırla" akışı
1. fikir-ajani → 4 fikri kullanıcıya göster, onay al (değişiklik isterse düzelt).
2. Her onaylı fikir için (fikirler birbirinden bağımsız; paralel çalıştırılabilir):
   senarist → dogrulayici (RED ise senariste geri gönder, en fazla 2 tur) → video-uretici → yayin-editoru.
3. Kullanıcıya videoları, kapakları ve yayın paketlerini dosya olarak gönder.

## "İstatistikleri getirdim" akışı
analist → raporu özetle → bir sonraki fikir-ajani çalışmasında rapor kullanılır.

## Kurallar
- Maç klibi / basın fotoğrafı yok (telif). Videolar sessiz; ses Instagram'da eklenir.
- Doğrulanmamış bilgi yayına girmez.
- Video numaraları sıralı: videolar/ içindeki en büyük numara + 1.
