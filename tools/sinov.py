#!/usr/bin/env python3
"""Qabul sinovlari (Playwright + Chromium, tarmoq uzilgan holda, file:// orqali). python tools/sinov.py"""
import json,pathlib,sys,datetime
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; U=(ROOT/'app/index.html').as_uri(); OUT=ROOT/'data/sinov'; OUT.mkdir(exist_ok=True)
R=[]
def T(n,ok,i=''): R.append(dict(sinov=n,natija='O‘tdi' if ok else 'O‘TMADI',izoh=str(i))); print('OK ' if ok else 'XATO',n,i)
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport=dict(width=1366,height=820),offline=True); g=c.new_page(); net=[]; err=[]
    g.on('request',lambda q:net.append(q.url) if not q.url.startswith(('file:','data:','blob:')) else None); g.on('pageerror',lambda e:err.append(str(e))); g.on('requestfailed',lambda q:err.append('yuklanmadi '+q.url))
    g.goto(U); g.wait_for_selector('#q')
    db=g.evaluate('DB.map(r=>({id:r.id,crop:r.crop,st:r.statement,o:r.options,s:r.steps.length,sh:r.sourceHash,yech:JSON.stringify(r.steps),why:r.steps.every(x=>x.why&&x.why.length>3),j:r.result,t:r.topic,sec:r.section,holat:r.solutionStatus,hint:r.hint,chk:r.check}))')
    T('555 noyob ID',len(db)==555 and len({r['id'] for r in db})==555)
    exp={(1,'asosiy'):30,(1,'vazifa'):30,(2,'asosiy'):30,(2,'vazifa'):29,(8,'asosiy'):31,(8,'vazifa'):30,(10,'asosiy'):15}
    cn={}
    for r in db: cn[(r['t'],r['sec'])]=cn.get((r['t'],r['sec']),0)+1
    T('Har bo‘lim soni',all(v==exp.get(k,30) for k,v in cn.items()) and len(cn)==19)
    T('Har yozuvda shart, 4 variant, rasm, yechim, ishora, tekshiruv',all(r['st'] and len(r['o'])==4 and all(r['o']) and r['s']>=2 and r['hint'] and r['chk'] and (ROOT/'app'/r['crop']).exists() for r in db))
    T('Har qadamda “Nega?” izohi',all(r['why'] for r in db),[r['id'] for r in db if not r['why']][:9])
    T('Ko‘chirilgan (takror) yechim yo‘q',len({r['yech'] for r in db})==555)
    def ent(q):
        g.goto(U+'#/'); g.reload(); g.fill('#q',q); g.press('#q','Enter'); g.wait_for_timeout(120); return g.evaluate('location.hash')
    for q,x in [('19-bet 12','2v12'),('PDF 20 12','2v12'),('2 v 12','2v12'),('19-bet 12-misol','2v12'),('2-mavzu vazifa 12','2v12'),('49-bet 12','5v12'),('PDF 101 15','10a15')]: h=ent(q); T(f'“{q}” → {x}',h=='#/m/'+x,h)
    ent('2 v 13'); t=g.inner_text('#nat'); T('“2 v 13” ogohlantiradi va 12, 14 ni taklif qiladi','13-raqam yo‘q' in t and g.locator('.res').count()==2 and 'Vazifa · 12' in t and 'Vazifa · 14' in t)
    h=ent('75-bet 12'); t=g.inner_text('#nat'); T('“75-bet 12” ikki alohida natija',g.locator('.res').count()==2 and 'devorlar' in t and 'ishchilar' in t and '/m/' not in h)
    h=ent('12'); T('“12” guruhlangan, avtomatik ochilmaydi','/m/' not in h and g.locator('#nat h2').count()==19 and g.locator('.res').count()==20,(g.locator('#nat h2').count(),g.locator('.res').count()))
    top=lambda q:(ent(q),g.locator('.res').first.get_attribute('href') if g.locator('.res').count() else None)[1]
    for q,x in [('EKUB k f','2v12'),('Dilshod devor','8a12'),('yong‘oq 280','6v19'),('YONG\'OQ 280','6v19'),('x³+2x²−2x+1','5v12'),('x^3+2x^2-2x+1','5v12'),('√(8+√60)','1a22'),('0.00325','1a3'),('0,00325','1a3'),('bodring','6a4')]: h=top(q); T(f'matn: “{q}” → {x}',h=='#/m/'+x,h)
    a=g.evaluate("['(x+2)*(x^2-a)','(x+2)×(x²−a)','(x+2)·(x²-a)'].map(q=>MY.qidir(q,{}).L[0]?.id)"); T('× · * bir xil',len(set(a))==1 and a[0]=='5v8',a)
    # misol sahifasi
    ent('19-bet 12'); T('Yechim dastlab yashirin',g.locator('.qad>li').count()==0 and g.locator('.jav').count()==0)
    g.screenshot(path=str(OUT/'misol_boshi.png'))
    g.click('text=Ishora'); T('Ishora','o‘zaro tub' in g.inner_text('#yech')); g.click('#b2'); g.click('#b2'); T('Keyingi qadam',g.locator('.qad>li').count()==2 and g.locator('.akt').count()==1)
    g.click('.akt .nega'); T('Nega? shu qadamda ochiladi',g.locator('.akt .izoh').count()==1); g.screenshot(path=str(OUT/'misol_nega.png'))
    g.click('.chip [data-s="1"]'); g.click('#b2'); T('Tanlangan qadamdan davom etish',g.locator('.akt').get_attribute('id')=='q2' and g.locator('.qad>li').count()==2)
    g.click('#b3'); T('Hammasini ko‘rsat',g.locator('.qad>li').count()==4 and 'D)' in g.inner_text('.jav')); g.click('#b5'); T('Tekshirish',g.locator('#tk').count()==1); g.screenshot(path=str(OUT/'misol_toliq.png'),full_page=True)
    g.click('#b4'); T('Javobni yashir',g.locator('.jav').count()==0 and g.locator('.qad>li').count()==0)
    g.click('#saq'); g.reload(); T('Saqlangan, sahifa yangilangach qoladi','✓' in g.inner_text('#saq'))
    g.click('#hav'); g.wait_for_timeout(200); T('Havolani nusxalash','nusxalandi' in g.inner_text('#xabar'),g.inner_text('#xabar'))
    g.click('#kel'); g.wait_for_timeout(80); T('Keyingi: 12 dan 14 ga',g.evaluate('location.hash')=='#/m/2v14'); g.click('#old'); g.wait_for_timeout(80); T('Oldingi',g.evaluate('location.hash')=='#/m/2v12')
    g.click('#b3'); g.click('#dos'); T('Doska: menyu yopiq, javob yashirin',not g.locator('.top').is_visible() and g.locator('.jav').count()==0); g.keyboard.press('ArrowRight'); g.keyboard.press('ArrowRight'); T('Doska: klaviatura',g.locator('.qad>li').count()==2); g.screenshot(path=str(OUT/'doska.png')); g.keyboard.press('Escape'); T('Doskadan chiqish',g.locator('.top').is_visible())
    g.goto(U+'#/?q=EKUB&t=2'); g.reload(); n=g.locator('.res').count(); g.locator('.res').nth(3).click(); g.wait_for_timeout(80); g.go_back(); g.wait_for_timeout(150); T('Ortga: qidiruv holati saqlanadi',g.input_value('#q')=='EKUB' and g.input_value('#t')=='2' and g.locator('.res').count()==n,n)
    g.goto(U+'#/saqlangan'); g.wait_for_timeout(80); T('Saqlanganlar ro‘yxati',g.locator('.res').count()==1)
    g.goto(U+'#/kitob/76'); g.wait_for_timeout(200); T('Kitobdan tanlash: 76-sahifada 6 savol',g.locator('.bet a').count()==6); g.screenshot(path=str(OUT/'kitob.png')); g.locator('.bet a').nth(4).click(); g.wait_for_timeout(80); T('Bet ustiga bosish',g.evaluate('location.hash')=='#/m/8a12',g.evaluate('location.hash')); g.click('#b3'); g.screenshot(path=str(OUT/'devor.png'),full_page=True)
    g.goto(U+'#/m/8a12-2'); g.wait_for_timeout(80); T('Ikkinchi 12 alohida','ishchilar' in g.inner_text('h1'))
    # chop etish
    g.goto(U+'#/m/2v12'); g.wait_for_timeout(80); g.evaluate('window.print=()=>{window.__p=1}'); g.click('#ch2'); g.wait_for_function('window.__p'); g.pdf(path=str(OUT/'chop_yechimli.pdf'),format='A4'); T('Chop etish: yechimli','EKUK' in g.evaluate("document.querySelector('#chop').textContent") and 'Doskada' in g.evaluate("document.querySelector('#chop').textContent"))
    g.evaluate('window.__p=0'); g.click('#ch1'); g.wait_for_function('window.__p'); g.pdf(path=str(OUT/'chop_yechimsiz.pdf'),format='A4'); T('Chop etish: yechimsiz',g.evaluate("!document.querySelector('#chop').textContent.includes('Tekshirish')"))
    # hamma sahifa: formulalar, rasmlar, kenglik
    def hamma(pg,nm):
        bad=pg.evaluate("""async()=>{const X=[];for(const r of DB){location.hash='#/m/'+r.id;await new Promise(o=>setTimeout(o,0));await new Promise(o=>requestAnimationFrame(o));document.querySelector('#b3').click();document.querySelector('#b5').click();document.querySelectorAll('.nega').length;for(let i=0;i<r.steps.length;i++)document.querySelector('[data-n="'+i+'"]').click();document.querySelector('details').open=true;
          const im=document.querySelector('#rs img');if(!im.complete)await new Promise(o=>{im.onload=im.onerror=o});if(!im.naturalWidth)X.push(r.id+' rasm');if(document.querySelector('.katex-error'))X.push(r.id+' formula: '+document.querySelector('.katex-error').title);
          const t=document.querySelector('main').innerText;if(/undefined|NaN|\\$/.test(t.replace(/\\$ ?(ekan|bo|pul|yillik|kam)|\\d \\$|\\$\\?|\\) ?\\$|[A-Ax] \\$/g,'')))X.push(r.id+' matn');if(document.documentElement.scrollWidth>innerWidth+1)X.push(r.id+' kenglik '+document.documentElement.scrollWidth)}return X}""")
        T(f'555 sahifa: {nm}',not bad,bad[:25])
    hamma(g,'kompyuter 1366px')
    m=b.new_context(viewport=dict(width=375,height=760),offline=True,device_scale_factor=2,is_mobile=True,has_touch=True).new_page(); m.on('pageerror',lambda e:err.append(str(e))); m.goto(U); m.wait_for_selector('#q'); m.fill('#q','19-bet 12'); m.wait_for_timeout(300); m.screenshot(path=str(OUT/'telefon_qidiruv.png')); hamma(m,'telefon 375px')
    m.goto(U+'#/m/1a29'); m.wait_for_timeout(100); m.click('#b3'); m.screenshot(path=str(OUT/'telefon_misol.png'),full_page=True)
    g.goto(U+'#/holat'); g.wait_for_timeout(100); g.screenshot(path=str(OUT/'holat.png')); g.goto(U+'#/?q=12'); g.reload(); g.wait_for_timeout(300); g.screenshot(path=str(OUT/'qidiruv.png'))
    T('Tashqi tarmoq so‘rovi yo‘q',not net,net[:3]); T('JavaScript / yuklash xatosi yo‘q',not err,err[:3]); b.close()
json.dump(dict(vaqt=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),otdi=sum(r['natija']=='O‘tdi' for r in R),jami=len(R),sinovlar=R),open(ROOT/'data/sinov_hisoboti.json','w'),ensure_ascii=False,indent=1)
print(sum(r['natija']=='O‘tdi' for r in R),'/',len(R)); sys.exit(any(r['natija']!='O‘tdi' for r in R))
