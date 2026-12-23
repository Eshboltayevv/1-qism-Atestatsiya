#!/usr/bin/env python3
"""3-mavzu qadamlaridagi harfiy tengliklar ayniyat ekanini tekshiradi (almashtirish munosabatlari — x=t^2+2 kabi — alohida ro'yxatda)."""
import json,re,sys,pathlib,random
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import tex; from sympy import *
import re
R=pathlib.Path(__file__).resolve().parent.parent; ok=0;bad=[]
for r in json.load(open(R/'data/baza.json')):
    if r['topic']!=3: continue
    for s in [st['formula'] for st in r['steps']]+[r['boardSummary']]:
        for f in re.findall(r'\$([^$]+)\$',s):
            for part in re.split(r'\\Rightarrow|\\to|;|, ',f):
                v=[]
                for q in part.split('='):
                    try: v.append(tex.parse(q.strip().rstrip('.,')))
                    except Exception: v.append(None)
                for a,b in zip(v,v[1:]):
                    if a is None or b is None or not (a-b).free_symbols: continue
                    d=a-b; S=sorted(d.free_symbols,key=str); good=True
                    for t in range(4):
                        sub={x:Rational(random.randint(200,900),random.randint(11,97)) for x in S}
                        try: good&=abs(N(d.subs(sub),30))<1e-18
                        except Exception: good=False
                    if good: ok+=1
                    else: bad.append((r['id'],part.strip()))
print('ayniyat:',ok); [print(*b) for b in bad]
