# Doğrulama kaydı

Kaynaklar bu depoya aktarılırken özgün sürümde 37 test, güncel sürümde
52 test geçti. Windows ve CPython 3.13 üzerinde pytest çalıştırıldı.
Kütüphaneler daha önce kurulmuş Windows/lib dizininden PYTHONPATH ile yüklendi.

Testler günlük ve haftalık yerleşimi, zaman-mesafe oranını, gün sınırlarını,
açılış günü seçimini, çakışma şeritlerini, ders işlemlerini, ayar kaydını,
JSON uyumluluğunu, yedeklemeyi, davet onaylarını, font ve sesi kapsar.

Ortak depoya hazırlanan kopyada 52 test yeniden geçti. `python main.py --preview-dir kontrol` komutu geçici örnek verilerle gerçek Ursina/Panda3D penceresinde tamamlandı. Ders seçimi, gün geçişi, davet gönderimi, ikinci onay, ders ekleme, çakışma, düzenleme, silme, tercihlerin kaydı ve haftalık görünüm denendi. Haftalık görünüm 2880 × 1624, 1040 × 720 ve 740 × 640 boyutlarında kontrol edildi.

Doğrulama Windows üzerinde yapıldı. macOS doğrulaması bekliyor. Piknik iki yerel rolle çalışır. Cihazlar arası davetler ileride değerlendirilecek bir tasarımdır.
