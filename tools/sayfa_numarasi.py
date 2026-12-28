"""Dizilmiş bir yazıya sayfa numarası verir ya da numarasını değiştirir (alt bilgi, atıf satırı, PDF).
Kullanım: python3 tools/sayfa_numarasi.py <yazi.docx> <ilk_sayfa>"""
import sys, re, os, subprocess, zipfile
f, ilk = sys.argv[1], int(sys.argv[2])
pdf = f[:-4] + 'pdf'


def yaz(aralik):
    with zipfile.ZipFile(f) as z: L = [(i.filename, z.read(i)) for i in z.infolist()]
    with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED) as z:
        for ad, v in L:
            if ad == 'word/document.xml':
                x = v.decode()
                x, a = re.subn(r'<w:pgNumType[^>]*/>', f'<w:pgNumType w:start="{ilk}"/>', x)
                x, b = re.subn(r'(\(22\), )(?:\[ \]|\d+–\d+)(\. </w:t>)', rf'\g<1>{aralik}\g<2>', x, count=1)
                assert a and b, 'sayfa yeri bulunamadı'
                v = x.encode()
            elif re.match(r'word/footer\d*\.xml$', ad):
                def alan(m):
                    r = lambda ic: f'<w:r>{m[1]}{ic}</w:r>'
                    return (r('<w:fldChar w:fldCharType="begin"/>') + r('<w:instrText xml:space="preserve">PAGE</w:instrText>')
                            + r('<w:fldChar w:fldCharType="separate"/>') + r(f'<w:t>{ilk}</w:t>') + r('<w:fldChar w:fldCharType="end"/>'))
                v = re.sub(r'<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)<w:t[^>]*>\[ \]</w:t></w:r>', alan, v.decode()).encode()
            z.writestr(ad, v)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', os.path.dirname(f) or '.', f], check=True, capture_output=True)
    return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout)[1])


n = yaz(f'{ilk}–{ilk}')
assert yaz(f'{ilk}–{ilk + n - 1}') == n
print(os.path.basename(f), f'{ilk}–{ilk + n - 1}')
