"""Kichik LaTeX -> SymPy o'qigich: javob variantlari va qadamlardagi sonli tengliklarni avtomatik tekshirish uchun."""

from sympy import *
import re
class Bad(Exception): pass
TOK=re.compile(r'\s+|\\[a-zA-Z]+|\\[,;! ]|\d+(?:(?:\{,\}|[.,])\d*(?:\(\d+\))|(?:\{,\}|[.,])\d+)?|.')
FN={'sin':sin,'cos':cos,'tg':tan,'tan':tan,'ctg':cot,'cot':cot,'arctg':atan,'arcctg':acot,'arcsin':asin,'arccos':acos,'ln':log,'lg':lambda x:log(x,10)}
SKIP={'\\left','\\right','\\,','\\;','\\!','\\ ','\\displaystyle','\\quad','\\bigl','\\bigr','\\Bigl','\\Bigr','\\big','\\Big','\\limits'}
def num(t):
    t=t.replace('{,}','.').replace(',','.')
    m=re.fullmatch(r'(\d+)\.(\d*)\((\d+)\)',t)
    if m:
        a,b,c=m.groups(); return Integer(a)+(Rational(int(b),10**len(b)) if b else 0)+Rational(int(c),(10**len(c)-1)*10**len(b))
    return Rational(t)
class P:
    def __init__(s,x):
        x=x.replace('\\dfrac','\\frac').replace('\\tfrac','\\frac').replace('−','-').replace('^\\circ','°').replace('^{\\circ}','°').replace('\\{','(').replace('\\}',')')
        s.t=[t for t in TOK.findall(x) if t.strip() and t not in SKIP]; s.i=0
    def pk(s): return s.t[s.i] if s.i<len(s.t) else None
    def nx(s):
        t=s.pk(); s.i+=1
        if t is None: raise Bad('end')
        return t
    def ex(s,c):
        if s.nx()!=c: raise Bad(c)
    def arg(s):
        if s.pk()=='{':
            s.nx(); v=s.expr(); s.ex('}'); return v
        t=s.pk()
        if t and re.fullmatch(r'\d{2,}',t): s.t[s.i:s.i+1]=[t[0],t[1:]]
        if s.pk() and re.fullmatch(r'\d',s.pk()): return num(s.nx())
        return s.atom()
    def expr(s):
        sg=1
        if s.pk() in('+','-'): sg=-1 if s.nx()=='-' else 1
        v=sg*s.term()
        while s.pk() in('+','-'):
            o=s.nx(); w=s.term(); v=v+w if o=='+' else v-w
        return v
    def term(s):
        v=s.imp()
        while s.pk() in('\\cdot','\\times',':','*','/','\\div'):
            o=s.nx(); sg=1
            if s.pk()=='-': s.nx(); sg=-1
            w=sg*s.imp(); v=v*w if o in('\\cdot','\\times','*') else v/w
        return v
    def st(s):
        t=s.pk()
        return t is not None and (t in('(','{','[') or t[0].isalnum() or t in('\\frac','\\sqrt','\\pi','\\log','\\alpha','\\beta','\\infty') or t[1:] in FN and t[0]=='\\' or (t=='|' and not s.ab))
    ab=0
    def imp(s):
        v=s.pw()
        while s.st(): v=v*s.pw()
        return v
    def pw(s):
        b=s.atom()
        while s.pk() in('^','°','!','%'):
            t=s.nx()
            if t=='°': b=b*pi/180
            elif t=='!': b=factorial(b)
            elif t=='%': b=b/100
            else:
                if s.pk()=='-': s.nx(); b=b**(-s.arg())
                else: b=b**s.arg()
        return b
    def atom(s):
        t=s.nx()
        if t[0].isdigit():
            v=num(t)
            if v.is_integer and s.pk()=='\\frac' and s.i:
                j=s.i; s.nx(); a=s.arg(); b=s.arg()
                if a.is_Integer and b.is_Integer and 0<a<b and '\\sqrt' not in s.t[j:s.i]: return v+a/b
                s.i=j
            return v
        if t in('(','{','['):
            v=s.expr(); s.ex({'(':')','{':'}','[':']'}[t]); return v
        if t=='|':
            s.ab+=1; v=s.expr(); s.ex('|'); s.ab-=1; return Abs(v)
        if t=='\\frac': a=s.arg(); b=s.arg(); return a/b
        if t=='\\sqrt':
            n=Integer(2)
            if s.pk()=='[': s.nx(); n=s.expr(); s.ex(']')
            a=s.arg()
            if a.is_number and a.is_negative and n%2: return -((-a)**(1/n))
            return a**(1/n)
        if t=='\\pi': return pi
        if t=='\\log' or t[1:] in FN and t[0]=='\\':
            e=None;b=None
            while s.pk() in('_','^'):
                if s.nx()=='_': b=s.arg()
                else:
                    if s.pk()=='-': raise Bad('inv')
                    e=s.arg()
            a=s.pw()
            while s.st() and s.pk() not in('(','{','[') and not(s.pk()[0]=='\\' and (s.pk()[1:] in FN or s.pk()=='\\log')): a=a*s.pw()
            v=log(a,b) if t=='\\log' else FN[t[1:]](a)
            return v**e if e is not None else v
        if t in('\\alpha','\\beta'): return Symbol(t[1:])
        if re.fullmatch('[a-zA-Z]',t):
            n=t
            if s.pk()=='_': s.nx(); n+='_'+str(s.arg())
            return Symbol(n)
        raise Bad(t)
def parse(x):
    p=P(x); v=p.expr()
    if p.pk() is not None: raise Bad(p.pk())
    return v
def same(a,b):
    try:
        d=N(a-b,40)
        return bool(abs(d)<Float('1e-25')*(1+abs(N(b,40))))
    except TypeError: return False
def chains(tex):
    """Faqat sonlardan iborat tenglik zanjirlarini tekshiradi -> (tekshirilgan, xato ro'yxati)"""
    ok=0;bad=[]
    tex=re.sub(r'\\begin\{.*?\}|\\end\{.*?\}|\\\\|&',';',tex)
    for part in re.split(r'\\Rightarrow|\\Leftrightarrow|\\to|\\quad|\\qquad|;|, |\\text\{[^}]*\}|\\ldots|\\dots',tex):
        if '=' not in part or re.search(r'\\ne|\\approx|\\equiv|[<>]|\\le|\\ge',part): continue
        vals=[]
        for side in part.split('='):
            try:
                if re.search(r'[A-Zf]\\?_?\w?\(',side) or 'text' in side: raise Bad('funksiya')
                dots='...' in side
                v=parse(side.strip().rstrip('.,'))
                if dots: v=None if v.free_symbols else ('~',v)
                vals.append(v if isinstance(v,tuple) or not v.free_symbols else None)
            except Exception: vals.append(None)
        k=[v for v in vals if v is not None]
        for a,b in zip(k,k[1:]):
            tol=isinstance(a,tuple) or isinstance(b,tuple)
            a=a[1] if isinstance(a,tuple) else a; b=b[1] if isinstance(b,tuple) else b
            if (tol and abs(N(a-b))<2e-3) or same(a,b): ok+=1
            else: bad.append(part.strip())
    return ok,bad

def approx(f):
    """"Taqriban" izohlarida yaxlitlangan tenglik belgisini \\approx ga almashtiradi"""
    p=f.split('='); 
    if len(p)<2: return f
    out=p[0]
    for a,b in zip(p,p[1:]):
        e='='
        try:
            u,v=parse(a.strip().split('\\approx')[-1].rstrip('.,')),parse(b.strip().split('\\approx')[0].rstrip('.,'))
            if not same(u,v) and abs(N(u-v))<=.006*abs(N(v))+1e-4: e='\\approx '
        except Exception: pass
        out+=e+b
    return out
