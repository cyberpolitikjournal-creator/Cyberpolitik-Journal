"""Dosya merkezini üretir: dosyalar.json + sayilar.json + index.html -> çıktı klasörü.
Kullanım: python3 uret.py <çıktı klasörü> <konferans deposu klasörü>"""
import json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
B=os.path.dirname(os.path.abspath(__file__));J=os.path.dirname(os.path.dirname(B));out=os.path.abspath(sys.argv[1]);K={'journal':J,'conference':os.path.abspath(sys.argv[2])}
d=json.load(open(B+'/dosyalar.json',encoding='utf8'));os.makedirs(out+'/f',exist_ok=True)
sh=lambda *a:subprocess.run(a,check=True,capture_output=True,text=True).stdout.strip()
def do(x):
    r=K[x.pop('depo')];src=x.get('docx') or x['pdf'];i=x['id']
    x['tarih']=sh('git','-C',r,'log','-1','--format=%cI','--',src)
    if x.get('docx'):shutil.copy(f"{r}/{x['docx']}",f'{out}/f/{i}.docx')
    if x.get('pdf'):shutil.copy(f"{r}/{x['pdf']}",f'{out}/f/{i}.pdf')
    else:sh('soffice',f'-env:UserInstallation=file:///tmp/lo-{i}','--headless','--convert-to','pdf','--outdir',out+'/f',f'{out}/f/{i}.docx')
    sh('pdftoppm','-r','50','-f','1','-l','1','-singlefile','-jpeg',f'{out}/f/{i}.pdf',f'{out}/f/{i}')
    x['sayfa']=int([l for l in sh('pdfinfo',f'{out}/f/{i}.pdf').split('\n') if l.startswith('Pages')][0].split()[1])
    x['ad']=os.path.splitext(os.path.basename(src))[0];x['word']=bool(x.pop('docx',0));x.pop('pdf',0);return x
with ThreadPoolExecutor(4) as p:d['dosyalar']=list(p.map(do,d['dosyalar']))
d['sayilar']=json.load(open(B+'/sayilar.json',encoding='utf8'))
s=open(B+'/index.html',encoding='utf8').read();assert s.count('/*VERI*/')==1
open(out+'/index.html','w',encoding='utf8').write(s.replace('/*VERI*/',json.dumps(d,ensure_ascii=False).replace('<','\\u003c')))
