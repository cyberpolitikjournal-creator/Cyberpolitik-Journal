# DOI düzeni

**Durum (Aralık 2026):** Dernek Crossref üyesi, ön ek **10.68055**. Crossref'te 25 Aralık 2026 itibarıyla 9 kayıt var: `cpj.20261121.1`–`.8` ve `cpj.20271122.2`. Kullanıcı adı ve şifre bu depoya ya da sohbete yazılmaz; yüklemeyi editör doi.crossref.org ekranından yapar.

## Kodlama (editör kararı)
`10.68055/cpj.YYYYCCSS.N`
- `YYYY` yıl, `CC` cilt (iki hane), `SS` sayı (iki hane), `N` makalenin sayı içindeki sırası
- Örnek: `10.68055/cpj.20261122.2` = 2026, cilt 11, sayı 22, 2. makale
- Tek haneli cilt ve sayılar için öneri: başa sıfır (cilt 1, sayı 1, 1. makale: `cpj.20160101.1`). Editör onayı bekliyor.
- Crossref son ekte tarih ve sayı bilgisi önermez, ama yasaklamaz. Verilen DOI, bilgi sonradan değişse de değiştirilmez.

## 22. sayı
| Sıra | Makale | Yazar | DOI |
| --- | --- | --- | --- |
| 1 | Space Integration Theory | Nezir Akyeşilmen | `10.68055/cpj.20261122.1` |
| 2 | The Transformation of Nuclear Deterrence… | Dilnaz Saipedinova | `10.68055/cpj.20261122.2` (önceden alınmıştı) |
| 3 | Siber Güvenliğin Teorik ve Kavramsal Çerçevesi | İdris Erdinç Demirci | `10.68055/cpj.20261122.3` |
| 4 | John Locke ve Dijital Çağda Direnme Hakkı | Sedanur Şaşkan | `10.68055/cpj.20261122.4` |
| 5 | Türkiye'de E-Ticaretin Pazaryeri Ağırlıklı Yapısı | Fatih Mangir | `10.68055/cpj.20261122.5` |

Saipedinova makalesinin **kayıtlı** DOI'si `10.68055/cpj.20271122.2`. Kayıtlı DOI silinemez. Editör kararı: 2026 kodlu olan kullanılacak. `cpj.20261122.2` kaydedildikten sonra Crossref desteğinden 2027 kodlu DOI'nin buna yönlendirilmesi (alias) istenir.

## 21. sayı: düzeltme dosyası
`issues/vol11-no21/CPJ_11-21_Crossref_kayit.xml` (yüklenmedi; editör yükleyecek)
- 2–8 arası kayıtlar derginin ana sayfasına gidiyordu, artık kendi makale sayfalarına gider.
- 1. kayıtta cilt ve sayı ters girilmişti (21/11), diğerlerinde cilt, sayı ve sayfa yoktu.
- 3 ve 8'in ORCID'leri PDF'ten eklendi.
- Necati Yıldız'ın makalesine DOI alınmamıştı. Kayıtlı numaralar kaymasın diye `cpj.20261121.9` verildi.
- Sitedeki İngilizce başlıkta "PAGEMAN ATTACK" yazım hatası var ("PAGER ATTACK" olmalı); kayda yalnızca Türkçe başlık kondu.

Yeni dosya üretmek için: `python3 tools/doi/crossref_xml.py <sayi.json> <cikti.xml>`

## Kayıt adımları
1. DOI makalenin ilk sayfasına, atıf satırına ve alt bilgisine eklenir; makale siteye konur.
2. Sayının `crossref.json` dosyasından XML üretilir ve Crossref şemasıyla sınanır.
3. Editör doi.crossref.org'a girip dosyayı yükler; sonuç e-postayla gelir.
4. Her DOI bağlantısı ve herkese açık Crossref kaydı denetlenir.
5. Eski sayılar: Ocak 2027'den itibaren 2024 ve öncesinde yayımlananların kaydı ücretsiz, yeni makaleler 0,95 dolar. 17. ve 18. sayılar için önce sitede makale sayfaları açılmalı.
