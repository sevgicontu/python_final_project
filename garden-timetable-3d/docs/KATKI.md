# Garden Timetable · Sıla Ezgi Çelebi’nin katkı beyanı

## Fikir ve ilk çalışan sürüm

Ders programını içinde yürünebilen bir gece bahçesine dönüştürme fikrini ben geliştirdim. Garden Timetable’ın ilk tasarımından çalışan ilk sürümüne kadar süreci ben yürüttüm. Bu beyan, ortak ders planlama projesine sunduğum Garden Timetable çalışmasını kapsıyor.

Zamanı mekânda göstermek için her dersi bir çiçek kümesiyle eşleştirdim. Dersin süresini kümenin uzunluğuna, iki ders arasındaki molayı yol üzerindeki mesafeye çevirdim. Örneğin 90 dakikalık bir ders 4,95 metre, 30 dakikalık bir mola 1,65 metre yer kaplıyor. Aynı dersin farklı günlerde tanınabilmesi için renk ve çiçek türünü ders koduyla ilişkilendirdim.

Hazırladığım ilk sürümde kullanıcı gün seçebiliyor, taş yolda yürüyebiliyor ve çiçeklere tıklayarak ders ayrıntılarını açabiliyordu. Ders yönetimi ve haftalık tablo da bu sürümde yer alıyordu. Başlangıç dosyam Garden_Timetable_Project_v1.zip olarak kaydedildi.

## İkinci sürümde geliştirdiğim tasarım

İlk sürümde her gün için ayrı bir bahçe açılıyordu. İkinci sürümde yedi günü tek yolda birleştirmeyi ve gün sınırlarını ışıklı girişlerle göstermeyi tasarladım. Hızlıca ders saatine bakmak isteyenler için yatay haftalık görünümü, ortak boş zamanların bahçede karşılık bulması için de iki tarafın onayıyla kurulan piknik alanını planladım.

İkinci sürümün Python kodunun yazılmasında, testlerin hazırlanıp çalıştırılmasında ve belgelerin düzenlenmesinde Codex desteği kullandım.

| Geliştirme | İncelenecek dosyalar | Uygulamada nasıl görülür? |
|---|---|---|
| Yedi günün tek yolda birleştirilmesi | core/week_path.py, garden/camera.py, main.py | Gün kemerinden yürüyerek geçildiğinde başlık güncellenir. |
| Çiçek görünürlüğü ve hareketli ışıklar | garden/flowers.py, garden/lights.py | Öndeki bitkiler alçalır, seçilen çiçekler parlar. Hareket azaltılınca ateşböcekleri seyrekleşir. |
| Üç hayvanın 3B modelleri ve portreleri | garden/friends.py, ui/settings.py | Kelebek, kedi ve tavşan ayarlardan seçilir. |
| Karşılıklı onaylı yerel piknik | core/picnic.py, ui/social.py, garden/friends.py | İlk onayda davet bekler. İkinci onayla örtü ve sepetli tavşan görünür. |
| Yatay haftalık görünüm | ui/week_view.py, ui/hud.py | Ders bloğu ayrıntı açar, gün başlığı bahçedeki girişe götürür. |
| Ayarlar ve kayıt geçişi | core/storage.py, garden/sound.py, ui/settings.py | Ayarlar yeniden açılışta korunur. İlk eski kayıt güncellemesinde yedek oluşur. |

## Doğrulama ve sürüm kaydı

Windows’ta ilk sürümün 37 testi ve ikinci sürümün 52 testi geçti. Örnek programla alınmış ekran görüntüleri docs/previews klasöründe bulunuyor.

Klasik tablodaki Bloom görünümü günlük dersleri aynı planlayıcı üzerinden gösterir. 3B uygulama kendi haftalık görünümünü, kayıt biçimini ve sahnesini kullanır. Her iki çalışmada da tasarım kararlarını ben yönlendirdim. Kod üretimi, hata ayıklama, testler ve belgeler için ChatGPT ve Codex desteği aldım.
