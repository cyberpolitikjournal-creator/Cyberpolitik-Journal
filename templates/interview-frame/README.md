# Yazar röportajı çerçevesi (Meet the Author)

Bütün yazar röportajlarında kullanılan genel çerçeve, 1920 × 1080.

| Dosya | Ne işe yarar |
| --- | --- |
| `png/<ad>.png` | Dolu çerçeve: duyuru ve kapak görseli |
| `png/<ad>-overlay.png` | Kamera pencereleri saydam: OBS'de ya da kurguda görüntülerin üstüne konur |
| `png/blank*.png` | İsimsiz ve başlıksız boş çerçeve |
| `template.html` | Tasarımın kendisi |
| `interviews.json` | Röportajların listesi: soran, yazar, konu |

## Yeni röportaj
`interviews.json` dosyasına bir satır ekleyin, sonra `node render.js` çalıştırın (Playwright gerekir). Uzun isim ve başlıklar kendiliğinden küçülür.

## Kamera pencereleri (OBS)
Tuval 1920 × 1080. Görüntüler çerçevenin altındaki katmanda durur; her biri 16:9 kırpılır.

| Pencere | X | Y | Genişlik | Yükseklik |
| --- | --- | --- | --- | --- |
| Sol (soran) | 200 | 170 | 744 | 419 |
| Sağ (yazar) | 976 | 170 | 744 | 419 |

Tasarımın kaynağı: Claude'daki "Cyberpolitik Journal röportaj çerçevesi" sayfası, "Röportaj 1" panosu. Yazı tipleri SIL Open Font License ile dağıtılır (`assets/LICENSE-*`).
