# Peter Jackson’s King Kong — Türkçe yama

[King Kong Recompiled v2.1.5](https://github.com/TekRantGaming/king-kong-recompiled/tree/v2.1.5) için Windows Türkçe yaması. Hazırlayan [blacktigeriso](https://github.com/blacktigeriso).

Başlatıcı, duraklatma ve ayarlar menülerini, oyun içi metinleri, tuş yönergelerini ve yerel ara sahne altyazılarını kapsar. Oyun içi Türkçe metin eşleştirmeleri ve arşiv kayıtları doğrulandı. Her sahne baştan sona oynanarak test edilmedi. İsteğe bağlı PS2 videolarının tüm konuşmaları için Türkçe altyazı doğrulanmadı.

## Gerekenler

- Windows, Python 3.9 veya üstü ve Git
- Recompiled v2.1.5 kaynak kodu
- Oyunun kendi Xbox 360 disk kopyasından elde edilmiş ISO ve portun [derleme gereksinimleri](https://github.com/TekRantGaming/king-kong-recompiled/tree/v2.1.5)
- Derleme için yaklaşık 15 GB boş alan, Visual Studio C++/Clang Build Tools, CMake ve Ninja. Portun kurucusu eksik araçları yüklemeyi önerebilir.

Bu depo oyun dosyalarını veya ISO içermez. Hazır bir Recompiled EXE üzerine yalnızca sözlük kopyalamak tüm çeviriyi etkinleştirmez. Türkçe kodun derlenmesi gerekir.

## Kurulum

1. Bu depoda **Code → Download ZIP** seçip ZIP'i çıkarın. Git kullanıyorsanız depoyu klonlayabilirsiniz.
2. PowerShell açıp resmi kaynağı indirin.

   ~~~powershell
   git clone --branch v2.1.5 --depth 1 https://github.com/TekRantGaming/king-kong-recompiled.git
   ~~~

3. Yama klasöründe PowerShell açın. Aşağıdaki yolları kendi klasörlerinize göre değiştirin.

   ~~~powershell
   py -3 .\Kurulum.py --source "C:\KingKong\king-kong-recompiled"
   ~~~

4. Kaynak klasöründe resmi kurucuyu çalıştırın. Kendi ISO dosyanızı seçin. Daha önce derleme yaptıysanız yeni bir çıktı klasörü kullanın.

   ~~~powershell
   cd "C:\KingKong\king-kong-recompiled"
   powershell -ExecutionPolicy Bypass -File .\Build-KingKong.ps1 -Iso "C:\KingKong\KingKong.iso" -OutDir "C:\KingKong\TurkceOyun" -NoLaunch -NoShortcut
   ~~~

5. Oyun kapalıyken yama klasörüne dönün ve arşiv yamasını uygulayın.

   ~~~powershell
   py -3 .\Kurulum.py --game "C:\KingKong\TurkceOyun"
   ~~~

6. TurkceOyun\king_kong.exe dosyasını açın. Ayarlarda altyazıları etkinleştirin.

## Kontrol ve geri alma

~~~powershell
py -3 .\Kurulum.py --game "C:\KingKong\TurkceOyun" --check
py -3 .\Kurulum.py --game "C:\KingKong\TurkceOyun" --restore
py -3 .\Kurulum.py --source "C:\KingKong\king-kong-recompiled" --restore
~~~

Arşivdeki 54 kaydın boyutu ve SHA-256 değerleri doğrulanır. Uyuşmayan veya kısmen yamalanmış arşivlerde işlem durur. Kurulum, oyun klasöründe .king-kong-tr-backup içine değişen kayıtların yedeğini koyar. Geri almadan önce oyunu kapatın. Geri alma derlenmiş EXE'yi değiştirmez. Tamamen İngilizceye dönmek için temiz kaynaktan yeniden derleyin veya temiz oyun kurulumunuzu kullanın. Yedek klasörünü geri alma tamamlanana kadar silmeyin.

## Sorun giderme

- Kaynak yaması eşleşmiyorsa temiz v2.1.5 kaynağını kullanın. Yama farklı port sürümlerini desteklemez.
- Arşiv uyuşmuyorsa başka bir sürüm veya önceden değiştirilmiş dosya kullanılıyor olabilir. Kurucu dosyayı değiştirmez.
- Menüler İngilizceyse turkish-ui.tsv dosyasının king_kong.exe yanında bulunduğunu ve yamalı kaynaktan derlediğinizi kontrol edin.
- Bölüm seçimi ve Yeni Oyun farklı sahne yolları kullanabilir. PS2 video seçeneği ve altyazı ayarını kontrol edin.
- Hata bildirirken sürümü, hata mesajını ve ilgili sahnenin adını paylaşın.

## Kaynak ve lisans

Kaynak değişiklikleri GPL-3.0 lisansı altında sunulur. Bkz. [LICENSE](LICENSE). Portun asıl geliştiricileri [TekRantGaming ve katkıda bulunanlardır](https://github.com/TekRantGaming/king-kong-recompiled). Oyun ve marka hakları sahiplerine aittir. Bu çalışma bağımsız bir çeviri yamasıdır.
