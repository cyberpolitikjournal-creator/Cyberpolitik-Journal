"""Kapak ve ön sayfaları makale PDF'leriyle birleştirir (yer imleri ve sayfa etiketleriyle).
Kullanım: python3 sayi_birlestir.py <cikti.pdf> <baslik> <on_sayfalar.pdf> <ilk_sayfa_no> "<yer imi>=<makale.pdf>" ...
Sayfa numarası henüz kesinleşmeyen yazının dosya yolu ? ile bitirilir: "<yer imi>=<makale.pdf>?" (sayfa etiketi [1], [2] ... olur)."""
import sys
from pypdf import PdfWriter,PdfReader
from pypdf.constants import PageLabelStyle as L
out,title,front,first,*arts=sys.argv[1:];w=PdfWriter();f=PdfReader(front);w.append(f,import_outline=False)
for i,t in enumerate(('Cover','Title Page','Editorial Team','About the Journal','Contents')):w.add_outline_item(t,i)
n=len(f.pages);belirsiz=[]
for a in arts:
    t,p=a.split('=',1);b=len(w.pages);w.append(p.rstrip('?'),outline_item=t,import_outline=True)
    if p.endswith('?'):belirsiz.append((b,len(w.pages)-1,t))
w.set_page_label(0,1,prefix='Cover ');w.set_page_label(2,n-1,style=L.LOWERCASE_ROMAN);w.set_page_label(n,(belirsiz[0][0] if belirsiz else len(w.pages))-1,style=L.DECIMAL,start=int(first))
say={}
for b,s,t in belirsiz:
    if t.startswith('Notes'):w.set_page_label(b,s,prefix='Notlar ',style=L.DECIMAL);continue
    tur='Yorum' if t.startswith(('Commentary','Yorum')) else 'İnceleme';say[tur]=say.get(tur,0)+1
    w.set_page_label(b,s,prefix=f'{tur} {say[tur]} – ',style=L.DECIMAL)
w.add_metadata({'/Title':title,'/Author':'Cyberpolitik Journal'});w.write(out);print(len(w.pages),'sayfa')
