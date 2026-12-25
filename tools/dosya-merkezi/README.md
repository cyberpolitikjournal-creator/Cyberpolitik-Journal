# Dosya merkezi

Editörün claude.ai'deki özel dosya sayfası: https://claude.ai/artifact/2EdW9mtgxN5WJwFpqJhH7W
(slug `0a004d9e-9e41-4160-9e27-b30c044502c9`)

Yeni dosya eklemek ya da güncellemek için:
1. Dosya depoya kaydedilir ve commit edilir (sayfadaki tarih son commit tarihidir).
2. Yeni dosyaysa `dosyalar.json` listesine bir satır eklenir; yeni sayı yayımlanınca `sayilar.json` güncellenir.
3. `python3 tools/dosya-merkezi/uret.py <çıktı klasörü> <cyberpolitics-conference klasörü>` çalıştırılır (LibreOffice, poppler, Lato ve EB Garamond yazı tipleri gerekir).
4. pdfjs-dist 3.11.174 paketindeki `build/pdf.min.js` ve `build/pdf.worker.min.js` sayfada zaten duruyor. `index.html` ve değişen `f/` dosyaları aynı slug'a gönderilir. Yeni sayfa açılmaz.
