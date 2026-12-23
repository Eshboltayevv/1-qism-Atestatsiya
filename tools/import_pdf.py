#!/usr/bin/env python3
"""PDFdan 555 savolni ajratish: raqam koordinatalari, bbox, yuqori sifatli kesma, xom matn.
Ishlatish: python tools/import_pdf.py [--no-images]"""
import re, json, sys, hashlib, pathlib
import pymupdf as fitz
ROOT=pathlib.Path(__file__).resolve().parent.parent
PDF=ROOT/'manba/1-qism.pdf'
TOPICS=[(1,4,9,10,13),(2,14,18,19,22),(3,23,28,29,33),(4,34,38,39,43),(5,44,48,49,53),(6,54,58,59,63),(7,64,68,69,73),(8,74,80,81,86),(9,87,93,94,98),(10,99,101,0,0)]
LEFT,RIGHT=(37,298),(312,560)
def where(p):
    for t,a,b,c,d in TOPICS:
        if a<=p<=b: return t,'a'
        if c<=p<=d: return t,'v'
def join(lines):
    s=''
    for l in lines:
        l=l.strip()
        if not l: continue
        if s.endswith(('\u2011','\u2010','\xad')): s=s[:-1]+l
        else: s=(s+' '+l).strip()
    return re.sub(r'\s+',' ',s)
def main():
    imgs='--no-images' not in sys.argv
    out=ROOT/'app/img'; out.mkdir(parents=True,exist_ok=True)
    doc=fitz.open(PDF); recs=[]; seen={}; issues=[]
    ctrl=json.load(open(ROOT/'data/nazorat_indeksi.json'))
    for pno in range(4,102):
        pg=doc[pno-1]; t,sec=where(pno); words=pg.get_text('words')
        foot=[w[4] for w in words if w[1]>782 and w[4].isdigit() and (w[0]<60 or w[0]>535)]
        book=int(foot[0]) if foot else None
        if book!=pno-1: issues.append(f'PDF {pno}: kolontitul {foot}')
        boxes=[d['rect'] for d in pg.get_drawings() if d['rect'].width>200 and d['rect'].height>40 and d['rect'].y0>50 and any(i[0]=='c' for i in d['items'])]
        got=[]
        for ci,(x0,x1) in enumerate((LEFT,RIGHT)):
            inbox=lambda y,x:any(b.x0<x<b.x1 and b.y0<=y<=b.y1 for b in boxes)
            nums=sorted((w[1],w[3],w[4]) for w in words if re.fullmatch(r'\d+\.',w[4]) and abs(w[0]-x0)<2.5 and 55<w[1]<785 and not inbox(w[1]+4,w[0]+1))
            got.append([int(n[2][:-1]) for n in nums])
            stops=[b.y0-3 for b in boxes if b.x0>=x0-3 and b.x1<=x1+6]
            stops+=[w[1]-62 for w in words if w[4]=='Matematika' and x0+40<w[0]<x1-60 and w[1]<780]
            # raqamli qatordagi baland kasrlar kesilmasin: raqamdan yuqoriga birinchi bo'sh yo'lakkacha ko'tarilamiz
            col=pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(x0-3,0,x1-2,842),colorspace=fitz.csGRAY)
            blank=[min(col.samples[r*col.stride:r*col.stride+col.width])>200 for r in range(col.height)]
            def top(y):
                r=int((y+2)*3); run=0
                while r>56*3 and run<9:
                    run=run+1 if blank[r] else 0; r-=1
                return max(54,(r+run)/3-2)
            tops=[min(n[0]-1,top(n[0])) for n in nums]
            for i,(y,yb,n) in enumerate(nums):
                end=min([787]+[m-1 for m in tops[i+1:]]+[s for s in stops if s>y])
                num=int(n[:-1])
                clip=fitz.Rect(x0-3,tops[i]-1,x1-(2 if ci==0 else 0),end)
                raw=pg.get_text('text',clip=clip)
                k=(t,sec,num); seen[k]=seen.get(k,0)+1; occ=seen[k]
                rid=f'{t}{sec}{num}'+('' if occ==1 else f'-{occ}')
                pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=clip,colorspace=fitz.csGRAY)
                # pastki bo'sh joyni kesish
                st=pix.stride; smp=pix.samples; h=pix.height
                while h>1 and min(smp[(h-1)*st:h*st])>235: h-=1
                clip.y1=min(end,clip.y0+h/3+4)
                fn=f'{rid}.png'
                if imgs:
                    color=any((d.get('fill') and max(d['fill'])-min(d['fill'])>.1 or d.get('color') and max(d['color'])-min(d['color'])>.1) and fitz.Rect(d['rect']).intersects(clip) for d in pg.get_drawings()) or any(fitz.Rect(i['bbox']).intersects(clip) for i in pg.get_image_info())
                    pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=clip,colorspace=fitz.csRGB if color else fitz.csGRAY).save(out/fn)
                L=raw.split('\n'); st_l=[];opts=[];cur=None
                for l in L:
                    m=re.match(r'\s*([ABCD])\)\s*(.*)',l)
                    if m: cur=[m.group(2)]; opts.append(cur)
                    elif cur is not None: cur.append(l)
                    else: st_l.append(l)
                stm=re.sub(r'^\d+\.\s*','',join(st_l))
                if len(opts)!=4: issues.append(f'{rid}: variantlar soni {len(opts)}')
                sc=[False,False]; oy=min([w[1] for w in words if re.fullmatch(r'A\)',w[4]) and clip.x0<w[0]<clip.x1 and clip.y0<w[1]<clip.y1] or [clip.y1])
                bars=[d['rect'] for d in pg.get_drawings() if d['rect'].height<1.5 and 3<d['rect'].width<250 and clip.contains(d['rect'].tl)]
                for b_ in pg.get_text('dict',clip=clip)['blocks']:
                    for ln in b_.get('lines',[]):
                        for sp in ln['spans']:
                            if sp['size']<8.2 and sp['text'].strip() and 'Cambria' in sp['font']: sc[sp['bbox'][1]>oy-3]=True
                for b_ in bars: sc[b_.y0>oy-3]=True
                draws=[d for d in pg.get_drawings() if fitz.Rect(d['rect']).intersects(clip) and d['rect'].width>25 and d['rect'].height>15 and d['rect'].height<700]
                recs.append(dict(id=rid,topic=t,section='asosiy' if sec=='a' else 'vazifa',printedNumber=num,occurrence=occ,pdfPage=pno,bookPage=pno-1,column='chap' if ci==0 else 'o‘ng',bbox=[round(v,1) for v in clip],crop='img/'+fn,rawStatement=stm,rawOptions=[join(o) for o in opts],scripts=sc[0],optScripts=sc[1],figure=bool(draws) or any(fitz.Rect(i['bbox']).intersects(clip) for i in pg.get_image_info()),sourceHash=hashlib.sha256(raw.encode()).hexdigest()[:16]))
        if got!=ctrl[str(pno)]: issues.append(f'PDF {pno}: nazoratdan farq {got} != {ctrl[str(pno)]}')
    # keyingi ustun/betda davom etgan savollar: qismlarni birlashtirish
    from PIL import Image
    import io
    for i,r in enumerate(recs):
        if len(r['rawOptions'])==4: continue
        nx=recs[i+1]; x0,x1=LEFT if nx['column']=='chap' else RIGHT; pg=doc[nx['pdfPage']-1]
        clip=fitz.Rect(x0-3,54,x1-(2 if nx["column"]=="chap" else 0),nx['bbox'][1]-1); raw=pg.get_text('text',clip=clip)
        L=raw.split('\n'); extra=[];opts=[];cur=None
        for l in L:
            m=re.match(r'\s*([ABCD])\)\s*(.*)',l)
            if m: cur=[m.group(2)]; opts.append(cur)
            elif cur is not None: cur.append(l)
            else: extra.append(l)
        if len(opts)!=4: continue
        r['rawOptions']=[join(o) for o in opts]; r['rawStatement']=(r['rawStatement']+' '+join(extra)).strip()
        pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=clip,colorspace=fitz.csGRAY); h=pix.height
        while h>1 and min(pix.samples[(h-1)*pix.stride:h*pix.stride])>235: h-=1
        clip.y1=clip.y0+h/3+4; r['parts']=[dict(pdfPage=r['pdfPage'],bbox=r['bbox']),dict(pdfPage=nx['pdfPage'],bbox=[round(v,1) for v in clip])]
        issues=[q for q in issues if not q.startswith(r['id']+':')]+[f"{r['id']}: savol keyingi ustunda davom etgan, qismlar birlashtirildi"]
        if imgs:
            a=Image.open(ROOT/'app'/r['crop']).convert('RGB') if Image.open(ROOT/'app'/r['crop']).mode!='L' else Image.open(ROOT/'app'/r['crop'])
            b=Image.open(io.BytesIO(pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=clip,colorspace=fitz.csGRAY).tobytes('png'))).convert(a.mode)
            c=Image.new(a.mode,(max(a.width,b.width),a.height+b.height),'white' if a.mode=='RGB' else 255); c.paste(a,(0,0)); c.paste(b,(0,a.height)); c.save(ROOT/'app'/r['crop'])
    json.dump(recs,open(ROOT/'data/manba_indeksi.json','w'),ensure_ascii=False,indent=1)
    cnt={}
    for r in recs: cnt[f"{r['topic']}{r['section'][0]}"]=cnt.get(f"{r['topic']}{r['section'][0]}",0)+1
    print('jami',len(recs),'noyob',len({r['id'] for r in recs}),cnt); print('\n'.join(issues) or 'nazorat indeksi bilan to‘liq mos')
    json.dump(dict(jami=len(recs),bolimlar=cnt,tafovutlar=issues),open(ROOT/'data/import_hisoboti.json','w'),ensure_ascii=False,indent=1)
main()
