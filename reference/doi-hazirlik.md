# DOI hazırlığı (Aralık 2026)

**Durum:** Derginin DOI ön eki yok. Sitede incelenen makale sayfalarında dergiye ait DOI bulunmadı. Ön ek alınmadan hiçbir DOI yayımlanmaz.

## Ön ek nasıl alınır?
Üye, dergi değil yayıncı kuruluştur: İnsan Hakları Eğitimi Derneği.
1. **Doğrudan Crossref üyeliği.** Yıllık yayın geliri ya da gideri (hangisi yüksekse) 1.000 ABD doları ve altındaysa yıllık 200 dolar. Makale kaydı ayrıca ödenir: 1 dolar, Ocak 2027'den itibaren 0,95 dolar. 2027'de, 2024 ve öncesinde yayımlananların kaydı ücretsizdir.
2. **Sponsor kuruluş üzerinden üyelik.** Yıllık ücreti sponsor öder, sponsorun kendi ücreti olabilir. Türkiye'deki güncel liste Crossref sitesinden doğrulanmalı.

Kaynaklar: crossref.org/fees; crossref.org/membership/about-sponsors; "Fee update: lowering and removing DOI registration fees in January 2027" (Crossref blogu).

## Son ek kuralı
Crossref son eke dergi adı, yıl, sayı ya da sayfa yazılmamasını önerir. Bu nedenle 7 karakterlik rastgele kodlar kullanılır (karışan 0, 1, i, l, o yok). Verilen kod bir daha değiştirilmez.

| 22. sayı makalesi | Yazar | Son ek |
| --- | --- | --- |
| Space Integration Theory | Nezir Akyeşilmen | `9r3j8jk` |
| The Transformation of Nuclear Deterrence… | Dilnaz Saipedinova | `gzsx4tw` |
| Siber Güvenliğin Teorik ve Kavramsal Çerçevesi | İdris Erdinç Demirci | `fg4qgj4` |
| John Locke ve Dijital Çağda Direnme Hakkı | Sedanur Şaşkan | `xmbkyjt` |
| Türkiye'de E-Ticaretin Pazaryeri Ağırlıklı Yapısı | Fatih Mangir | `226xvdc` |
| Editoryal | belirlenecek | `es7j3k4` |

DOI biçimi: `https://doi.org/<ön ek>/<son ek>`

## Ön ek gelince
1. `CLAUDE.md` içindeki "DOI ön eki" satırı doldurulur.
2. OJS'de DOI eklentisi açılır, ön ek girilir, her makaleye yukarıdaki son ek tek tek yazılır.
3. Makalelerin ilk sayfasına, atıf satırına ve alt bilgisine DOI eklenir; PDF'ler yenilenir.
4. Sayı yayımlanınca kayıt OJS'nin Crossref eklentisiyle gönderilir, her DOI bağlantısı açılarak denenir.
5. 22. sayı bitince eski sayılar kaydedilir.
