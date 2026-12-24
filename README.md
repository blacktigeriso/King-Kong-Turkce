# Peter Jackson’s King Kong — Türkçe yama

[King Kong Recompiled v2.1.5](https://github.com/TekRantGaming/king-kong-recompiled/releases/tag/v2.1.5) Windows sürümü için Türkçe yama. Hazırlayan [blacktigeriso](https://github.com/blacktigeriso).

## Kolay kurulum

1. [Son sürümden KingKongTurkceKurulum.exe dosyasını indirin](https://github.com/blacktigeriso/King-Kong-Turkce/releases/latest).
2. Oyunu kapatın. Kurucuyu açın ve **Gözat** ile king_kong.exe bulunan klasörü seçin.
3. **Yamayı kur** düğmesine basın. İşlem tamamlanınca oyunu açıp altyazıları etkinleştirin.
4. Geri dönmek için kurucuyu açıp aynı klasörü seçin ve **Geri al** düğmesine basın.

Python, Git ve kaynak kod derlemesi gerekmez. Kurucu orijinal EXE ve değişen arşiv kayıtlarını yedekler. Yedek klasörlerini geri alma tamamlanana kadar silmeyin. Geri almadan sonra tekrar kurmak isterseniz korunan iki yedek klasörünü başka bir yere taşıyın.

## Uyumluluk

- Resmî Windows x64 v2.1.5 paketindeki temiz king_kong.exe desteklenir. SHA-256 değeri 3402830d2a81b125a935fd4829b4fc851cf25371f636dcf009b40f3034b1e28b olmalıdır.
- Oyun arşivi de doğrulanır. Farklı sürüm veya değiştirilmiş dosya varsa kurucu işlemi durdurur.
- Yama başlatıcı ve ayar menülerini, oyun içi metinleri, tuş yönergelerini ve yerel ara sahne altyazılarını kapsar. Her sahne baştan sona oynanarak doğrulanmadı. İsteğe bağlı PS2 videolarının tüm konuşmaları için Türkçe altyazı doğrulanmadı.
- Kurucu imzasızdır. Windows ilk çalıştırmada yayıncı uyarısı gösterebilir. Dosyayı yalnızca bu deponun sürümler sayfasından indirin.

Kurulum ve geri alma, resmî EXE ve gerçek arşiv kayıtlarıyla oluşturulan test ortamında doğrulandı. Oyunun kendisi bu kurucu ile baştan sona oynanarak test edilmedi.

## Kaynak ve geliştiriciler

Kurucu kaynakları KolayKurulum.py ve Kurulum.py dosyalarındadır. patches klasörü fark dosyalarını ve Türkçe arayüz sözlüğünü içerir. Kurucuyu yeniden oluşturmak için Python 3 ile Build-Installer.ps1 çalıştırılabilir.

Kaynak yaması ayrıca patches/king-kong-v2.1.5.patch içindedir. Geliştirme için resmi v2.1.5 kaynağına Kurulum.py --source KAYNAK_KLASORU ile uygulanabilir. Kaynağı derledikten sonra farklı EXE oluşacağından kolay kurucu o EXE’yi desteklemez.

Oyun dosyaları ve ISO bu depoda bulunmaz. Kaynak değişiklikleri GPL-3.0 lisansı altındadır. Bkz. [LICENSE](LICENSE). Portun geliştiricileri [TekRantGaming ve katkıda bulunanlardır](https://github.com/TekRantGaming/king-kong-recompiled). Oyun ve marka hakları sahiplerine aittir.
