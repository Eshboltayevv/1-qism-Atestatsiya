#!/usr/bin/env python3
"""Yozilgan shart va variantlardagi raqamlarni PDF matn qatlami bilan solishtiradi (rasm ichidagi yozuvlar bundan mustasno)."""
import json,re,pathlib
from collections import Counter
R=pathlib.Path(__file__).resolve().parent.parent; raw={r['id']:r for r in json.load(open(R/'data/manba_indeksi.json'))}
f=lambda s:Counter(re.findall('[0-9]',s)); ort=[];kam=[]
for r in json.load(open(R/'data/baza.json')):
    a=raw[r['id']]; st=re.sub(r'\((Rasmda|rasmda)[^()]*(\([^()]*\)[^()]*)*\)','',r['statement'])
    A=f(a['rawStatement']+' '.join(a['rawOptions'])); B=f(st+' '.join(r['options']))
    if B-A: ort.append((r['id'],dict(B-A)))
    if A-B and not a['figure']: kam.append((r['id'],dict(A-B)))
print('Manbada yo‘q raqam qo‘shilgan yozuvlar:',ort or 'yo‘q'); print('Raqami tushib qolgan (rasmsiz) yozuvlar:',kam or 'yo‘q')
