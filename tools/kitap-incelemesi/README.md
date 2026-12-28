# Kitap incelemesi dizgisi

Her inceleme `manuscripts/04-production/` altında kendi klasöründedir: `bilgi.json` (kitap, inceleyen, DOI, ilk sayfa) ve `metin.md`.

```
python3 tools/kitap-incelemesi/uret.py <inceleme klasörü> [--kapak <kapak.jpg>] [--cikti <klasör>]
```

- **Sıra:** kitabın adı, kitap bilgileri, inceleyen(ler), metin. İki ya da daha çok inceleyen `inceleyenler` listesine eklenir.
- **Başlık:** elle satıra bölünmez; satır dolunca kendiliğinden alta geçer (editör kararı).
- **Kapak:** sayı içindeki sürüm kapaksızdır. OJS'ye tek tek yüklenecek sürüm `--kapak` ile üretilir; görsel kitap bilgilerinin soluna gelir (JPG/PNG, en az 800 piksel genişlik).
- **Sayfa:** `ilk_sayfa` yazılınca numaralar ve atıf satırındaki aralık kendiliğinden dolar; boşken `[ ]` kalır.
- **Sayıyı yeniden birleştirmek:** `tools/sayi_birlestir.py`. İçindekiler `design/covers/vol11-no22-final/issue22-front.html` dosyasındadır.
- **Word şablonu:** `templates/CPJ_Book_Review_Template_2026.docx`, kaynağı `sablon/` klasöründe.
- Gerekenler: pandoc, LibreOffice, poppler, Lato ve EB Garamond yazı tipleri.
- **Yorum ve makale:** aynı araçla dizilir; `bilgi.json` içinde `"tur": "yorum"` ya da `"makale"`, `baslik`, `atif_baslik`, `ozet`, `anahtar` (ikinci dil için `ozet2`, `anahtar2`; tablo sütunları için `tablo_sutun`) bulunur.
