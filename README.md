# 🏆 OYT - CS2 Premium Harici (External) Yazılım

OYT, Python ve PyMem kütüphaneleri kullanılarak Counter-Strike 2 (Source 2) için özel olarak geliştirilmiş, yüksek performanslı ve tamamen dışarıdan (External) çalışan bir asistan yazılımıdır. 

Oyunun temel dosyalarına (`.dll` enjeksiyonu) müdahale etmediği için (Internal değildir), geleneksel Anti-Cheat (VAC) sistemlerine karşı çok daha güvenli bir altyapı sunar.

## ⚡ Özellikler

### 👁️ Görsel İstihbarat (ESP)
* **Dinamik Kutu (Box ESP):** Düşmanların etrafına konumlarını belirten 2D kutu çizer.
* **İskelet Sistemi (Skeleton ESP):** Düşmanların kemik yapılarını ve hareketlerini anlık yansıtır.
* **Görünürlük Kontrolü (VisCheck):** Düşman duvarın arkasındaysa farklı (kırmızı), doğrudan görüş alanındaysa farklı (yeşil) renkte vurgular.
* **Detaylı Bilgi Paneli:** Düşmanın canını, zırhını, elindeki silahı ve size olan uzaklığını (metre cinsinden) gösterir.
* **Envanter (Bomba) Okuyucu:** Düşmanın cebinde sakladığı teçhizatları (Sis, Flaş, Molotof) tespit edip ekrana yazar.
* **Ekran Dışı Uyarı Okları:** Görüş açınızda olmayan, arkanızdan veya yanlardan yaklaşan düşmanları ekran kenarında oklarla gösterir.

### 🎯 Nişan Asistanı (Aimbot & Trigger)
* **Gelişmiş Aimbot:** Yumuşatma (Smooth) ve görüş alanı (FOV) ayarları ile insansı ve yasal (Legit) vuruş hissiyatı.
* **RCS (Geri Tepme Kontrolü):** Aimbot hedefe kilitlendiğinde silahın sekmesini otomatik olarak sıfırlar (0 Sekme).
* **Manyetik Triggerbot:** Nişangah (Crosshair) düşmanın sadece birkaç piksel yakınından geçtiği o milisaniyelik anda otomatik olarak tetiği çeker.
* **Sniper Otomatik Geçiş (Auto-Switch):** AWP veya Scout ile atış yapıldığı an, milisaniyeler içinde bıçağa geçip tekrar silaha dönerek animasyon iptali yapar (Hızlı QQ).
* **Özel Nişangah (Custom Crosshair):** Sniper tüfekleri için özelleştirilebilir ekran ortası nişangahı.

### 🕵️‍♂️ Taktiksel Üstünlük (Hardcore)
* **Oyun İçi Radar Hack:** Orijinal CS2 mini haritasına müdahale eder. Haritanın neresinde olursa olsun tüm düşmanları kırmızı nokta olarak gösterir.
* **Bakış Yönü İzleri (Eye Tracers):** Düşmanların tam olarak hangi noktaya nişan aldığını (Aim koyduğunu) gösteren 3D lazer çizgileri.
* **Canlı C4 Sayacı:** Ekranda bombanın patlamasına kalan süreyi milisaniyesine kadar sayar. Düşman bombayı çözmeye başladığı an (Ninja Defuse) mavi bir yazıyla uyarır.
* **İzleyici Görüşü (Spectator List):** Siz oynarken ekranınızı izleyen (Spectate) birisi varsa sağ üstte anında ismini listeler. Raporlanmaktan kaçınmak için idealdir.
* **Yakın Tehdit Uyarısı:** Belirlediğiniz mesafenin (örn: 15 metre) içine bir düşman girerse devasa bir kırmızı uyarı paneli çıkartır.

---

## 🛠️ Kurulum ve Çalıştırma

Kullanım amacınıza göre aşağıdaki iki yöntemden birini seçebilirsiniz:

### Yöntem 1: Hazır Kurulum (Sadece Oynamak İsteyenler İçin - ÖNERİLEN)
Hiçbir kod veya programlama bilgisi gerektirmez.
1. GitHub sayfasının sağ tarafında bulunan **"Releases" (Sürümler)** kısmına tıklayın.
2. En güncel `OYT_V2_Premium.zip` dosyasını bilgisayarınıza indirin ve bir klasöre çıkartın.
3. Arşivden çıkan `OYT.exe` ve `cs2-dumper.exe` dosyalarının aynı klasörde olduğundan emin olun.
4. CS2'yi açın, ardından masaüstüne dönüp **`OYT.exe`** dosyasını Yönetici Olarak çalıştırın.

### Yöntem 2: Geliştiriciler İçin (Kaynak Kodundan Çalıştırma)
Projeyi incelemek veya geliştirmek istiyorsanız:
1. Python'un bilgisayarınızda kurulu olduğundan emin olun.
2. Gerekli kütüphaneleri kurmak için terminale şu komutu yazın:
   ```bash
   pip install -r requirements.txt