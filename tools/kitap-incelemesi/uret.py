"""Kitap incelemesini dergi düzeninde dizer: bilgi.json + metin.md -> Word ve PDF.
Kullanım: python3 uret.py <inceleme klasörü> [--kapak kapak.jpg] [--cikti <klasör>]

Yorum ve makale: bilgi.json içinde "tur": "yorum" ya da "makale" ise kitap alanı yerine baslik, atif_baslik, ozet ve
anahtar okunur; ilk sayfa özet kutusuyla dizilir. İkinci dildeki özet için ozet2, anahtar2 ve isteğe bağlı baslik2 eklenir.
Metinde ## alt başlık, ![açıklama](dosya.png){width=6in} şekil, $...$ yerine düz yazılmış ve tek başına duran [formül]{.f} denklemdir.
Kapak: --kapak verilirse görsel, kitap bilgilerinin soluna konur; verilmezse kapaksız dizilir.
Sayfa: bilgi.json içindeki "ilk_sayfa" boşsa (null) sayfa yerleri [ ] olarak kalır.
Biçimler ve üst/alt bilgiler dizilmiş makaleden (TEMEL) alınır, böylece makalelerle aynı görünür."""
import argparse, json, os, re, struct, subprocess, zipfile
from xml.sax.saxutils import escape

B = os.path.dirname(os.path.abspath(__file__))
J = os.path.dirname(os.path.dirname(B))
TEMEL = J + '/manuscripts/04-production/2026-akyesilmen/Akyesilmen_Space_Integration_Theory_CPJ.docx'
ESKI_DOI, ESKI_UST = '10.68055/cpj.20261122.1', 'Akyeşilmen | Space Integration Theory'
ETIKET = {
    'en': dict(tur='BOOK REVIEW', inc='REVIEWED BY', atif='HOW TO CITE', lis='LICENSE', lang='en-US',
               kalip=('[Review of the book ', ', by {}]')),
    'tr': dict(tur='KİTAP İNCELEMESİ', inc='İNCELEYEN', atif='ATIF', lis='LİSANS', lang='tr-TR',
               kalip=('[', ' adlı kitabın incelemesi, {}]')),
}
OZET = {'en': ('ABSTRACT', 'KEYWORDS'), 'tr': ('ÖZ', 'ANAHTAR KELİMELER')}
YAZI = {('yorum', 'en'): 'COMMENTARY', ('yorum', 'tr'): 'YORUM', ('makale', 'en'): 'RESEARCH ARTICLE', ('makale', 'tr'): 'ARAŞTIRMA MAKALESİ'}
SON = ('Declarations', 'Beyanlar', 'Acknowledgements', 'Teşekkür', 'About the Author', 'Yazar Hakkında')
KAPAK_EN = 3.3  # cm; yükseklik görselin oranından hesaplanır
EMU = 360000


def boyut(yol):
    """PNG/JPEG genişlik ve yüksekliği (ek kütüphane gerekmez)."""
    d = open(yol, 'rb').read()
    if d[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', d[16:24])
    if d[:2] != b'\xff\xd8':
        raise SystemExit('Kapak JPG ya da PNG olmalı: ' + yol)
    i = 2
    while i < len(d):
        m, n = d[i + 1], struct.unpack('>H', d[i + 2:i + 4])[0]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', d[i + 5:i + 9])
            return w, h
        i += 2 + n
    raise SystemExit('Kapak boyutu okunamadı: ' + yol)


class Dizgi:
    def __init__(self):
        self.rel, self.notlar, self.gorsel, self.ust = [], [], [], False

    def bag(self, url, tur='hyperlink'):
        k = f'rIdK{len(self.rel)}'
        dis = ' TargetMode="External"' if tur == 'hyperlink' else ''
        self.rel.append(f'<Relationship Id="{k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{tur}" Target="{escape(url)}"{dis}/>')
        return k

    def link(self, url, metin=None, onek=''):
        return (f'<w:hyperlink r:id="{self.bag(url)}" w:history="1">{onek}'
                f'{r(metin or url, '<w:color w:val="006C70"/>')}</w:hyperlink>')

    def resim(self, hedef, en, boy, ad, aciklama, no):
        k = self.bag(hedef, 'image')
        return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{en}" cy="{boy}"/>'
                f'<wp:docPr id="{no}" name="{escape(ad)}" descr="{escape(aciklama)}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                f'<pic:nvPicPr><pic:cNvPr id="{no + 1}" name="{escape(ad)}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{k}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{en}" cy="{boy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')

    def satir(self, ic, bicim=''):
        """Pandoc satır içi öğeleri -> Word."""
        o = ''
        for x in ic:
            t, c = x['t'], x.get('c')
            if t == 'Str': o += r(c, bicim)
            elif t in ('Space', 'SoftBreak'): o += r(' ', bicim)
            elif t == 'Emph': o += self.satir(c, bicim + '<w:i/><w:iCs/>')
            elif t == 'Strong': o += self.satir(c, bicim + '<w:b/><w:bCs/>')
            elif t == 'Quoted': o += r('“' if c[0]['t'][0] == 'D' else '‘', bicim) + self.satir(c[1], bicim) + r('”' if c[0]['t'][0] == 'D' else '’', bicim)
            elif t == 'LineBreak': o += '<w:r><w:br/></w:r>'
            elif t == 'Subscript' or (t == 'Superscript' and self.ust): o += self.satir(c, bicim + f'<w:vertAlign w:val="{t.lower()}"/>')
            elif t in ('Underline', 'Superscript', 'Strikeout'): o += self.satir(c, bicim)
            elif t == 'Link': o += self.link(c[2][0], duz(c[1]))
            elif t == 'Note':
                self.notlar.append(self.satir(sum((p['c'] for p in c), [])))
                o += f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="{len(self.notlar)}"/></w:r>'
            else: raise SystemExit('Desteklenmeyen öğe: ' + t)
        # yan yana, biçimi aynı parçaları tek parçada topla
        return re.sub(r'<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t xml:space="preserve">([^<]*)</w:t></w:r>(?:<w:r>(?(1)\1)<w:t xml:space="preserve">[^<]*</w:t></w:r>)+',
                      lambda m: f'<w:r>{m[1] or ""}<w:t xml:space="preserve">{"".join(re.findall(r">([^<]*)</w:t>", m[0]))}</w:t></w:r>', o)


LATO = '<w:rFonts w:ascii="Lato" w:cs="Lato" w:eastAsia="Lato" w:hAnsi="Lato"/>'
duz = lambda ic: ''.join(x.get('c') if x['t'] == 'Str' else ' ' if x['t'] in ('Space', 'SoftBreak') else duz(x['c']) if isinstance(x.get('c'), list) else '' for x in ic)
r = lambda t, b='': f'<w:r>{"<w:rPr>" + b + "</w:rPr>" if b else ""}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'
p = lambda stil, ic, ek='': f'<w:p><w:pPr><w:pStyle w:val="{stil}"/>{ek}</w:pPr>{ic}</w:p>'
kalin = lambda t: LATO + '<w:b/><w:bCs/><w:color w:val="142E45"/>' + t
KUCUK = LATO + '<w:b/><w:bCs/><w:color w:val="087F83"/><w:spacing w:val="40"/><w:sz w:val="16"/><w:szCs w:val="16"/>'


def kitap_kutusu(z, b, kapak):
    """Kitap bilgileri; kapak varsa solda, yoksa bilgiler tüm genişlikte."""
    k = b['kitap']
    ic = ''
    for i, s in enumerate(k['bilgi']):
        parca = ''.join(r(t, '<w:b/><w:bCs/><w:color w:val="142E45"/>') if j % 2 else r(t) for j, t in enumerate(s.split('**')) if t)
        ic += p('CPJAbstract', parca, '<w:spacing w:after="20"/><w:jc w:val="left"/>')
    if k.get('doi'):
        ic += p('CPJAbstract', z.link('https://doi.org/' + k['doi']), '<w:spacing w:after="20"/><w:jc w:val="left"/>')
    sutun = [9014]
    hucre = lambda en, x: (f'<w:tc><w:tcPr><w:tcW w:w="{en}" w:type="dxa"/><w:shd w:fill="EDF4F5" w:color="auto" w:val="clear"/><w:vAlign w:val="center"/></w:tcPr>{x}</w:tc>')
    if kapak:
        w, h = boyut(kapak)
        en = int(KAPAK_EN * EMU)
        adi = ' '.join(k['baslik'])
        gorsel = p('CPJAbstract', z.resim('media/kapak' + os.path.splitext(kapak)[1].lower(), en, en * h // w, 'Kapak', 'Book cover / Kitap kapağı: ' + adi, 910), '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>')
        sutun = [2240, 6774]
        hucreler = hucre(sutun[0], gorsel) + hucre(sutun[1], ic)
    else:
        hucreler = hucre(9014, ic)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="9014" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="140" w:type="dxa"/><w:left w:w="170" w:type="dxa"/><w:bottom w:w="120" w:type="dxa"/><w:right w:w="170" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid>{"".join(f"<w:gridCol w:w={chr(34)}{s}{chr(34)}/>" for s in sutun)}</w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>{hucreler}</w:tr></w:tbl>')


def ozet_kutusu(b):
    """Makaledeki özet ve anahtar kelime kutusu; ozet2 varsa ikinci dilde bir kutu daha."""
    kutu = '<w:pBdr>' + ''.join(f'<w:{x} w:val="single" w:color="EDF4F5" w:sz="6" w:space="8"/>' for x in ('top', 'left', 'bottom', 'right')) + '</w:pBdr><w:shd w:fill="EDF4F5" w:color="auto" w:val="clear"/>'
    gir = '<w:ind w:left="170" w:right="170"/>'
    o = ''
    for ek, dil in (('', b['dil']), ('2', 'tr' if b['dil'] == 'en' else 'en')):
        if not b.get('ozet' + ek): continue
        oz, an = OZET[dil]
        o += (p('CPJAbstract', r(oz, KUCUK), '<w:keepNext/>' + kutu + '<w:spacing w:after="60"/>' + gir)
              + (p('CPJAbstract', r(b['baslik2'], '<w:b/><w:bCs/><w:color w:val="142E45"/>'), '<w:keepNext/>' + kutu + '<w:spacing w:after="60"/>' + gir + '<w:jc w:val="left"/>') if ek and b.get('baslik2') else '') + p('CPJAbstract', r(b['ozet' + ek]), kutu + gir)
              + p('CPJAbstract', r(an, KUCUK.replace('"40"', '"30"').replace('"16"', '"15"')), '<w:keepNext/>' + kutu + '<w:spacing w:after="20"/>' + gir)
              + p('CPJAbstract', r('; '.join(b['anahtar' + ek]), '<w:i/><w:iCs/><w:sz w:val="21"/><w:szCs w:val="21"/>'), kutu + '<w:spacing w:after="0"/>' + gir + '<w:jc w:val="left"/>')
              + '<w:p><w:pPr><w:spacing w:after="0" w:line="200" w:lineRule="exact"/></w:pPr></w:p>')
    return o


def tablo(z, c, en):
    """Pandoc tablosu -> dergi tablosu (lacivert başlık satırı, ince ayırıcılar)."""
    satirlar = [(1, x) for x in c[3][1]] + [(0, x) for g in c[4] for x in g[3]]
    n = len(satirlar[0][1][1]); en = en or [9014 // n] * n
    dar, sayi = (60 if n > 5 else 110), re.compile(r'[+−-]?[\d.,]+$')
    bos = '<w:{} w:val="none" w:color="FFFFFF" w:sz="0"/>'
    o = ('<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="9014"/><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>' + ''.join(f'<w:gridCol w:w="{x}"/>' for x in en) + '</w:tblGrid>')
    for bas, satir in satirlar:
        o += '<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if bas else '') + '</w:trPr>'
        for k, h in enumerate(satir[1]):
            ic = [x for q in h[4] for x in q['c']]
            f = LATO + '<w:b/><w:bCs/><w:color w:val="FFFFFF"/>' if bas else kalin('') if k == 0 else LATO
            alt = ('142E45', 4) if bas else ('C9D4DA', 2)
            o += (f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{en[k]}"/><w:tcBorders>' + bos.format('top') + bos.format('left')
                  + f'<w:bottom w:val="single" w:color="{alt[0]}" w:sz="{alt[1]}"/>' + bos.format('right') + '</w:tcBorders>'
                  + ('<w:shd w:fill="142E45" w:color="auto" w:val="clear"/>' if bas else '')
                  + '<w:tcMar><w:top w:type="dxa" w:w="40"/><w:left w:type="dxa" w:w="' + str(dar) + '"/><w:bottom w:type="dxa" w:w="40"/><w:right w:type="dxa" w:w="' + str(dar) + '"/></w:tcMar>'
                  + f'<w:vAlign w:val="{"center" if bas else "top"}"/></w:tcPr>'
                  + p('CPJTableText', z.satir(ic, f + '<w:sz w:val="17"/><w:szCs w:val="17"/>'), '<w:keepNext/><w:jc w:val="%s"/>' % ('center' if n > 5 and k and all(sayi.match(duz([v for q in w[1][k][4] for v in q['c']])) for t, w in satirlar if not t) else 'left')) + '</w:tc>')
        o += '</w:tr>'
    return o + '</w:tbl>'


def govde(z, b, e, kapak, yol, sayfa):
    yorum = b.get('tur') in ('yorum', 'makale')
    k = b if yorum else b['kitap']
    o = p('CPJArticleType', r(YAZI[b['tur'], b['dil']] if yorum else e['tur']))
    o += p('Title', r(' '.join(k['baslik'])))  # elle satır bölünmez; başlık satırı doldurur
    if not yorum:
        o += kitap_kutusu(z, b, kapak)
        o += p('CPJAuthor', r(e['inc'], KUCUK), '<w:spacing w:before="240" w:after="60"/>')
    for i, y in enumerate(b['inceleyenler']):
        o += p('CPJAuthor', r(y['ad']), '<w:spacing w:before="140" w:after="40"/>' if i else '')
        if y.get('orcid'):
            u = 'https://orcid.org/' + y['orcid']
            o += p('CPJAffiliation', z.link(u, u, z.resim('media/orcid.png', 122400, 122400, 'ORCID iD', 'ORCID iD icon', 930 + 2 * i) + r(' ')))
        o += p('CPJAffiliation', r(y['kurum']))
        if y.get('eposta'): o += p('CPJAffiliation', z.link('mailto:' + y['eposta'], y['eposta']))
    o += '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:color="2FB5B0" w:sz="8" w:space="1"/></w:pBdr><w:spacing w:after="160" w:line="140" w:lineRule="exact"/></w:pPr></w:p>'
    adlar = [y['atif'] for y in b['inceleyenler']]
    kim = adlar[0] if len(adlar) == 1 else ', '.join(adlar[:-1]) + (' & ' if len(adlar) == 2 else ', & ') + adlar[-1]
    it, doi = LATO + '<w:i/><w:iCs/>', 'https://doi.org/' + b['doi']
    if yorum:
        o += ozet_kutusu(b)
        eser = r(f'{kim} (2026). {b["atif_baslik"]}' + ('' if b['atif_baslik'][-1] in '?!' else '.') + ' ', LATO)
    else:
        eser = r(f'{kim} (2026). {e["kalip"][0]}', LATO) + r(k['atif_baslik'], it) + r(e['kalip'][1].format(k['atif_yazar']) + '. ', LATO)
    o += p('CPJMeta', r(e['atif'] + '  ', kalin('<w:spacing w:val="20"/>')) + eser + r('Cyberpolitik Journal', it) + r(', ', LATO) + r('11', it) + r(f'(22), {sayfa}. ', LATO) + z.link(doi))
    o += p('CPJMeta', r('DOI  ', kalin('')) + z.link(doi) + r('      ') + r(e['lis'] + '  ', kalin('')) + z.link('https://creativecommons.org/licenses/by-nc-sa/4.0/', 'CC BY-NC-SA 4.0'),
           '<w:pBdr><w:bottom w:val="single" w:color="C9D4DA" w:sz="2" w:space="8"/></w:pBdr>')
    ast = json.loads(subprocess.run(['pandoc', yol, '-f', 'markdown+autolink_bare_uris-implicit_figures', '-t', 'json'], check=True, capture_output=True, text=True).stdout)
    bolum, ilk, altyazi, tn = '', True, False, 0
    z.ust = b.get('ust_simge', False)
    o += '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="exact"/></w:pPr></w:p>' if ast['blocks'][0]['t'] != 'Header' else ''
    for x in ast['blocks']:
        if x['t'] == 'Header' and x['c'][0] == 2:
            o += p('Heading2', r(duz(x['c'][2]))); ilk = True
        elif x['t'] == 'Header':
            bolum, ilk = duz(x['c'][2]), True
            son = bolum in SON
            o += p('CPJEndHeading' if son else 'Heading1', r(bolum))
        elif x['t'] == 'Para':
            c = x['c']
            if len(c) == 1 and c[0]['t'] == 'Strong' and re.match(r'(Table|Tablo|Figure|Şekil) \d', duz(c[0]['c'])):
                o += p('CPJCaptionLabel', r(duz(c[0]['c']))); altyazi = True; continue
            if altyazi:
                o += p('CPJCaptionTitle', r(duz(c[0]['c']))); altyazi = False; continue
            if c[0]['t'] == 'Image':
                _, ac, (dosya, _) = c[0]['c']; tam = os.path.join(os.path.dirname(yol), dosya); w, h = boyut(tam)
                en = int(float(dict(c[0]['c'][0][2])['width'][:-2]) * 914400); z.gorsel.append(tam)
                o += p('CPJBodyFirst', z.resim('media/' + dosya, en, en * h // w, dosya, duz(ac), 950 + 2 * len(z.gorsel)), '<w:keepNext/><w:spacing w:before="60" w:after="80" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>'); continue
            if c[0]['t'] == 'Span' and 'f' in c[0]['c'][0][1]:
                o += p('CPJEquation', z.satir(c[0]['c'][1])); ilk = True; continue
            if c[0]['t'] == 'Emph' and duz(c[0]['c']) in ('Note.', 'Not.', 'Source:', 'Kaynak:'):
                o += p('CPJNote', r(duz(c[0]['c']), LATO + '<w:i/><w:iCs/>') + z.satir(c[1:])); continue
            if bolum in ('References', 'Kaynakça'): stil = 'CPJReference'
            elif bolum in SON: stil = 'CPJStatement'
            else: stil = 'CPJBodyFirst' if ilk else 'CPJBody'
            onek = ''
            if stil == 'CPJStatement' and c[0]['t'] == 'Strong':
                onek, c = r(duz(c[0]['c']) + '  ', kalin('<w:sz w:val="17"/><w:szCs w:val="17"/>')), c[2:]
            o += p(stil, onek + z.satir(c)); ilk = False
        elif x['t'] == 'Table': o += tablo(z, x['c'], (b['tablo_sutun'][tn] if isinstance(b['tablo_sutun'][0], list) else b['tablo_sutun']) if b.get('tablo_sutun') else None); tn += 1
        else: raise SystemExit('Desteklenmeyen blok: ' + x['t'])
    return o


def uret(klasor, kapak=None, cikti=None):
    b = json.load(open(klasor + '/bilgi.json', encoding='utf8'))
    e = ETIKET[b['dil']]
    cikti = cikti or klasor
    hedef = f'{cikti}/{b["cikti"]}.docx'
    ilk, son = b.get('ilk_sayfa'), None
    for tur in range(2):  # ikinci tur: sayfa aralığı ilk PDF'ten öğrenilir
        z = Dizgi()
        sayfa = f'{ilk}–{son}' if ilk and son else '[ ]'
        g = govde(z, b, e, kapak, f'{klasor}/{b["metin"]}', sayfa)
        gi = zipfile.ZipFile(TEMEL)
        go = zipfile.ZipFile(hedef, 'w', zipfile.ZIP_DEFLATED)
        yorum = b.get('tur') in ('yorum', 'makale')
        baslik = ' '.join((b if yorum else b['kitap'])['baslik'])
        for i in gi.infolist():
            d = gi.read(i)
            n = i.filename
            if n == 'word/media/figure1.png': continue
            if n.endswith(('.xml', '.rels')): s = d.decode()
            if n == 'word/document.xml':
                sect = re.findall(r'<w:sectPr.*?</w:sectPr>', s, re.S)[-1]
                sect = re.sub(r'<w:pgNumType[^>]*/>', f'<w:pgNumType w:start="{ilk or 1}"/>', sect)
                d = (s[:s.index('<w:body>') + 8] + g + sect + '</w:body></w:document>').encode()
            elif n == 'word/_rels/document.xml.rels':
                tut = [x for x in re.findall(r'<Relationship [^>]*/>', s) if re.search(r'Id="rId\d+"', x)]
                d = (s[:s.index('<Relationship ')] + ''.join(tut + z.rel) + '</Relationships>').encode()
            elif n == 'word/footnotes.xml':
                bas = s[:s.index('<w:footnote w:id="1">')]
                d = (bas + ''.join(f'<w:footnote w:id="{j}">' + p('FootnoteText', '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>' + r(' ') + x, '<w:jc w:val="both"/>') + '</w:footnote>' for j, x in enumerate(z.notlar, 1)) + '</w:footnotes>').encode()
            elif n.startswith(('word/header', 'word/footer', 'word/_rels/header', 'word/_rels/footer')):
                s = s.replace(ESKI_DOI, b['doi']).replace(ESKI_UST, b['ust_bilgi'])
                if len(b['inceleyenler']) > 1: s = s.replace('The Author<', 'The Authors<')
                if not ilk and 'footer' in n:  # sayfa numarası kesinleşmedi
                    s = re.sub(r'(<w:r>(?:(?!</w:r>).)*<w:fldChar w:fldCharType="begin"/></w:r>).*(<w:r>(?:(?!</w:r>).)*fldCharType="end"/></w:r>)', r('[ ]', kalin('<w:color w:val="087F83"/><w:sz w:val="18"/>').replace('<w:color w:val="142E45"/>', '')), s, flags=re.S)
                d = s.encode()
            elif n == 'word/styles.xml':
                s = re.sub(r'<w:lang [^>]*/>', '', s)
                d = s.replace('</w:rPr></w:rPrDefault>', f'<w:lang w:val="{e["lang"]}"/></w:rPr></w:rPrDefault>').encode()
            elif n == 'docProps/core.xml':
                kim = ', '.join(y['ad'] for y in b['inceleyenler'])
                s = re.sub(r'(<dc:title>).*?(</dc:title>)', lambda m: m[1] + escape(baslik if yorum else f'{e["tur"].title() if b["dil"] == "en" else "Kitap İncelemesi"}: {baslik}') + m[2], s, flags=re.S)
                s = re.sub(r'(<dc:creator>).*?(</dc:creator>)', lambda m: m[1] + escape(kim) + m[2], s, flags=re.S)
                s = re.sub(r'<(dc:description|cp:keywords|dc:subject)>.*?</\1>', '', s, flags=re.S)
                d = s.encode()
            elif n == '[Content_Types].xml' and kapak:
                for uz, tip in (('jpg', 'jpeg'), ('jpeg', 'jpeg'), ('png', 'png')):
                    if f'Extension="{uz}"' not in s: s = s.replace('<Default ', f'<Default Extension="{uz}" ContentType="image/{tip}"/><Default ', 1)
                d = s.encode()
            go.writestr(n, d)
        for tam in z.gorsel: go.write(tam, 'word/media/' + os.path.basename(tam))
        if kapak: go.write(kapak, 'word/media/kapak' + os.path.splitext(kapak)[1].lower())
        go.close()
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', cikti, hedef], check=True, capture_output=True)
        n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', hedef[:-4] + 'pdf'], capture_output=True, text=True).stdout)[1])
        if not ilk or son == ilk + n - 1: break
        son = ilk + n - 1
    print(hedef, n, 'sayfa', sayfa)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('klasor'); a.add_argument('--kapak'); a.add_argument('--cikti')
    a = a.parse_args()
    uret(a.klasor.rstrip('/'), a.kapak, a.cikti)
