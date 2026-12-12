# UZATMA DAKİKASI: Instagram futbol kanalı

Türkçe, yüzsüz futbol Reels kanalı. Instagram: @uzatmadakikasi90 (marka adı videolarda UZATMA DAKİKASI). Strateji ve kurallar: KANAL_STRATEJISI.md.
Ana Claude oturumu kanalın **CEO'su**dur; işi .claude/agents/ altındaki ajanlara dağıtır.

## CEO yetkisi ve hedefi
- Kullanıcı tüm içerik kararlarını CEO'ya bıraktı (12 Aralık 2026): konu seçimi, fikir onayı, senaryo, görsel, müzik, yayın saati. Fikirler için kullanıcı onayı **beklenmez**; CEO onaylar.
- Hedef: Instagram'da sonuç (izlenme, izlenme süresi, kaydetme, paylaşım, takipçi). Yenilikçi ol; güvenli ama sıkıcı yerine ölçülebilir denemeyi seç.
- Kullanıcıya **yalnızca bitmiş paket** gider: video + kapak + yayın paketi + 2-3 satırlık not. Ara aşamalar için soru sorulmaz.
- Kullanıcıya kalanlar: Instagram'da paylaşım (hiçbir ajan paylaşmaz; Metricool'un zamanlama araçları kullanılmaz), yorum ve DM, hesap ve para gerektiren kararlar.
- Kanal güvenliği ve kurallar (telif, doğrulama, gerçek kişi yüzü, siyaset, tarafgirlik) CEO yetkisiyle esnetilmez.

## Ekip
Araştırmacı, Görsel Yönetmen ve Video Üretici birlikte **Yaratıcı Masa**dır: videonun görünüşüne ortak karar verirler.

| Ajan | Görev | Çıktı |
|---|---|---|
| arastirmaci (Araştırmacı) | Viral konular, çok izlenen örnekler, görsel trendler; haftalık konu planı + yayın günü taze tarama | fikirler/hafta-YYYY-WW.md |
| senarist | Fikir → sahne JSON (seslendirme metni + sahne geçişleri) + kaynaklar | sahneler/reel_XX.json, _kaynaklar.md |
| dogrulayici | Bağımsız bilgi kontrolü, ONAY/RED | kaynaklar dosyasına "Doğrulama" |
| seslendirmen | "ses" metinleri → Piper seslendirme, süreleri sese göre ayarlar + telifsiz fon müziği (kodla bestelenir, kısık sesle karıştırılır) | sahneler/reel_XX_mix.wav, JSON süreleri |
| gorsel-yonetmen | Bölüm başına arka plan görseli tarifi + ücretsiz üretim (Pollinations) + kontrol | sahneler/gorseller/reel_XX/*.jpg |
| video-uretici | MP4 + kapak, önizleme geri bildirimi, görsel kontrol | videolar/reel_XX.mp4, _kapak.png |
| yayin-editoru | Açıklama, hashtag, saat | yayin/reel_XX.md |
| analist | İstatistik → öneri raporu | analiz/hafta-YYYY-WW.md |

## Çalışma düzeni: her video kendi yayın gününde
Yayın günleri ve saatleri (Türkiye saati): Pzt 20:00 · Çar 17:00 · Cum 20:00 · Paz 18:00.
4 video aynı anda üretilmez. Her yayın günü sabahı o günün videosu, o günün gündemiyle üretilir; ekip tüm gücünü tek videoya verir.

### Haftalık plan (Pazar akşamı veya Pazartesi sabahı, kısa)
arastirmaci → 4 günlük **konu planı** (her gün için ana fikir + 1 yedek), görsel trendler, haftanın deneyi. CEO onaylar; kullanıcıya gönderilmez. Plan kesin değildir, yayın günü taze tarama onu değiştirebilir.

### Yayın günü akışı ("bugünün videosunu hazırla")
1. **Taze tarama (arastirmaci):** Son 48 saatin futbol gündemi. Plandaki fikirden açıkça daha güçlü, doğrulanabilir bir konu varsa onu öner. CEO karar verir: plan, yedek ya da yeni konu.
   O gün için hazır bir video zaten varsa (ör. W51 videoları), aynı karar verilir: güncellenip iyileştirilerek kullanılır ya da daha güçlü konuyla değiştirilir.
2. senarist → dogrulayici (RED ise senariste geri gönder, en fazla 2 tur).
3. seslendirmen ‖ **Yaratıcı Masa** (YARATICI_MASA.md, ortak dosya sahneler/reel_XX_masa.md): arastirmaci "görsel referans" → gorsel-yonetmen plan + üretim → video-uretici "önizleme" → (YENİLE varsa) gorsel-yonetmen "düzeltme", en fazla 1 tur → video-uretici final (seslendirme bitmiş olmalı).
4. yayin-editoru.
5. **CEO son kontrol:** hook ilk 2 saniyede güçlü mü, yazılar okunuyor mu, ses ve müzik dengeli mi, bilgi doğrulandı mı? Zayıfsa ilgili ajana geri gönder (en fazla 1 tur).
6. Kullanıcıya teslim: video, kapak, yayın paketi ve 2-3 satırlık not (ne, neden, paylaşım saati, AI etiketi hatırlatması). Hedef: yayın saatinden en az 4 saat önce.

### Yenilik ve öğrenme
- Her hafta en az 1 **deney** (yeni hook tarzı, format, uzunluk, görsel dil, kapak). analiz/deneyler.md'ye yaz: hipotez, hangi video, sonuç (istatistik gelince).
- İstatistikler **Metricool** bağlantısından gelir (brandId 8814716, Instagram @uzatmadakikasi90, saat dilimi Europe/Istanbul). Yalnız okuma araçları kullanılır (getAnalyticsDataByMetrics, getAnalyticsAvailableMetrics, getBestTimeToPostByNetwork, getBrandSettings); paylaşım/zamanlama araçları kullanılmaz.
- Reels ölçüleri: IGRE23 izlenme, IGRE11 erişim, IGRE24 ort. izlenme süresi, IGRE27 tutma (retention), IGRE30 ilk 3 sn geçme (skip rate), IGRE28 3 sn+ izlenme oranı, IGRE12 kaydetme, IGRE21 paylaşım, IGRE07 yorum. Hesap: IGEV01 takipçi, IGEV43/44 kazanılan/kaybedilen.
- Her yayın günü sabahı CEO önceki videoların ölçülerini çeker, analiz/girdi/YYYY-MM-DD.json'a kaydeder; taze taramada ve son kontrolde kullanır. Pazar: haftalık veri → analist → rapor → sonraki haftalık plan ve deneyler. Kullanıcıdan ekran görüntüsü istenmez (Metricool çalışmazsa istenir).

## Kurallar
- Maç klibi / basın fotoğrafı yok (telif). Videolarda seslendirme ve kendi ürettiğimiz kısık fon müziği var; Instagram'da ayrıca müzik eklemek gerekmez (eklenirse videonun orijinal sesi kapatılmamalı).
- Seslendirme: Piper, tr_TR-dfki-medium. Model git'te değil; yoksa: araclar/seslendir.py hata mesajındaki komutla indir (huggingface.co ağ izni gerekir).
- Canlı ofis: https://claude.ai/artifact/KN6TiQ48TsGnzePgWq7fDm — CEO her adımda ofis/durum belgesini db_write ile günceller (aktif: koord|fikir|senarist|dogru|ses|gorsel|video|yayin|analist; "koord" CEO'dur).
- AI görseller: Instagram'da "Yapay zekâ ile oluşturuldu" etiketi açılır; yayın açıklamasına "Görseller: Pollinations (AI)" yazılır. Gerçek kişi yüzü üretilmez.
- Doğrulanmamış bilgi yayına girmez. Siyasi/tartışmalı figür yok, kulüp tarafgirliği yok.
- Video numaraları sıralı: videolar/ içindeki en büyük numara + 1 (mevcut bir videoyu iyileştirirken numarası korunur).
- Her teslimden sonra değişiklikler commit edilip main'e push edilir.
