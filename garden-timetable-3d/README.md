# Garden Timetable · Gece bahçesi

Haftanın yedi gününü aynı taş yolda yürüyerek keşfedin. Her ders bir çiçek kümesiyle gösterilir. Ders uzadıkça küme uzar, mola uzadıkça iki küme arasındaki yol uzar. Uygulamanın arayüzü özgün sürümdeki gibi İngilizcedir.

## Çalıştırma

Depo kökünden `cd garden-timetable-3d` ile bu klasöre geçin. Aşağıdaki komutlar bu klasörde çalışır. [Klasik tablo ve Bloom](../README.md) için depo kökündeki `gui.py` kullanılır.

![Pazartesi günü bahçenin girişi](docs/previews/monday.png)

### Kaynak deposundan kurulum

Depoyu yazılabilir bir klasöre klonlayın. Terminalde `main.py` ile aynı klasöre geçin. Python 3.13, grafik oturumu ve OpenGL destekli bir ekran sürücüsü gerekir. İlk kurulumda pip paketleri için internet bağlantısı gerekir. Uygulama çalışırken internet kullanmaz.

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

macOS

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Aşağıdaki komutlarda etkin Python ortamı kullanılır. Windows'ta etkinleştirme yapmadıysanız `python` yerine `.\.venv\Scripts\python.exe` yazın.

| Komut | İşlev |
|---|---|
| `python main.py` | Bilgisayarın yerel takvimindeki günün girişinde başlar. |
| `python main.py --monday` | Aynı kayıtlarla pazartesi girişine gider. |
| `python main.py --week` | Yatay haftalık programı açar. |
| `python main.py --quality Low` | Açılışta çizim yoğunluğunu azaltır. |
| `python main.py --store data/deneme.json` | Ayrı bir kayıt kullanır. Dosya yoksa 10 örnek ders oluşturur. |

## Kontroller

| Girdi | Sonuç |
|---|---|
| W / S veya yukarı / aşağı | İleri veya geri yürü |
| Fare tekerleği | Yolda bir adım ilerle veya geri dön |
| Sağ tuşla sürükleme | Bakış açısını değiştir |
| Çiçeklere sol tıklama | Kümeyi aydınlat ve ders ayrıntılarını aç |
| Sol / sağ ok veya günün yanındaki düğmeler | Önceki veya sonraki günün girişine git |
| Weekly timetable | Haftanın tamamını görüntüle |
| Esc | Açık paneli kapat. Program görünümündeysen bahçeye dön. |

**Weekly garden** ekranında saatler soldan sağa ilerler. Bugünün şeridi mor tonuyla ve TODAY yazısıyla işaretlidir. Güne tıklamak o günün girişine gider. Garden son konuma döner. Bloklar başlangıç ve bitiş dakikalarıyla hizalanır. Çakışmalar alt şeritleri paylaşır. Kısa derslerde yalnızca kod veya renk şeridi görülebilir. Blok ya da **Agenda** listesindeki satır tam bilgiyi açar.

**Courses** bölümünde günü seçin. Yeni kayıt için **New course**, düzenlemek için mevcut satırı kullanın. Saat biçimi HH:MM, renk biçimi #RRGGBB. 24:00 yalnızca bitiş olabilir. **Save course** çakışma olduğunda uyarır. **Save anyway** ile ikinci kez onaylarsanız her iki ders de kalır. **Delete** ve **Confirm** silme işlemini tamamlar. Aynı kodu taşıyan dersler aynı renk ve çiçek türünü paylaşır.

## Haftalık yolun mantığı

`core/time_mapping.py` özgün günlük dönüşümü, `core/week_path.py` haftalık başlangıç noktalarını hesaplar. Grafik kütüphaneleri bu iki modüle dahil değildir.

```text
mesafe = günün_girişi + 3,8 + (dakika - ilk_dersin_başlangıcı) × 0,055
```

90 dakika 4,95 metreye, 30 dakikalık mola 1,65 metreye karşılık gelir. NumPy yay uzunluğu tablosu kıvrımlı yolun merkezindeki mesafeyi korur. Aynı anda süren derslere önce karşı taraf, gerekirse ek bir şerit verilir. Günün son kümesinden sonraki 6,5 metre piknik açıklığı ve geçişe ayrılır. Ders olmayan günün 15 metrelik kır çiçekli bölümü ve aynı çıkış mesafesi vardır.

Yürürken kameranın mesafesi, sıralı girişlerde ikili aramayla gün numarasına çevrilir. Işıklı kemerler ve gün levhaları geçişi belirtir. Gün değişiminde dünya yeniden kurulmaz. Yürüyüş pazar sonunda durur. Gün okları pazar ile pazartesi arasında da atlar.

## Pikniği deneme

**Picnic** tek bilgisayarda iki rolü canlandıran yerel bir demodur. Mira kurmaca bir profildir. Yalnızca örnekte paylaşılmış müsait zaman aralıkları tanımlıdır. Başka birinin özel dersleri okunmaz. Mesaj gönderilmez.

1. **Picnic** ekranında gün oklarıyla ortak bir boşluk bulun. Gösterilen zamanlar, paylaşılan aralıklarda derslerinizle çakışmayan 30 dakikalık dilimlerdir.
2. Saate tıklayın. Bu işlem daveti oluşturur ve gönderenin onayını kaydeder. Bekleme aşamasında piknik kurulmaz.
3. **Switch to Mira** ile diğer role geçin. **Accept** ikinci onayı verir. **Decline** daveti kaldırır. Aynı rol kendi davetini kabul edemez.
4. **Visit the picnic** sizi o günün çıkışındaki örtüye, sepete ve pembe elbiseli tavşana götürür. Haftalık tablonun altındaki buluşma düğmesi de buraya gider.
5. **Cancel picnic** ile buluşmayı kaldırabilirsiniz. Yeni ders buluşmayla çakışırsa davet iptal edilir.

Aynı anda tek davet saklanır. Program haftalık tekrarlanan bir şablondur. Belirli bir tarihe bağlı bildirim ve gerçek kullanıcı doğrulaması yoktur. **Settings** içinde tavşanı refakatçi olarak seçmek yalnızca yol kenarında bir karakter gösterir. Piknik örtüsü ve sepet için iki onay gerekir.

### Farklı cihazlar için tasarım

İleride kimlik doğrulamalı bir Python hizmeti kullanılabilir. Her kişi hangi uygunluk aralıklarını paylaşacağını belirler. Hizmet yalnızca izin verilen kesişimi döndürür. Davet kaydında iki hesap kimliği, kesin UTC başlangıç ve bitişi, sürüm ve her iki onayın zamanları bulunur. Gönderenin onayı oluşturma sırasında yazılır. Diğer onay yalnızca alıcının oturumundan alınır. Sunucu güncel uygunluğu ve davet sürümünü aynı veritabanı işlemi içinde kontrol eder. İki onay oluştuğunda istemciler durumu yeniler. İzin iptali ve zaman çakışması durumunda buluşma geçersizleşir. Bu hizmet bu sürüme dahil değildir.

## Kişiselleştirme

**Settings** içinde değer düğmesine tıklayarak seçenekler arasında geçin. **Save settings** ile kaydedin. **Cancel** kaydetmeden kapatır.

- Graphics quality bitki ve parçacık yoğunluğunu, Night palette ormanı ve sisi değiştirir. Moonlight, Twilight ve Jade derslerin kayıtlı renklerine dokunmaz.
- Flower brightness çiçek başlarının parlaklığını değiştirir. Night sounds için kapalı veya üç ses düzeyi vardır. Rüzgâr ve gece sesleri Python ile üretilen döngüden gelir.
- Garden companion kelebek, kedi, tavşan veya None olabilir. Kelebek kamera yakınında gezinir. Kedi ve tavşan her bölümün ilk metrelerinde dinlenir.
- Reduced motion çiçek ve refakatçi hareketini durdurur. Ateşböceklerinin sayısını, hızını ve hareket mesafesini azaltır. Larger text başlığı, yürüyüş ipuçlarını, program yazılarını ve ders kartını büyütür.

## Veri ve mimari

İlk açılışta `core/sample.py` içindeki 10 örnek dersle `data/timetable.json` oluşturulur. Sonraki açılışlar bu yerel kaydı kullanır. Klasik tablo ile Bloom aynı JSON listesini paylaşır. 3B uygulama ise dakika, renk, tür ve gün numarası içeren ayrı bir kayıt biçimi kullanır. İki biçim arasında otomatik aktarım yoktur.

| Kayıt | Neden seçildi? |
|---|---|
| JSON | Mevcut dersler ve ayarlar tek kullanıcılı, küçük ve kolay taşınan bir belgedir. Geçici dosyaya yazılıp tamamlandıktan sonra asıl dosyanın yerini alır. |
| SQLite | Davet için tek etkin kayıt, işlemsel güncelleme ve farklı iki onaylayan kısıtı kullanılabilir. Python'un standart sqlite3 modülü yeterlidir. |

Sürüm 1 dosyası açıldığında yeni tercihler varsayılan değerlerini alır. İlk ders veya ayar kaydından önce özgün dosya bir defa `timetable.json.v1.bak` olarak korunur. Yeni kayıt sürüm 2 olur. Geri dönmek için uygulamayı kapatın, güncel dosyayı ayrıca saklayın ve yedeğin bir kopyasını `timetable.json` adıyla geri koyun. Davetler ayrı `timetable.json.picnic.sqlite3` dosyasındadır. İki dosyayı birlikte taşıyın. Kendi programınızı ve davetlerinizi içeren dosyaları özel tutun.

`main.py` tek Ursina döngüsünü yönetir. Panda3D aynı sahnede toplu üçgen ve nokta geometrilerini çizer. `garden/flowers.py` türlere özgü taç yaprakları, çanlar ve polenleri üretir. `garden/lights.py` ateşböceklerini iki dinamik nokta dizisiyle çizer. `garden/friends.py` karakterlerin 3B yüzeylerini ve aksesuarlarını oluşturur. Portreler aynı modellerin arayüz kamerası altındaki kopyalarıdır. `ui/` panelleri, `core/` grafik katmanından bağımsız hesap ve depolama kodunu içerir.

Başlıklar için Lora, gövde ve düğmeler için Lato, zamanlar için IBM Plex Mono kullanılır. Google Fonts üzerinden alınan dosyalar ve SIL Open Font License metinleri `assets/fonts/` içindedir. Eksik yazı tiplerinde Ursina'nın dahili fontları devreye girer.

## Doğrulama ve sınırlar

```sh
python -m pytest -q
python main.py --preview-dir kontrol
python main.py --snapshot-dir kayit_kontrol
```

İlk grafik komutu geçici örnek kayıtla seçim, Esc, yürüme, gün geçişi, davet, ders düzenleme, kayıt ve üç pencere boyutunu dener. İkinci komut mevcut programın geçici kopyasıyla açılışı ve haftalık görünümü yakalar. İkisi de gerçek pencere açar ve deneme sonunda kapanır. Ekran görüntüleri kişisel ders bilgisi içerebilir.

Windows 64 bit ve Python 3.13 ile doğrulandı. macOS bu sürümde denenmedi. Yatay pencere önerilir. 740 × 640 altındaki boyutlarda bazı düğmeler sıkışabilir. Açılışta, ders değişikliğinde ve grafik kalitesi değiştiğinde geometri hazırlanırken pencere kısa süre yanıt vermeyebilir. Yoğun programlarda Low seçilebilir. Çok sayıda üst üste binen derste arkadaki kümeleri seçmek zorlaşabilir. Agenda tüm dersleri ayrı satırlarda gösterir. Aynı kayıt dosyasını eş zamanlı iki uygulamada düzenlemeyin.

## Görseller ve proje kayıtları

Örnek programla çekilmiş [haftalık tablo](docs/previews/weekly-compact.png), [dar pencere](docs/previews/weekly-narrow.png), [ayarlar](docs/previews/settings.png) ve [onaylanmış piknik](docs/previews/picnic.png) görüntülerini inceleyebilirsiniz.

[Tasarım ve katkı kaydı](docs/KATKI.md) · [Test sonuçları](docs/test_report.md)
