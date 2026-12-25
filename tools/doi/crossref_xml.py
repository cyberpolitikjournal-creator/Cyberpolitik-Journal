"""Bir sayının Crossref kayıt dosyasını üretir.
Kullanım: python3 crossref_xml.py <sayi.json> <cikti.xml>
Şifre içermez. Dosyayı editör, doi.crossref.org yönetim ekranından kendisi yükler."""
import json,sys,datetime
from xml.sax.saxutils import escape as e
d=json.load(open(sys.argv[1],encoding='utf8'));P='10.68055';LIC='https://creativecommons.org/licenses/by-nc-sa/4.0/'
t=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S')+'000';y,m,g=d['tarih'].split('-')
date=f'<publication_date media_type="online"><month>{m}</month><day>{g}</day><year>{y}</year></publication_date>'
o=f'''<?xml version="1.0" encoding="UTF-8"?>
<doi_batch version="5.3.1" xmlns="http://www.crossref.org/schema/5.3.1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:ai="http://www.crossref.org/AccessIndicators.xsd" xsi:schemaLocation="http://www.crossref.org/schema/5.3.1 https://www.crossref.org/schemas/crossref5.3.1.xsd">
<head><doi_batch_id>cpj-{d["cilt"]}-{d["sayi"]}-{t}</doi_batch_id><timestamp>{t}</timestamp>
<depositor><depositor_name>Cyberpolitik Journal</depositor_name><email_address>{d["eposta"]}</email_address></depositor><registrant>Insan Haklari Egitimi Dernegi</registrant></head>
<body><journal>
<journal_metadata><full_title>Cyberpolitik Journal</full_title><issn media_type="electronic">2587-1218</issn></journal_metadata>
<journal_issue>{date}<journal_volume><volume>{d["cilt"]}</volume></journal_volume><issue>{d["sayi"]}</issue></journal_issue>
'''
for a in d['makaleler']:
    doi=f'{P}/cpj.{y}{int(d["cilt"]):02d}{int(d["sayi"]):02d}.{a["sira"]}'
    o+=f'<journal_article publication_type="full_text" language="{a["dil"]}">\n<titles><title>{e(a["baslik"])}</title>'
    if a.get('ozgun'):o+=f'<original_language_title language="{a["dil"]}">{e(a["ozgun"])}</original_language_title>'
    o+='</titles>\n<contributors>'
    for i,(ad,soyad,orc) in enumerate(a['yazarlar']):
        o+=f'<person_name sequence="{"additional" if i else "first"}" contributor_role="author"><given_name>{e(ad)}</given_name><surname>{e(soyad)}</surname>'+(f'<ORCID>https://orcid.org/{orc}</ORCID>' if orc else '')+'</person_name>'
    o+=f'</contributors>\n{date}\n<pages><first_page>{a["sayfa"][0]}</first_page><last_page>{a["sayfa"][1]}</last_page></pages>\n<ai:program name="AccessIndicators"><ai:license_ref>{LIC}</ai:license_ref></ai:program>\n<doi_data><doi>{doi}</doi><resource>{e(a["url"])}</resource></doi_data></journal_article>\n'
open(sys.argv[2],'w',encoding='utf8').write(o+'</journal></body></doi_batch>\n')
