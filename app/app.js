'use strict';
(()=>{
const DB=window.DB,$=(s,e=document)=>e.querySelector(s),app=$('#app'),BY=Object.fromEntries(DB.map((r,i)=>(r.i=i,[r.id,r])));
const MAVZU=['','Sonlar va amallar','EKUB va EKUK','Algebraik ifodalarni soddalashtirish','Qoldiqli bo‘lish, oxirgi raqamlar, maxsus teoremalar','Ko‘phadlar','Foizga doir matnli masalalar','Aralashmaga doir matnli masalalar','Ish va hovuzga doir masalalar','Harakatga doir matnli masalalar','Progressiyalar'];
const LBL={'8a12':'12 · devorlar','8a12-2':'12 · ishchilar'},num=r=>LBL[r.id]||String(r.printedNumber),sec=r=>r.section==='asosiy'?'Asosiy':'Vazifa';
const nom=r=>`${r.topic}-mavzu · ${sec(r)} · ${num(r)}`,joy=r=>`Kitob beti ${r.bookPage} · PDF ${r.pdfPage}`;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// ---------- xotira (brauzer ruxsat bermasa ham ilova ishlaydi) ----------
const mem={};const ls={get(k,d){try{const v=localStorage.getItem('my_'+k);return v?JSON.parse(v):(mem[k]??d)}catch(e){return mem[k]??d}},set(k,v){mem[k]=v;try{localStorage.setItem('my_'+k,JSON.stringify(v))}catch(e){}}};
let xt;const xabar=t=>{const x=$('#xabar');x.textContent=t;x.classList.add('on');clearTimeout(xt);xt=setTimeout(()=>x.classList.remove('on'),2400)};
// ---------- formulalar ----------
function kt(t,d){try{return katex.renderToString(t,{displayMode:d,throwOnError:false,strict:false,macros:{'\\tg':'\\operatorname{tg}','\\ctg':'\\operatorname{ctg}','\\arctg':'\\operatorname{arctg}'}})}catch(e){return esc(t)}}
function tx(s,big){return String(s||'').split(/(\$\$[\s\S]+?\$\$|\$[^$]+\$)/).map(p=>p.startsWith('$$')&&p.length>4?kt(p.slice(2,-2),true):p.startsWith('$')&&p.length>2?`<span class="sv">${kt((big?'\\displaystyle ':'')+p.slice(1,-1),false)}</span>`:esc(p)).join('').replace(/\ue024/g,'$')}
// ---------- qidiruv uchun moslashtirish ----------
const SUP={'⁰':0,'¹':1,'²':2,'³':3,'⁴':4,'⁵':5,'⁶':6,'⁷':7,'⁸':8,'⁹':9};
function norm(s){return String(s).replace(/[⁰¹²³⁴-⁹]+/g,m=>'^'+[...m].map(c=>SUP[c]).join('')).normalize('NFKC').toLowerCase()
 .replace(/[’‘ʻʼ`´'ʹ′]/g,'').replace(/ё/g,'yo').replace(/√/g,' sqrt ').replace(/[×·⋅∙*]/g,'*').replace(/÷/g,':').replace(/[−–—‑‐]/g,'-').replace(/\u00ad/g,'')
 .replace(/\{,\}/g,',').replace(/(\d),(?=[\d(])/g,'$1.').replace(/(\p{L})-(?=[\p{L}\d])/gu,'$1 ').replace(/(\d)-(?=\p{L})/gu,'$1 ').replace(/\s+/g,' ').trim()}
function detex(s){let p;s=String(s).replace(/\{,\}/g,'.').replace(/\$|\\left|\\right|\\displaystyle|\\,|\\;|\\bigl|\\bigr|\\ /g,'').replace(/\\(cdot|times)/g,'*').replace(/\\sqrt\[([^\]]*)\]/g,' $1 sqrt').replace(/\\sqrt/g,' sqrt ').replace(/\\cdots|\\ldots/g,'...').replace(/\\text\{([^}]*)\}/g,'$1').replace(/\\equiv/g,'≡').replace(/\\pmod/g,' mod ').replace(/\\overline/g,'');
 s=s.replace(/\\frac\s*(\d)(\d)/g,' $1/$2 ').replace(/\\frac\s*(\d)\s*\{/g,'\\frac{$1}{').replace(/\\frac\s*([a-zA-Z])/g,'\\frac{$1}');
 do{p=s;s=s.replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g,' $1/$2 ').replace(/\\frac\s*\{([^{}]*)\}\s*([a-zA-Z0-9])/g,' $1/$2 ').replace(/\^\{([^{}]*)\}/g,'^$1').replace(/(sqrt\s*)\{([^{}]*)\}/g,'$1($2)').replace(/_\{?([^{}\s])\}?/g,'$1')}while(p!==s);
 return s.replace(/\\([a-z]+)/g,' $1 ').replace(/[{}\\]/g,' ')}
const zip=s=>s.replace(/[\s(){}\[\],;|]/g,'');
DB.forEach(r=>{const st=norm(detex(r.statement));r.h={st,w:new Set(st.split(/[^\p{L}\d.]+/u)),op:norm(detex(r.options.join(' ; '))),tg:norm(r.tags.join(' ')+' '+detex(r.method)+' '+MAVZU[r.topic]),z:zip(st)+'|'+zip(norm(detex(r.options.join('|'))))};r.h.wl=[...r.h.w];r.h.tl=r.h.tg.split(/[^\p{L}\d]+/u)});
// ---------- so'rovni tahlil qilish ----------
function manzil(q,f){ // -> {page,pdf,topic,sec,n} yoki null
 let s=norm(q).replace(/[.,;]+$/,'').replace(/(\d)\s*(?:chi|inchi|nchi)\b/g,'$1').replace(/\b(misol|savol|masala|topshiriq|raqam|n)(i|ni|lar|da)?\b/g,' ').replace(/№/g,' ').replace(/\s+/g,' ').trim(),a={},m;
 const S=x=>/^v/.test(x)?'vazifa':'asosiy';
 if(m=s.match(/^pdf\s*(?:sahifa|bet)?\s*(\d{1,3})(?:\s*(?:sahifa|bet)\p{L}*)?(?:\s+(\d{1,2}))?$/u)){a={page:+m[1],pdf:true};if(m[2])a.n=+m[2]}
 else if(m=s.match(/^(?:kitob\s*)?(\d{1,3})\s*(?:bet|sahifa|b)\p{L}*(?:\s+(\d{1,2}))?$/u)||s.match(/^(?:kitob\s*)?bet\s*(\d{1,3})(?:\s+(\d{1,2}))?$/)){a={page:+m[1],pdf:false};if(m[2])a.n=+m[2]}
 else if(m=s.match(/^(\d{1,2})\s*mavzu(?:\s*(asosiy|vazifa|a|v)\p{L}*)?(?:\s+(\d{1,2}))?$/u)){a={topic:+m[1]};if(m[2])a.sec=S(m[2]);if(m[3])a.n=+m[3]}
 else if(m=s.match(/^(\d{1,2})\s*(asosiy|vazifa|a|v)\p{L}*\s*(\d{1,2})?$/u)){a={topic:+m[1],sec:S(m[2])};if(m[3])a.n=+m[3]}
 else if(m=s.match(/^(\d{1,3})\s+(\d{1,2})$/)){a={page:+m[1],pdf:f.rej==='pdf',n:+m[2]}}
 else if(m=s.match(/^(\d{1,2})$/)){a={n:+m[1],faqat:true}}
 else if(s)return null;
 if(f.t&&a.topic==null)a.topic=+f.t;if(f.s&&!a.sec)a.sec=f.s;if(f.n&&a.n==null)a.n=+f.n;
 return Object.keys(a).length?a:null}
const mos=(r,a)=>(a.page==null||(a.pdf?r.pdfPage:r.bookPage)===a.page||(a.pdf&&(r.parts||[]).some(p=>p.pdfPage===a.page)&&a.n!=null))&&(a.topic==null||r.topic===a.topic)&&(!a.sec||r.section===a.sec)&&(a.n==null||r.printedNumber===a.n);
function qidir(q,f){
 const a=manzil(q,f);
 if(a){let L=DB.filter(r=>mos(r,a));const o={L,a,aniq:!!(a.n!=null&&(a.page!=null||a.topic!=null&&a.sec))};
  if(!L.length){const b={...a};delete b.n;const D=a.n!=null&&!a.faqat?DB.filter(r=>mos(r,b)):[];
   if(D.length){const k=[...D.filter(r=>r.printedNumber<a.n).slice(-1),...D.filter(r=>r.printedNumber>a.n).slice(0,1)];
    const kitobda=a.topic===2&&a.sec==='vazifa'&&a.n===13||a.page===(a.pdf?20:19)&&a.n===13;
    o.xabar=kitobda?'2-mavzu vazifasida 13-raqam yo‘q: kitobda 12 dan keyin birdan 14 kelgan. Yonidagi savollar:':`Bu yerda ${a.n}-raqamli misol yo‘q. Yaqin savollar:`;o.L=k}
   else o.xabar=a.page!=null?`${a.pdf?'PDF '+a.page+'-sahifasida':'Kitobning '+a.page+'-betida'} misol topilmadi. Mashqlar kitobning 3–100-betlarida (PDF 4–101).`:'Bunday manzilda misol topilmadi.';o.aniq=false}
  return o}
 const s=norm(q),z=zip(s),W=s.split(/[^\p{L}\d.^/]+/u).filter(Boolean),L=[];
 for(const r of DB){if(f.t&&r.topic!==+f.t||f.s&&r.section!==f.s||f.n&&r.printedNumber!==+f.n)continue;
  let sc=0,all=true;if(z.length>2&&r.h.z.includes(z))sc+=60;
  for(const w of W){let b=0;if(r.h.w.has(w))b=w.length===1?4:9;else if(w.length>2&&r.h.wl.some(x=>x.startsWith(w)))b=6;else if(r.h.tl.some(x=>x===w||w.length>2&&x.startsWith(w)))b=4;else if(w.length>1&&(r.h.z.includes(w)||r.h.op.includes(w)))b=3;if(!b)all=false;sc+=b}
  if(sc>=60||all&&W.length)L.push([sc,r])}
 L.sort((x,y)=>y[0]-x[0]||x[1].i-y[1].i);
 return{L:L.map(x=>x[1]),matn:true}}
// ---------- bosh sahifa ----------
const qisqa=r=>{let s=r.statement.replace(/\$\$/g,'$');if(s.length<=190)return s;let k=190;const n=(s.slice(0,k).match(/\$/g)||[]).length;if(n%2)k=s.indexOf('$',k)+1||s.length;else k=s.lastIndexOf(' ',k);return s.slice(0,k)+' …'};
const belgi=r=>`<span class="st ${r.solutionStatus==='Tekshirildi'?'ok':'bad'}">${esc(r.solutionStatus)}</span>`;
const karta=r=>`<a class="res" href="#/m/${r.id}"><span class="th"><img loading="lazy" src="${r.crop}" alt="${esc(nom(r))} — kitobdagi ko‘rinishi"></span><span><h3>${esc(nom(r))}</h3><span class="meta">${joy(r)} · ${belgi(r)}</span><p>${tx(qisqa(r))}</p></span></a>`;
const par=()=>Object.fromEntries(new URLSearchParams((location.hash.split('?')[1]||'')));
function bosh(){const f=par();ls.set('qidiruv',location.hash);
 app.innerHTML=`<h1>Qaysi misol kerak?</h1><form class="qbox yop" id="qf"><input id="q" type="search" autocomplete="off" aria-label="Qidiruv" placeholder="19-bet 12" value="${esc(f.q||'')}"><button class="pri">Topish</button></form>
 <div class="filt"><label>Ikki son yozilganda<select id="rej"><option value="">Kitob beti</option><option value="pdf">PDF sahifasi</option></select></label><label class="t">Mavzu<select id="t"><option value="">Hammasi</option>${MAVZU.slice(1).map((m,i)=>`<option value="${i+1}">${i+1}. ${m}</option>`).join('')}</select></label><label>Bo‘lim<select id="s"><option value="">Hammasi</option><option value="asosiy">Asosiy</option><option value="vazifa">Vazifa</option></select></label><label>Misol raqami<input id="n" type="number" min="1" max="31" value="${esc(f.n||'')}"></label><button type="button" id="toz">Tozalash</button></div>
 <div class="ex">Masalan: ${['19-bet 12','PDF 20 12','2 v 12','EKUB k f','Dilshod devor'].map(x=>`<button type="button" data-q="${x}">${x}</button>`).join('')}</div><div id="nat"></div>`;
 $('#rej').value=f.rej||'';$('#t').value=f.t||'';$('#s').value=f.s||'';
 const yoz=()=>{const p=new URLSearchParams();for(const k of['q','rej','t','s','n']){const v=$('#'+k).value.trim();if(v)p.set(k,v)}const h='#/'+(p.size??[...p].length?'?'+p:'');history.replaceState(null,'',h==='#/?'?'#/':h);ls.set('qidiruv',location.hash);chiz()};
 let kop=40;const chiz=()=>{const f=par(),N=$('#nat');if(!f.q&&!f.t&&!f.s&&!f.n){const Y=ls.get('yaqin',[]).map(i=>BY[i]).filter(Boolean);N.innerHTML=Y.length?`<h2>Yaqinda ko‘rilganlar</h2>${Y.slice(0,8).map(karta).join('')}`:'';return}
  const o=qidir(f.q||'',f);let h=o.xabar?`<p class="note">${esc(o.xabar)}</p>`:'';
  if(!o.L.length&&!o.xabar)h+='<p class="note">Hech narsa topilmadi. Bet va raqamni yozing (masalan, 19-bet 12) yoki shartdagi bir-ikki so‘zni kiriting.</p>';
  if(o.L.length){if(!o.xabar)h+=`<p class="meta">${o.L.length} ta misol topildi</p>`;
   const Q=o.L.slice(0,o.matn?kop:600);if(o.matn)h+=Q.map(karta).join('');else{let g='';for(const r of Q){const k=`${r.topic}. ${MAVZU[r.topic]} — ${sec(r)}`;if(k!==g){h+=`<h2>${esc(k)}</h2>`;g=k}h+=karta(r)}}
   if(Q.length<o.L.length)h+=`<button id="yana">Yana ko‘rsatish (${o.L.length-Q.length})</button>`}
  N.innerHTML=h;const y=$('#yana');if(y)y.onclick=()=>{kop+=40;chiz()}};
 let tm;$('#q').oninput=()=>{clearTimeout(tm);kop=40;tm=setTimeout(yoz,140)};for(const k of['rej','t','s','n'])$('#'+k).oninput=yoz;
 $('#toz').onclick=()=>{for(const k of['q','rej','t','s','n'])$('#'+k).value='';yoz();$('#q').focus()};
 $('#qf').onsubmit=e=>{e.preventDefault();clearTimeout(tm);yoz();const f=par(),o=qidir(f.q||'',f);if(o.aniq&&o.L.length===1)location.hash='#/m/'+o.L[0].id;else if(o.L.length)$('#nat').scrollIntoView({behavior:'smooth',block:'start'})};
 app.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{$('#q').value=b.dataset.q;yoz()});chiz();if(innerWidth>820&&!f.q)$('#q').focus({preventScroll:true})}
// ---------- misol sahifasi ----------
let H={};
function misol(id){const r=BY[id];if(!r){app.innerHTML='<p class="note">Bunday misol yo‘q. <a href="#/">Qidiruvga qaytish</a></p>';return}
 if(H.id!==id)H={id,k:0,akt:0,ish:false,jav:false,tek:false,neg:{},z:0};
 ls.set('yaqin',[id,...ls.get('yaqin',[]).filter(x=>x!==id)].slice(0,20));
 const o=DB[r.i-1],k=DB[r.i+1],q=ls.get('qidiruv','#/');
 app.innerHTML=`<div class="bar tepa"><a class="btn yop" href="${esc(q)}">‹ Qidiruvga</a><button id="old" ${o?'':'disabled'}>‹ Oldingi</button><button id="kel" ${k?'':'disabled'}>Keyingi ›</button><button id="saq" class="yop"></button><button id="hav" class="yop">Havolani nusxalash</button><button id="dos" class="yop">Doskada ko‘rsatish</button><button id="ch1" class="yop">Yechimsiz chop etish</button><button id="ch2" class="yop">Yechimli chop etish</button><button id="dosx" class="faqat-doska">Doskadan chiqish</button></div>
 <h1>${esc(nom(r))}</h1><p class="meta yop">${esc(MAVZU[r.topic])} · ${joy(r)}${r.parts?' · keyingi ustunda davom etgan':''} · ${belgi(r)} · <a href="#/kitob/${r.pdfPage}">betni ochish</a></p>
 <div class="mis"><section class="sav" aria-label="Savol"><div class="rasm" id="rs"><img src="${r.crop}" alt="Kitobdagi asl savol: ${esc(nom(r))}"></div><div class="zoom"><button id="zm" aria-label="Kichraytirish">−</button><button id="zp" aria-label="Kattalashtirish">+</button></div>
 <details><summary>Shart matn ko‘rinishida</summary><p>${tx(r.statement)}</p><ol class="var">${r.options.map((v,i)=>`<li>${'ABCD'[i]}) ${tx(v)}</li>`).join('')}</ol></details></section><section id="yech" aria-label="Yechim"></section></div>`;
 const zoom=()=>{const im=$('#rs img');$('#rs').classList.toggle('z',H.z>0);im.style.width=H.z?100+H.z*35+'%':''};zoom();$('#zp').onclick=()=>{H.z=Math.min(8,H.z+1);zoom()};$('#zm').onclick=()=>{H.z=Math.max(0,H.z-1);zoom()};
 const sq=()=>$('#saq').textContent=ls.get('saqlangan',[]).includes(id)?'Saqlangan ✓':'Saqlash';sq();
 $('#saq').onclick=()=>{let S=ls.get('saqlangan',[]);const b=S.includes(id);ls.set('saqlangan',b?S.filter(x=>x!==id):[id,...S]);sq();xabar(b?'Saqlanganlardan olindi':'Saqlandi')};
 $('#hav').onclick=async()=>{const u=location.href;let ok=false;try{await navigator.clipboard.writeText(u);ok=true}catch(e){const t=document.createElement('textarea');t.value=u;document.body.append(t);t.select();try{ok=document.execCommand('copy')}catch(e){}t.remove()}xabar(ok?'Havola nusxalandi':'Nusxalab bo‘lmadi, manzil qatoridan oling')};
 if(o)$('#old').onclick=()=>location.hash='#/m/'+o.id;if(k)$('#kel').onclick=()=>location.hash='#/m/'+k.id;
 $('#dos').onclick=()=>doska(true);$('#dosx').onclick=()=>doska(false);$('#ch1').onclick=()=>chop(r,false);$('#ch2').onclick=()=>chop(r,true);yech(r)}
function doska(b){$('#xabar').classList.remove('on');document.body.classList.toggle('doska',b);if(b){H.k=0;H.akt=0;H.jav=false;H.tek=false;H.ish=false;H.neg={}}if(BY[H.id])yech(BY[H.id]);scrollTo(0,0)}
function javob(r){const b=r.correctOption;return`<div class="jav ${b?'':'sh'}"><b class="j">${b?`Javob: ${b}) `:'Natija: '}${tx(r.result)}</b>${r.solutionStatus!=='Tekshirildi'?`<p>${b?'Bu misol ustoz ko‘rigini talab qiladi.':'Variantlardan harf tanlanmadi.'}</p>`:''}</div>`}
function yech(r,suril){const Y=$('#yech'),n=r.steps.length;
 Y.innerHTML=`${r.reviewNote?`<p class="note yop"><b>Izoh.</b> ${tx(r.reviewNote)}</p>`:''}<div class="blk"><h3>Nima berilgan, nima topiladi?</h3><p>${tx(r.given)}</p></div>
 <div class="bar"><button id="b1" aria-expanded="${H.ish}">Ishora</button><button id="b2" class="pri" ${H.k>=n&&H.jav?'disabled':''}>${H.k>=n?'Javobni ko‘rsat':'Keyingi qadam'}</button><button id="b3">Hammasini ko‘rsat</button><button id="b4" ${H.jav||H.k?'':'disabled'}>Javobni yashir</button><button id="b5" aria-expanded="${H.tek}">Tekshirish</button></div>
 ${H.ish?`<div class="blk"><h3>Ishora</h3><p>${tx(r.hint)}</p></div>`:''}
 <div class="chip" role="group" aria-label="Qadamni tanlash"><span class="meta">Qadam:</span>${r.steps.map((s,i)=>`<button data-s="${i+1}" class="${H.akt===i+1?'on':i<H.k?'och':''}" ${H.akt===i+1?'aria-current="step"':''}>${i+1}</button>`).join('')}</div>
 ${H.k?`<p class="meta"><b>Usul.</b> ${tx(r.method)}</p>`:''}
 <ol class="qad">${r.steps.slice(0,H.k).map((s,i)=>`<li class="${H.akt===i+1?'akt':''}" id="q${i+1}"><button class="n" data-s="${i+1}">${i+1}-qadam</button><div class="f">${tx(s.formula,true)}</div><p>${tx(s.explanation)}</p><button class="nega" data-n="${i}" aria-expanded="${!!H.neg[i]}">Nega?</button>${H.neg[i]?`<div class="izoh">${tx(s.why)}${s.simpler?`<p>${tx(s.simpler)}</p>`:''}</div>`:''}</li>`).join('')}</ol>
 ${H.jav?javob(r)+`<div class="blk"><h3>Adashish mumkin bo‘lgan joy</h3><p>${tx(r.commonMistake)}</p></div><div class="blk"><h3>Doskada</h3><p>${tx(r.boardSummary)}</p></div>${r.alternative?`<div class="blk"><h3>Boshqa usul</h3><p>${tx(r.alternative)}</p></div>`:''}`:''}
 ${H.tek?`<div class="blk" id="tk"><h3>Tekshirish</h3><p>${tx(r.check)}</p><p class="tek yop">${esc(r.verificationMethod)}</p></div>`:''}`;
 const Q=(s,f)=>{const e=$(s,Y);if(e)e.onclick=f};
 Q('#b1',()=>{H.ish=!H.ish;yech(r)});
 Q('#b2',()=>{if(H.akt<H.k)H.akt++;else if(H.k<n){H.k++;H.akt=H.k}else H.jav=true;yech(r,true)});
 Q('#b3',()=>{H.k=n;H.akt=n;H.jav=true;yech(r)});Q('#b4',()=>{H.k=0;H.akt=0;H.jav=false;H.tek=false;H.neg={};yech(r)});
 Q('#b5',()=>{H.tek=!H.tek;yech(r);if(H.tek)$('#tk').scrollIntoView({block:'nearest'})});
 Y.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{const s=+b.dataset.s;H.k=Math.max(s,H.k);H.akt=s;if(b.closest('.chip')&&s<H.k&&!H.jav)H.k=s;yech(r,true)});
 Y.querySelectorAll('[data-n]').forEach(b=>b.onclick=()=>{const i=+b.dataset.n;H.neg[i]=!H.neg[i];H.akt=i+1;yech(r)});
 if(suril){const e=H.jav?$('.jav'):$('#q'+H.akt);if(e)e.scrollIntoView({behavior:'smooth',block:'nearest'})}}
async function chop(r,y){const C=$('#chop');C.innerHTML=`<h1>${esc(nom(r))}</h1><p>${joy(r)}</p><img src="${r.crop}" alt="">${y?`<h2>Berilgan</h2><p>${tx(r.given)}</p><h2>Yechim</h2>${r.steps.map((s,i)=>`<div class="q"><p><b>${i+1}.</b> ${tx(s.formula,true)}</p><p>${tx(s.explanation)}</p></div>`).join('')}<div class="q">${javob(r)}</div><h2>Tekshirish</h2><p>${tx(r.check)}</p><h2>Doskada</h2><p>${tx(r.boardSummary)}</p>${r.reviewNote?`<h2>Izoh</h2><p>${tx(r.reviewNote)}</p>`:''}`:'<h2>Yechim</h2>'+'<div class="chiz"></div>'.repeat(12)}`;
 const im=$('img',C);if(!im.complete)await new Promise(ok=>{im.onload=im.onerror=ok});if(!im.naturalWidth)im.outerHTML=`<p>${tx(r.statement)}</p><p>${r.options.map((v,i)=>`${'ABCD'[i]}) ${tx(v)}`).join('<br>')}</p>`;print()}
// ---------- kitobdan tanlash ----------
function kitob(p){p=Math.min(101,Math.max(4,+p||4));const B=[];DB.forEach(r=>(r.parts||[{pdfPage:r.pdfPage,bbox:r.bbox}]).forEach(q=>{if(q.pdfPage===p)B.push([r,q.bbox])}));
 app.innerHTML=`<h1>Kitobdan tanlash</h1><div class="bar"><button id="bo" ${p>4?'':'disabled'}>‹ Oldingi bet</button><button id="bk" ${p<101?'':'disabled'}>Keyingi bet ›</button><label class="meta">Kitob beti <input id="bn" type="number" min="3" max="100" value="${p-1}" style="width:90px"></label><label class="meta">PDF <input id="pn" type="number" min="4" max="101" value="${p}" style="width:90px"></label><select id="mz" aria-label="Bo‘limga o‘tish"><option value="">Bo‘limga o‘tish</option>${[...new Map(DB.map(r=>[r.topic+r.section,r])).values()].map(r=>`<option value="${r.pdfPage}">${r.topic}. ${MAVZU[r.topic]} — ${sec(r)}</option>`).join('')}</select></div><p class="meta">Savol ustiga bosing — yechimi ochiladi.</p>
 <div class="bet"><img src="bet/${p}.png" width="1012" height="1431" alt="Kitobning ${p-1}-beti">${B.map(([r,b])=>`<a href="#/m/${r.id}" aria-label="${esc(nom(r))}" title="${esc(nom(r))}" style="left:${b[0]/5.9528}%;top:${b[1]/8.4189}%;width:${(b[2]-b[0])/5.9528}%;height:${(b[3]-b[1])/8.4189}%"></a>`).join('')}</div>`;
 const g=x=>location.hash='#/kitob/'+x;$('#bo').onclick=()=>g(p-1);$('#bk').onclick=()=>g(p+1);$('#bn').onchange=e=>g(+e.target.value+1);$('#pn').onchange=e=>g(e.target.value);$('#mz').onchange=e=>e.target.value&&g(e.target.value)}
function saqlangan(){const S=ls.get('saqlangan',[]).map(i=>BY[i]).filter(Boolean);app.innerHTML=`<h1>Saqlanganlar</h1>${S.length?S.map(karta).join(''):'<p>Hozircha bo‘sh. Misol sahifasidagi “Saqlash” tugmasini bosing.</p>'}`}
function holat(){const G={};DB.forEach(r=>{const g=G[r.topic+r.section]??={r,j:0,t:0,q:0};g.j++;r.solutionStatus==='Tekshirildi'?g.t++:g.q++});const V=Object.values(G),R=DB.filter(r=>r.solutionStatus!=='Tekshirildi'),I=DB.filter(r=>r.solutionStatus==='Tekshirildi'&&r.reviewNote);
 app.innerHTML=`<h1>Holat</h1><p>Jami ${DB.length} ta misol. Yechimi bor: ${DB.filter(r=>r.steps.length).length}. Tekshirildi: ${DB.length-R.length}. Qayta ko‘rish kerak: ${R.length}.</p><div class="jadval"><table><tr><th>Mavzu</th><th>Bo‘lim</th><th class="r">Jami</th><th class="r">Tekshirildi</th><th class="r">Qayta ko‘rish</th></tr>${V.map(g=>`<tr><td>${g.r.topic}. ${MAVZU[g.r.topic]}</td><td>${sec(g.r)}</td><td class="r">${g.j}</td><td class="r">${g.t}</td><td class="r">${g.q||''}</td></tr>`).join('')}</table></div>
 <h2>Ustoz ko‘rigini talab qiladigan misollar</h2>${R.map(r=>`<p><a href="#/m/${r.id}">${esc(nom(r))}</a> (${r.bookPage}-bet). ${tx(r.reviewNote)}</p>`).join('')}<h2>Shart bo‘yicha izohi bor misollar</h2>${I.map(r=>`<p><a href="#/m/${r.id}">${esc(nom(r))}</a> (${r.bookPage}-bet). ${tx(r.reviewNote)}</p>`).join('')}`}
// ---------- yo'naltirish ----------
function yol(){const h=location.hash.split('?')[0],m=h.match(/^#\/(m|kitob|saqlangan|holat)\/?(.*)$/);if(!m||m[1]!=='m')document.body.classList.remove('doska');
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')===(m&&m[1]==='kitob'?'#/kitob/4':m&&m[1]!=='m'?'#/'+m[1]:m?'':'#/')));
 if(!m)bosh();else if(m[1]==='m')misol(decodeURIComponent(m[2]));else if(m[1]==='kitob')kitob(m[2]);else if(m[1]==='saqlangan')saqlangan();else holat();
 document.title=(m&&m[1]==='m'&&BY[m[2]]?nom(BY[m[2]])+' — ':'')+'Misol yechimi';if(!m||m[1]!=='m'||H.id!==yol.o)scrollTo(0,0);yol.o=H.id}
addEventListener('hashchange',yol);
addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)||e.ctrlKey||e.altKey||e.metaKey||!location.hash.startsWith('#/m/'))return;const b=s=>{const x=$(s);if(x&&!x.disabled){e.preventDefault();x.click()}};
 if(e.key==='Escape'&&document.body.classList.contains('doska'))doska(false);else if(e.key==='ArrowRight'||e.key==='PageDown')b('#b2');else if(e.key==='ArrowLeft'||e.key==='PageUp'){if(H.jav)H.jav=false;else if(H.k){H.k--;H.akt=H.k}else return;e.preventDefault();yech(BY[H.id],true)}});
// ---------- kitob rasmlari yo‘q nusxa (GitHub) ----------
addEventListener('error',e=>{const im=e.target;if(!im||im.tagName!=='IMG')return;const th=im.closest('.th'),rs=im.closest('#rs'),bt=im.closest('.bet');
 if(th)th.classList.add('rasmsiz');
 else if(rs){const s=rs.parentNode,f=(BY[H.id]||{}).figure;rs.textContent=f?'Bu misolda kitobdagi chizma bor, u ushbu nusxaga kiritilmagan.':'Kitobdagi asl rasm ushbu nusxaga kiritilmagan.';rs.className='rasmyoq';$('.zoom',s).remove();$('details',s).open=true}
 else if(bt){bt.className='';im.remove();bt.prepend('Kitob sahifalari ushbu nusxaga kiritilmagan. Shu betdagi misollar:');bt.querySelectorAll('a').forEach(a=>{a.removeAttribute('style');a.className='betq';a.textContent=a.title})}},true);
window.MY={qidir,norm,BY};yol()})();
