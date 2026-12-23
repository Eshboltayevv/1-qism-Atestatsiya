#!/usr/bin/env python3
"""content/*.txt -> data/baza.json, data/baza.sqlite, app/data.js + avtomatik tekshiruv, progress.json, DAVOM_ETTIRISH.md
Ishlatish: python tools/build.py [paket-prefiksi ...]   (prefiks berilsa faqat shu IDlar tekshirilib, xatolar chiqariladi)"""
import json,math,re,sys,pathlib,hashlib,sqlite3,datetime,signal
ROOT=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(ROOT/'tools'))
import sympy; from sympy import *; import tex, re
from fractions import Fraction as F
from math import gcd as _g
SEP='::'
KEYS={'S':'statement','O':'options','T':'tags','G':'given','H':'hint','M':'method','R':'correctOption','V':'check','E':'commonMistake','B':'boardSummary','A':'alternative','N':'reviewNote','C':'code','W':'result'}
def split(s): return [x.strip() for x in s.split(SEP)]
def _fx(s):
    s=s.replace('\\$','\ue024')
    out=[];parts=re.split(r'(\$\$.+?\$\$|\$[^$]+\$)',s,flags=re.S)
    for p in parts: out.append(re.sub(r'(?<=\d),(?=[\d(])','{,}',p) if p.startswith('$') else p.replace("o'","o‘").replace("g'","g‘").replace("O'","O‘").replace("G'","G‘").replace("'","’"))
    return ''.join(out)
def mathrun(s):
    """matn qatlamidagi oddiy matematik kursivni $...$ ga aylantirish"""
    import unicodedata
    s=s.replace('$','\ue024')
    C='[\U0001D400-\U0001D7FF]'
    if not re.search(C,s): return s
    def f(m):
        t=unicodedata.normalize('NFKC',m.group(0)).replace('−','-').replace('⋅','\\cdot ').replace('%','\\%'); a=t.strip(); return t.replace(a,'$'+a+'$')
    s=re.sub(rf'(?:[\d+−=()⋅:,<>≤≥]|\s(?=[\d+−=()⋅:<>≤≥]|{C})|{C})*{C}(?:[\d+−=⋅:<>≤≥)(%]|[,;]\s?(?={C})|\s(?=[\d+−=⋅:<>≤≥(]|{C})|{C})*',f,s)
    s=re.sub(r'\$([,;:.)]) *',r'\1 $',s) if False else re.sub(r'\$([,;]) *([^$]*)\$',r'\1 $\2$',s)
    s=re.sub(r'\$([^$]+)\$',lambda m:'$'+m[1].strip()+'$',s)
    s=re.sub(r'(\$[^$]+\$)(?=[A-Za-z‘’])',r'\1 ',s); s=re.sub(r'(?<=[a-z]{3})(\$[^$]+\$)',r' \1',s)
    return re.sub(r'\s+',' ',s)
def load():
    recs={}
    for f in sorted((ROOT/'content').glob('*.txt')):
        cur=None;last=None
        for ln,l in enumerate(f.read_text().split('\n'),1):
            if not l.strip() or l.startswith('#'): continue
            m=re.match(r'@(\S+)$',l)
            if m:
                cur=dict(id=m[1],steps=[]);last=None
                if m[1] in recs: print('TAKROR',m[1])
                recs[m[1]]=cur; continue
            m=re.match(r'([A-Z]) (.*)$',l)
            if l.startswith('- '):
                p=split(l[2:]);last='steps'
                if len(p)<3: print(f'{f.name}:{ln} {cur["id"]}: qadamda 3 qism kerak'); p+=['']*(3-len(p))
                cur['steps'].append(dict(formula=_fx(p[0]),explanation=_fx(p[1]),why=_fx(p[2]),simpler=_fx(p[3]) if len(p)>3 else ''))
            elif m and m[1] in KEYS:
                k=KEYS[m[1]];last=k
                if k=='code': cur['code']=(cur.get('code','')+'\n'+m[2]).strip('\n')
                elif k=='options': cur[k]=[_fx(x) for x in split(m[2])]
                elif k=='tags': cur[k]=[x.strip() for x in m[2].split(',')]
                else:
                    cur[k]=_fx(m[2])
                    if 'Taqriban' in m[2]: cur[k]=re.sub(r'\$([^$]+)\$',lambda q:'$'+tex.approx(q[1])+'$',cur[k])
            elif last=='code': cur['code']+='\n'+l
            else: print(f'{f.name}:{ln}: tushunarsiz qator: {l[:60]}')
    return recs
class TO(Exception): pass
def _al(*a): raise TO('vaqt tugadi')
def plain(o):
    o=o.strip()
    o=re.sub(r'\$\s*(km/soat|soat|kun)$','$',o)
    m=re.fullmatch(r'\$(.+)\$',o)
    t=m[1] if m else o
    t=re.sub(r'\\text\{[^}]*\}','',t).replace('\\%','')
    if not m: t=re.sub(r'(?<=\d) (?=\d{3})','',t); t=re.sub(r'(?<=\d),\s+(?=\d)',',',t)
    if not m: t=re.sub(r'\s*(%|marta|kishi|lira|nafar|dona|metr|GB|ml|km/soat|m/s|km/h|soat|kun|litr|km|kg|gr|g|m|ta|yosh|daqiqa|so‘m|metr|minut|sekund|l|sm)\s*$','',t).strip()
    return t
def zero(d):
    '''harfiy ifoda aynan nolmi: harflar musbat deb olinib, s=S^12 almashtirish bilan ratsional ifodaga keltiriladi (aniq isbot)'''
    m={s:Symbol(s.name+'_p',positive=True)**12 for s in d.free_symbols}
    e=powdenest(expand_power_base(d.subs(m),force=True),force=True)
    try:
        q=cancel(together(e))
        if q==0: return True
    except Exception: pass
    return simplify(d)==0 or simplify(e)==0
def verify(r):
    """(o'tdi?, usul, xabar)"""
    if not r.get('code'):
        m=re.search(r'\$\$(.+?)\$\$',r['statement'])
        if not m: return False,'','tekshiruv kodi yo‘q'
        r['code']='r=tex('+repr(m[1])+')'
    env={}; exec('from sympy import *\nfrom fractions import Fraction as F\nfrom itertools import *\nimport math',env)
    env['tex']=tex.parse; env['gcd']=math.gcd; env['lcm']=math.lcm; env['igcd']=math.gcd; env['ilcm']=math.lcm; x,y,z,a,b,c,t,n,k,m=symbols('x y z a b c t n k m'); env.update(x=x,y=y,z=z,a=a,b=b,c=c,t=t,n=n,k=k,m=m)
    signal.signal(signal.SIGALRM,_al); signal.alarm(40)
    try:
        exec(r['code'],env)
        L='ABCD'; hits=[]; how='aniq'
        if 'pick' in env:
            p=env['pick']; hits=[p] if isinstance(p,str) else [l for l in L if p.get(l)]
        elif 'r' in env:
            v=sympify(env['r']); vals=[sympify(q) for q in env['o']] if 'o' in env else []
            if not vals:
                for q in r['options']:
                    try: vals.append(tex.parse(plain(q)))
                    except Exception: vals.append(None)
            for l,q in zip(L,vals):
                if q is None: continue
                d=v-q
                if d.free_symbols:
                    if zero(d): hits.append(l)
                elif d==0: hits.append(l)
                elif not(v.is_Rational and q.is_Rational) and tex.same(v,q): hits.append(l); how='40 xonali aniqlikda son hisob' if simplify(d)!=0 else 'aniq'
            env['_v']=(v,vals)
        else: return False,'','r yoki pick berilmagan'
        if env.get('none'): return (hits==[]),how,f'mos variant yo‘q: {env.get("r")}'
        if hits==[r.get('correctOption')]: return True,how,''
        return False,how,f'kod natijasi {hits} {env.get("_v","")} / yozilgan {r.get("correctOption")}'
    except TO as e: return False,'',str(e)
    except Exception as e: return False,'',f'{type(e).__name__}: {e}'
    finally: signal.alarm(0)
def main():
    pre=sys.argv[1:]; idx=json.load(open(ROOT/'data/manba_indeksi.json')); cont=load(); db=[];errs=[];nchain=0
    cp=ROOT/'data/tekshiruv_kesh.json'; cache=json.load(open(cp)) if cp.exists() else {}
    ids={r['id'] for r in idx}
    for k in cont:
        if k not in ids: errs.append((k,'indeksda yo‘q ID'))
    hp=ROOT/'data/shart_xesh.json'; hx=json.load(open(hp)) if hp.exists() else {}; tasdiq='--tasdiq' in pre; pre=[q for q in pre if q!='--tasdiq']
    for s in idx:
        c=cont.get(s['id']); r={k:v for k,v in s.items() if k not in('rawStatement','rawOptions')}
        r['sourceStatus']='Ajratildi'; r['solutionStatus']='Ajratildi'
        r.update(statement=mathrun(s['rawStatement']),options=[mathrun(o) for o in s['rawOptions']],tags=[],steps=[],hint='',method='',result='',correctOption='',check='',commonMistake='',boardSummary='',alternative='',reviewNote='',verificationMethod='',given='')
        if c:
            manual='statement' in c
            if s.get('scripts') and not manual: errs.append((s['id'],'daraja/indeks bor, S qatorini qo‘lda yozing'))
            if s.get('optScripts') and 'options' not in c: errs.append((s['id'],'variantda daraja/kasr bor, O qatorini yozing'))
            for k in c:
                if k!='code': r[k]=c[k]
            r['sourceStatus']='Tekshirildi'
            miss=[k for k in('statement','options','given','hint','method','check','commonMistake','boardSummary','tags') if not r[k]]
            if len(r['steps'])<2: miss.append('steps')
            if len(r['options'])!=4: miss.append(f'variantlar {len(r["options"])}')
            for w in [r['boardSummary'],r['check'],r['given'],r['alternative'],r['method']]+[q for st in r['steps'] for q in(st['formula'],st['explanation'],st['why'],st['simpler'])]:
                if w.count('$')%2: miss.append('$ juft emas: '+w[:50])
                for f in re.findall(r'\$\$?(.+?)\$\$?',w):
                    o,b=tex.chains(f); nchain+=o
                    for q in b: miss.append('TENGLIK XATO: '+q)
            r['options']=r['options'][:]
            key=hashlib.sha256(json.dumps([c.get('code'),r['options'],r['correctOption'],r['statement']]).encode()).hexdigest()
            if cache.get(s['id'],[None])[0]==key and cache[s['id']][1][0]: v=cache[s['id']][1]
            else: v=list(verify(dict(r,code=c.get('code')))); cache[s['id']]=[key,v]
            ok,how,msg=v
            r['solutionStatus']='Yechildi'
            if ok and not miss: r['solutionStatus']='Qayta ko‘rish kerak' if r['reviewNote'].startswith('!') else 'Tekshirildi'
            else:
                r['solutionStatus']='Qayta ko‘rish kerak'
                if not r['reviewNote']: r['reviewNote']=msg or '; '.join(miss)
            r['reviewNote']=r['reviewNote'].lstrip('! ')
            # shart yoki manba o'zgarsa, eski yechim qayta ko'rishga qaytariladi: tasdiqlash -> build.py --tasdiq ID
            hh=hashlib.sha256(json.dumps([r['statement'],r['options'],s['sourceHash']]).encode()).hexdigest()[:16]
            if s['id'] not in hx or (tasdiq and s['id'] in pre): hx[s['id']]=hh
            elif hx[s['id']]!=hh: r['solutionStatus']='Qayta ko‘rish kerak'; r['reviewNote']='Shart o‘zgartirilgan, yechim qayta tekshirilishi kerak. '+r['reviewNote']; errs.append((s['id'],'shart o‘zgargan — yechimni ko‘rib, --tasdiq '+s['id']+' bilan tasdiqlang'))
            r['verificationMethod']={'aniq':'Mustaqil hisob: SymPy / aniq kasrlar, variantlar bilan solishtirildi'}.get(how,'Mustaqil hisob: '+how+', variantlar bilan solishtirildi')
            r['verifyCode']=c.get('code') or 'Shartdagi ifoda to‘liq sonli hisoblandi'
            if not r['result'] and r['correctOption']: r['result']=r['options']['ABCD'.index(r['correctOption'])]
            if not ok: errs.append((s['id'],msg))
            if miss: errs.append((s['id'],'; '.join(miss)))
        r['figure']=r['figure'] or 'chizmali masala' in r['tags'] or 'jadval' in r['tags'] or 'asmda' in r['statement']
        db.append(r)
    json.dump(cache,open(cp,'w')); json.dump(hx,open(hp,'w'))
    for k,e in errs:
        if not pre or any(k.startswith(p) for p in pre): print(k,'→',e)
    json.dump(db,open(ROOT/'data/baza.json','w'),ensure_ascii=False,indent=1)
    (ROOT/'app/data.js').write_text('window.DB='+json.dumps(db,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';')
    q=ROOT/'data/baza.sqlite'; q.unlink(missing_ok=True); con=sqlite3.connect(q)
    con.execute('create table misol(id text primary key,topic int,section text,printedNumber int,occurrence int,pdfPage int,bookPage int,statement text,correctOption text,result text,sourceStatus text,solutionStatus text,json text)')
    con.executemany('insert into misol values(?,?,?,?,?,?,?,?,?,?,?,?,?)',[(r['id'],r['topic'],r['section'],r['printedNumber'],r['occurrence'],r['pdfPage'],r['bookPage'],r['statement'],r['correctOption'],r['result'],r['sourceStatus'],r['solutionStatus'],json.dumps(r,ensure_ascii=False)) for r in db]); con.commit(); con.close()
    st={}
    for r in db: st.setdefault(r['solutionStatus'],[]).append(r['id'])
    now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    done=[r['id'] for r in db if r['steps']]; left=[r['id'] for r in db if not r['steps']]
    rev=[(r['id'],r['reviewNote']) for r in db if r['reviewNote']]
    json.dump(dict(yangilangan=now,jami=len(db),yechilgan=len(done),tekshirilgan=len(st.get('Tekshirildi',[])),qaytaKorish=st.get('Qayta ko‘rish kerak',[]),qolgan=len(left),bajarilganIDlar=done,keyingiIDlar=left[:15],sonliTengliklar=nchain,izohlar=dict(rev)),open(ROOT/'progress.json','w'),ensure_ascii=False,indent=1)
    (ROOT/'DAVOM_ETTIRISH.md').write_text(f"# Davom ettirish\n\nYangilangan: {now}\n\n- Jami: {len(db)}\n- Yechilgan: {len(done)}\n- Tekshirilgan: {len(st.get('Tekshirildi',[]))}\n- Qayta ko‘rish kerak: {len(st.get('Qayta ko‘rish kerak',[]))}\n- Yechimi yo‘q: {len(left)}\n- Avtomatik tekshirilgan sonli tengliklar: {nchain}\n\nKeyingi IDlar: {', '.join(left[:15]) or '—'}\n\n## Tartib\n1. `content/` ichidagi matn faylga yechim qo‘shing (format README da).\n2. `python tools/build.py` — baza yangilanadi va hamma yozuv tekshiriladi.\n3. `python tools/sinov.py` — brauzer sinovlari.\n\n## Izohli yozuvlar\n"+'\n'.join(f'- **{a}** — {b}' for a,b in rev)+'\n')
    print({k:len(v) for k,v in st.items()},'sonli tengliklar:',nchain)
if __name__=='__main__': main()
