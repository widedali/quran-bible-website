"""PART 4: THE WEBSITE. It shows the search (search.py) and the answers (answer.py).

Run:  python chatbot.py    then open http://localhost:8765
"""
import argparse
import csv
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# The other programs (compare.py, measure.py, prepare_training.py) take these names from here.
from answer import (ASK_ONE, EVIDENCE, INSTRUCTION, RULES, Library,  # noqa: F401
                    generate)
from search import METHODS, PROPHETS, OllamaError


def read_results(name="results_compare.csv"):
    """The rows of the results file. LibreOffice can save it with ; or a tab."""
    if not os.path.exists(name):
        return []
    with open(name, encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        f.seek(0)
        rows = list(csv.DictReader(f, delimiter=max(",;\t", key=first.count)))
    for r in rows:
        r.pop(None, None)
        r["mark"] = (r.get("mark") or "").strip().lower()
    return rows


PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Quran and Bible study</title>
<style>
:root{--ink:#1b2927;--soft:#566764;--line:#d3dddb;--page:#f5f8f7;--card:#fff;--q:#0b6656;--b:#7b4a10;--field:#8fa5a1}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:17px/1.65 system-ui,"Noto Sans Arabic",sans-serif}
header{background:var(--ink);color:#fff}.bar{max-width:1040px;margin:auto;padding:12px 18px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 26px}
.name{font-weight:700;font-size:19px;margin-right:auto}nav{display:flex;flex-wrap:wrap;gap:4px}nav a{color:#d8e6e3;text-decoration:none;padding:7px 12px;border-radius:7px}
nav a:hover{background:#ffffff1f}nav a[aria-current]{background:#fff;color:var(--ink);font-weight:600}
main{max-width:1040px;margin:auto;padding:30px 18px 90px}h1{font-size:27px;line-height:1.25;margin:0 0 6px}h2{font-size:18px;margin:26px 0 8px}h3{font-size:15px;margin:18px 0 6px}details{margin:12px 0}summary{cursor:pointer;color:var(--q);font-size:15px}.book{border-top:4px solid var(--q);margin-top:14px;min-width:0}.book.bible{border-color:var(--b)}.alone{background:#f0f0ee}p{margin:6px 0;max-width:72ch}
.soft{color:var(--soft);font-size:15px}[hidden]{display:none!important}
form,.row{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}input{flex:1 1 260px;min-width:0}
input,select,button{font:inherit;color:inherit;padding:10px 14px;border:1px solid var(--field);border-radius:8px;background:var(--card)}select{max-width:100%}
button{cursor:pointer}.main{background:var(--q);border-color:var(--q);color:#fff}button:disabled{opacity:.55}
.small{padding:3px 11px;font-size:15px;margin:6px 0 0}:focus-visible{outline:3px solid #62b5a6;outline-offset:2px}
.turn{border-top:2px solid var(--ink);margin-top:30px;padding-top:14px}.ask{font-weight:650;max-width:none}
.ai{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;white-space:pre-wrap}
.warn{background:#fff0d3;border:1px solid #dfb355;border-radius:8px;padding:8px 14px;margin:8px 0}
.item{padding:9px 0;border-bottom:1px solid var(--line)}.text{white-space:pre-wrap;overflow-wrap:anywhere}.text[lang=ar]{font-family:Amiri,"Noto Naskh Arabic","Traditional Arabic",serif;font-size:21px;line-height:1.95}
.ref{font-size:14px;font-weight:650;color:var(--b);display:block}.quran .ref{color:var(--q)}
.opt{display:flex;align-items:center;gap:7px;font-size:15px;margin-right:14px}.opt input{flex:none;width:17px;height:17px}.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:0 34px}
.list{display:flex;flex-wrap:wrap;gap:8px}.list button{padding:5px 11px;font-size:15px}a{color:var(--q);overflow-wrap:anywhere}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;background:var(--card)}th,td{border:1px solid var(--line);padding:7px 10px;text-align:start;vertical-align:top}th{background:#e8efed}td.n{font-variant-numeric:tabular-nums;text-align:end}
.mark{display:inline-block;font-size:14px;font-weight:600;padding:1px 9px;border-radius:6px;border:1px solid var(--field)}.mark.ok{background:#dff1e8;border-color:#2f8a63}.mark.no{background:#fbe3de;border-color:#b9543f}.who summary .mark{color:var(--ink);margin-inline-end:6px;font-weight:600}.who summary b{font-weight:500;color:var(--ink);margin-inline-end:10px}
.from{border:0;margin:0;padding:0;display:flex;flex-wrap:wrap;align-items:center;gap:4px 0;flex-basis:100%}.from legend{float:left;font-size:15px;font-weight:600;margin-right:14px;padding:0}
.who{border-bottom:1px solid var(--line);margin:0;padding:7px 0}.who summary{font-size:16px;font-weight:600}.who summary span{font-weight:400;color:var(--soft);font-size:14px}.who .ai{margin:8px 0}.who .text{max-height:300px;overflow:auto;border:1px solid var(--line);border-radius:8px;background:var(--card);padding:10px 14px;margin:6px 0}.list button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}.qs button{border:0;background:none;color:var(--q);text-align:start;padding:5px 0;display:block}.qs button:hover{text-decoration:underline}.qs[dir=rtl]{text-align:right}.qs[dir=rtl] button{width:100%}
</style></head><body><header><div class="bar"><span class="name">Quran and Bible study</span><nav aria-label="Pages">
<a href="#ask">Ask</a><a href="#versus">Our system / Qwen</a><a href="#compare">Compare</a><a href="#prophets">Prophets</a><a href="#read">Read</a><a href="#results">Results</a><a href="#sources">Sources</a></nav></div></header><main>
<section id="ask"><h1>Ask a question</h1><p class="soft">The verses and commentaries are copied from the database. The short answer uses the verses, and the AI chooses a verse as proof. Click the name of a commentator to see what he says. Only the boxes marked “Written by AI” are written by the model, and they can be wrong.</p>
<form id="f"><input id="q" dir="auto" aria-label="Your question" placeholder="Ask in English or Arabic" autocomplete="off" required><button class="main">Ask</button><fieldset class="from"><legend>Answer from</legend><label class="opt"><input type="radio" name="from" value="both" checked> Both books</label><label class="opt"><input type="radio" name="from" value="quran"> Quran</label><label class="opt"><input type="radio" name="from" value="bible"> Bible</label></fieldset><label class="opt"><input type="checkbox" id="alone"> Also show the model alone (Ollama, no database)</label></form><div id="ex" hidden><p class="soft">Or choose a subject to see example questions:</p><div class="list" id="exg"></div><div class="qs" id="exq"></div></div><div id="out" aria-live="polite"></div></section>
<section id="versus" hidden><h1>Our system and Qwen alone</h1><p class="soft">Both use the same AI model, <span class="mod"></span>. Our system first finds the verses in our database and gives them to the model. “Alone” means that the model answers from its memory, without the database.</p>
<h2>Try a question</h2><form id="vf"><input id="vq" dir="auto" aria-label="Your question to compare" placeholder="For example: who makes the golden calf?" autocomplete="off" required><button class="main">Compare</button><fieldset class="from"><legend>Answer from</legend><label class="opt"><input type="radio" name="vfrom" value="quran" checked> Quran</label><label class="opt"><input type="radio" name="vfrom" value="bible"> Bible</label></fieldset></form><div id="vout" aria-live="polite"></div>
<h2>Results of the final test</h2><div id="vres"></div></section>
<section id="compare" hidden><h1>The Quran and the Bible, side by side</h1><p class="soft">The verses are copied from the database. The short notes are drafts and need a specialist's check. A few verses are not the whole teaching of a religion, and believers of the same religion can explain them differently.</p><div id="clist"></div><div id="cout"></div></section>
<section id="prophets" hidden><h1>Prophet stories</h1><p class="soft">The program looks for each name in the Arabic Quran and in the English Bible, and joins verses that are close together. Another person can have the same name, and a story can also continue in verses without the name.</p><div class="list" id="plist"></div><div id="pout"></div></section>
<section id="read" hidden><h1>Read the texts</h1><div class="row"><select id="rs" aria-label="Scripture"><option value="quran">Quran</option><option value="bible">Bible</option></select><select id="rb" aria-label="Book or surah"></select><select id="rc" aria-label="Chapter"></select></div><div id="rout"></div></section>
<section id="results" hidden><h1>Results of the comparison</h1><p><select id="rf" aria-label="Test"><option value="old">First test: Joseph and Noah</option><option value="new">Final test: principles and prophets</option></select></p><div id="tout"></div></section>
<section id="sources" hidden><h1>Sources in the database</h1><div id="sout"></div></section></main><script>
const $=i=>document.getElementById(i),pages=['ask','versus','compare','prophets','read','results','sources'];
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!==undefined){e.textContent=x;e.dir='auto'}return e}
async function get(u,o){const r=await fetch(u,o),j=await r.json();if(j.error)throw Error(j.error);return j}
function text(x){const e=el('div','text',x);e.tabIndex=x.length>900?0:-1;if(/^[^A-Za-z]*[\u0600-\u06ff]/.test(x))e.lang='ar';return e}
function button(x,f,c){const b=el('button',c||'',x);b.type='button';b.onclick=async()=>{b.disabled=true;try{await f(b)}catch(e){b.after(el('div','warn',e.message))}b.disabled=false};return b}
function items(d,list,cls,study){for(const v of list){const i=el('div','item '+(v.scripture||cls||''));i.append(el('span','ref',(v.author?v.author+', ':'')+v.reference),text(v.text));
if(v.id)i.append(button('Show full commentary',async b=>{const r=await get('/full?id='+v.id);b.replaceWith(el('span','ref','Full commentary'),text(r.text))},'small'));
if(study)i.append(button('Commentaries on this verse',async b=>{const r=await get('/on?s='+cls+'&b='+v.book+'&c='+v.chapter+'&v='+v.verse),w=r.length?names(r):el('p','soft','No commentary for this verse in the database.');b.replaceWith(w)},'small'));d.append(i)}}
function who(list,q,lang){const w=el('div');for(const c of list){const f=el('details','who'),h=el('summary','',c.author+' ');h.append(el('span','',c.reference));f.append(h);let done=false;f.ontoggle=async()=>{if(!f.open||done)return;done=true;const p=el('p','soft','Reading his text…');f.append(p);
try{const r=await get('/summary',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:c.id,text:c.text,question:q,lang})});p.textContent='Short summary. Written by AI ('+r.model+') from his text';f.append(el('div','ai',r.summary||'The AI could not summarize this text.'));warn(f,r.warnings)}catch(e){p.remove();f.append(el('div','warn',e.message))}
f.append(button('Read his own words',async b=>{const r=await get('/full?id='+c.id);b.replaceWith(el('span','ref','Copied from the database'),text(r.text))},'small'))};w.append(f)}return w}
function names(l){const w=el('div'),g=new Map();for(const x of l)g.set(x.author,[...(g.get(x.author)||[]),x]);w.append(el('p','soft',g.size+' commentators. Click a name to read.'));for(const[a,x]of g){const f=el('details','who');f.append(el('summary','',a));for(const y of x)f.append(el('span','ref',y.reference),text(y.text));w.append(f)}return w}
function warn(d,w){for(const x of w)d.append(el('div','warn',x))}
async function both(t,s,b,c,f,l,study){t.replaceChildren(el('p','soft','Loading…'));const u='/read?s='+s+'&b='+b+'&c='+c+'&f='+f+'&l='+l,[a,e]=await Promise.all([get(u+'&lang=ar'),get(u+'&lang=en')]);const g=el('div','two'),x=el('div'),y=el('div');items(y,e,s,study);items(x,a,s);g.append(y,x);t.replaceChildren(g)}
function head(d,h,x){d.append(el(h||'h2','',x))}
function part(d,r,q,h){head(d,h,'Answer. Written by AI ('+r.model+')');d.append(el('div','ai',r.answer));warn(d,r.warnings);
head(d,h,'Proof. The AI chose the verse, and the text is copied from the database');if(r.proof.length)items(d,r.proof);else d.append(el('div','warn','The AI did not find a verse that proves this answer. Be careful with it.'));
if(r.commentaries.length){head(d,h,'Explanations. Click a name');d.append(who(r.commentaries,q,r.language))}
const a=el('details');a.append(el('summary','','All the verses given to the AI ('+r.verses.length+')'));items(a,r.verses);d.append(a)}
const from=()=>document.querySelector('[name=from]:checked').value;
async function ask(q,only,alone){const both=only=='both';const b=$('f').querySelector('button'),d=el('div','turn'),w=el('p','soft',both?'Searching both books and answering…':only=='quran'?'Searching the Quran and answering…':only=='bible'?'Searching the Bible and answering…':'Searching and answering…');d.append(el('p','ask',q),w);$('out').replaceChildren(d);b.disabled=true;
try{const r=await get('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q,both,only,alone})});
if(!both){if(only)d.append(el('h2','',only=='quran'?'Quran':'Bible'));part(d,r,q);if(r.alone)d.append(el('h3','','The model alone, without the database (Ollama)'),el('div','ai alone',r.alone))}else{const g=el('div','two');for(const s of['quran','bible']){const c=el('div','book '+s);c.append(el('h2','',s=='quran'?'Quran':'Bible'));part(c,r[s],r.question,'h3');if(r.alone){c.append(el('h3','','The model alone, without the database (Ollama)'),el('div','ai alone',r.alone[s]))}g.append(c)}
d.append(g,el('h2','','Similar and different. Written by AI from the two answers'),el('div','ai',r.comparison));warn(d,r.comparison_warnings)}$('q').value=''}
catch(x){d.append(el('div','warn',x.message))}w.remove();b.disabled=false}
$('f').onsubmit=e=>{e.preventDefault();const q=$('q').value.trim();if(q)ask(q,from(),$('alone').checked)};
async function authors(b,s,r){b.replaceWith(names(await get('/on?s='+s+'&b='+r.book+'&c='+r.chapter+'&v='+r.first+'&l='+r.last)))}
let exL='en',exG='';async function examples(){const q=await get('/questions'),G=[...new Set(q.map(x=>x.group))],draw=()=>{const l=G.map(g=>{const b=button(g,()=>{exG=exG==g?'':g;draw()});b.setAttribute('aria-pressed',exG==g);return b}),t=button(exL=='en'?'العربية':'English',()=>{exL=exL=='en'?'ar':'en';draw()});if(exG)l.push(t);$('exg').replaceChildren(...l);const o=$('exq');o.dir=exL=='ar'?'rtl':'ltr';o.replaceChildren(...q.filter(x=>x.group==exG).map(x=>button(x[exL],()=>{exG='';draw();ask(x[exL],x.one?'':from(),$('alone').checked)})))};draw();$('ex').hidden=false}
const mark=(w,m)=>el('span','mark '+(m=='correct'?'ok':'no'),w+': '+(m||'not marked'));
$('vf').onsubmit=async e=>{e.preventDefault();const q=$('vq').value.trim();if(!q)return;const b=$('vf').querySelector('button'),s=document.querySelector('[name=vfrom]:checked').value,d=el('div','turn'),w=el('p','soft','Asking our system and the model alone…');d.append(el('p','ask',q),w);$('vout').replaceChildren(d);b.disabled=true;
try{const r=await get('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q,only:s,alone:true})}),g=el('div','two'),x=el('div','book '+s),y=el('div','book');x.append(el('h2','','Our system: '+r.model+' with our database'),el('div','ai',r.answer));warn(x,r.warnings);x.append(el('h3','','Proof, copied from our database'));if(r.proof.length)items(x,r.proof);else x.append(el('div','warn','The AI did not find a verse that proves this answer. Be careful with it.'));
const a=el('details');a.append(el('summary','','All the verses that our database gave ('+r.verses.length+')'));items(a,r.verses);x.append(a);y.append(el('h2','',r.model+' alone, without the database'),el('div','ai alone',r.alone),el('p','soft','This answer comes from the memory of the model. It has no proof from our database.'));g.append(x,y);d.append(g)}catch(e){d.append(el('div','warn',e.message))}w.remove();b.disabled=false};
let vs;async function versus(){if(vs)return;const r=await get('/versus'),o=$('vres');vs=r;document.querySelectorAll('.mod').forEach(x=>x.textContent=r.model);if(!r.rows.length){o.append(el('p','','The file answers_final_marked.csv is not in the folder. Run the notebook again.'));return}
const n=(k,l,m)=>r.rows.filter(x=>(!l||x.language==l)&&x[k].mark==m).length,t=l=>r.rows.filter(x=>!l||x.language==l).length,c=(k,l)=>n(k,l,'correct')+' of '+t(l)+' ('+Math.round(100*n(k,l,'correct')/t(l))+'%)';
o.append(table(['','Our system','Qwen alone'],[['Correct answers',c('ours'),c('alone')],['Correct, Arabic questions',c('ours','ar'),c('alone','ar')],['Correct, English questions',c('ours','en'),c('alone','en')],...['mixing error','other error','unclear'].map(m=>[{'mixing error':'Mixing the two books (reviewers)','other error':'Other errors','unclear':'Unclear answers'}[m],String(n('ours','',m)),String(n('alone','',m))]),['Mixing, strict count (AI check, confirmed by an author)',...['ours','alone'].map(k=>String(r.rows.filter(x=>x[k].strict).length))]]));
o.append(el('p','soft','These are the final marks of the reviewers. The strict count is separate: it counts only answers that give the version of the other book.'),el('h2','','Every question'));
const S=[['all','All',()=>true],['a','Only our system is correct',x=>x.ours.mark=='correct'&&x.alone.mark!='correct'],['b','Only Qwen alone is correct',x=>x.ours.mark!='correct'&&x.alone.mark=='correct'],['c','Both correct',x=>x.ours.mark=='correct'&&x.alone.mark=='correct'],['d','Neither correct',x=>x.ours.mark!='correct'&&x.alone.mark!='correct']],bar=el('div','list'),box=el('div');let now='all';
const draw=()=>{bar.replaceChildren(...S.map(([k,h,f])=>{const b=button(h+' ('+r.rows.filter(f).length+')',()=>{now=k;draw()});b.setAttribute('aria-pressed',now==k);return b}));box.replaceChildren(...r.rows.filter(S.find(x=>x[0]==now)[2]).map(x=>{const f=el('details','who'),h=el('summary'),q=el('b','',x.question);h.append(q,mark('Our system',x.ours.mark),mark('Qwen alone',x.alone.mark));f.append(h,el('p','','Correct answer: '+x.correct+' ('+x.verse+')'));for(const[w,k]of[['Our system','ours'],['Qwen alone','alone']]){f.append(el('h3','',w),el('div','ai',x[k].answer));if(x[k].why)f.append(el('p','soft','Why this mark: '+x[k].why))}return f}))};draw();o.append(bar,box)}
let topics;async function compare(){if(topics)return;topics=await get('/topics');for(const g of[...new Set(topics.map(t=>t.group))]){const l=el('div','list');for(const t of topics.filter(t=>t.group==g))l.append(button(t.en+' / '+t.ar,()=>topic(t)));$('clist').append(el('h2','',g),l)}}
async function topic(t){const d=el('div','turn'),g=el('div','two');d.append(el('p','ask',t.en+' / '+t.ar),el('div','ai',t.note));
const l=el('div','list');l.style.marginTop='12px';for(const q of[t.question,t.question_ar])l.append(button('Ask: '+q,()=>{location.hash='ask';ask(q,'both',$('alone').checked)}));d.append(l);
for(const s of['quran','bible']){const c=el('div','book '+s);c.append(el('h2','',s=='quran'?'Quran':'Bible'));for(const r of t.refs.filter(r=>r.scripture==s)){const u='/read?s='+s+'&b='+r.book+'&c='+r.chapter+'&f='+r.first+'&l='+r.last,[e,a]=await Promise.all([get(u+'&lang=en'),get(u+'&lang=ar')]);const i=el('div','item '+s);i.append(el('span','ref',r.reference),text(e.map(v=>v.text).join(' ')),text(a.map(v=>v.text).join(' ')),button(s=='quran'?'Explanations: Ibn Kathir and others':'Explanations: Matthew Henry and others',b=>authors(b,s,r),'small'));c.append(i)}const n=topics.indexOf(t);for(const[l,x]of[['en','Explanations in short (AI)'],['ar','الشرح باختصار']])c.append(button(x,async b=>{const r=await get('/explain?n='+n+'&s='+s+'&lang='+l),w=el('div');w.append(el('p','soft','Click a name to see what he says.'),who(r.commentaries,r.question,r.language));b.replaceWith(w)},'small'),document.createTextNode(' '));g.append(c)}
d.append(g);$('cout').replaceChildren(d);d.scrollIntoView({behavior:'smooth'})}
async function prophet(n){const r=await get('/prophet?n='+n),d=el('div','turn');d.append(el('p','ask',r.title));
for(const s of r.parts){d.append(el('h2','',(s.scripture=='quran'?'Quran':'Bible')+': named in '+s.count+' verses'));const l=el('div','list'),t=el('div');for(const p of s.passages)l.append(button(p.reference,()=>both(t,s.scripture,p.book,p.chapter,p.first,p.last)));d.append(l,t)}
if(r.parts.length<2)d.append(el('p','soft','The program does not search the Bible for this name.'));$('pout').replaceChildren(d)}
let books;function fill(s,l){s.replaceChildren(...l.map(([v,t])=>{const o=el('option','',t);o.value=v;return o}))}
function setBooks(){fill($('rb'),books[$('rs').value].map(b=>[b.number,b.number+'. '+b.en+' / '+b.ar]));setChapters()}
function setChapters(){const q=$('rs').value=='quran';$('rc').hidden=q;if(!q){const n=books.bible.find(b=>b.number==$('rb').value).chapters;fill($('rc'),Array.from({length:n},(_,i)=>[i+1,'Chapter '+(i+1)]))}show()}
function show(){const q=$('rs').value=='quran';return both($('rout'),$('rs').value,q?1:$('rb').value,q?$('rb').value:$('rc').value,1,999,true)}
$('rs').onchange=setBooks;$('rb').onchange=setChapters;$('rc').onchange=show;
function table(head,rows){const s=el('div','scroll'),t=el('table'),h=el('tr');head.forEach(x=>h.append(el('th','',x)));t.append(h);for(const r of rows){const tr=el('tr');r.forEach(x=>tr.append(el('td',typeof x=='number'?'n':'',String(x))));t.append(tr)}s.append(t);return s}
async function results(){const r=await get('/results?f='+$('rf').value),o=$('tout');o.replaceChildren();if(!r.length){o.append(el('p','','There are no results yet. Run the comparison in the notebook, or the command in README.txt.'));return}
const S={alone:'Model alone',chatbot:'Verses only','chatbot+commentary':'Verses and commentaries','chatbot+rerank':'Verses with reranker','chatbot+all':'All searches','chatbot+all+evidence':'Best system'},g={},M=['correct','mixing error','other error','unclear'];for(const a of r)if(!M.includes(a.mark))a.mark='';for(const a of r)(g[a.model+'|'+a.language+'|'+a.system]??=[]).push(a);const marked=r.filter(a=>a.mark).length;
o.append(el('p','',marked?marked+' of '+r.length+' answers are marked.':'The answers are not marked yet, so there is no accuracy. Write a mark for each answer in the results file.'));
o.append(table(['Model','Language','System','Answers','Marked','Correct','Mixing error','Other error','Unclear','Key verse found'],Object.keys(g).sort().map(k=>{const a=g[k],c=x=>a.filter(y=>y.mark==x).length,n=a.filter(y=>y.mark).length,[p,l,s]=k.split('|');return[p,l=='ar'?'Arabic':'English',S[s]||s,a.length,n,c('correct'),c('mixing error'),c('other error'),c('unclear'),s=='alone'?'–':a.filter(y=>y.key_verse_given=='yes').length]})));
const Y=[...new Set(r.map(a=>a.system))],p={};for(const a of r)(p[a.model+'|'+a.language+'|'+a.question_id]??={})[a.system]=a;o.append(el('h2','','Every answer, side by side'));
o.append(table(['ID','Model','Question','Correct answer',...Y.map(y=>S[y]||y)],Object.values(p).map(x=>{const a=Object.values(x)[0],z=y=>y?y.ai_answer+(y.mark?'\n['+y.mark+']':'')+(y.proof?'\nProof: '+y.proof:''):'–';return[a.question_id,a.model,a.question,a.correct_answer,...Y.map(y=>z(x[y]))]})))}
async function sources(){const o=$('sout');o.replaceChildren();for(const s of await get('/sources')){const i=el('div','item'),a=el('a','',s.url);a.href=s.url;i.append(el('span','ref',s.title),el('div','',s.count+' '+s.kind+'. '+s.note),a);o.append(i)}}
async function go(){const h=pages.includes(location.hash.slice(1))?location.hash.slice(1):'ask';for(const p of pages)$(p).hidden=p!=h;document.querySelectorAll('nav a').forEach(a=>a.hash=='#'+h?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));window.scrollTo(0,0);
if(h=='read'&&!books){books=await get('/books');setBooks()}if(h=='compare')compare();if(h=='versus')versus();if(h=='results')results();if(h=='sources')sources();if(h=='prophets'&&!$('plist').children.length)(await get('/prophets')).forEach((t,i)=>$('plist').append(button(t,()=>prophet(i))))}
$('rf').onchange=results;addEventListener('hashchange',go);go();examples();
</script></body></html>"""


def versus(model, name="answers_final_marked.csv"):
    """The final test: our system and the same model alone, question by question."""
    rows = {}
    for r in read_results(name):
        if r.get("model") != model or r["system"] not in ("alone", "with database"):
            continue
        one = rows.setdefault((r["language"], r["question_id"]), {
            "id": r["question_id"], "language": r["language"], "question": r["question"],
            "correct": r["correct_answer"], "verse": r["verse"]})
        one["alone" if r["system"] == "alone" else "ours"] = {
            "answer": r["ai_answer"], "mark": r["mark"], "why": r.get("why", ""), "strict": r.get("strict_mixing") == "yes"}
    return {"model": model, "rows": [r for r in rows.values() if "alone" in r and "ours" in r]}


def handler(library, model, method="all", evidence=True, with_commentary=False):
    from urllib.parse import parse_qs, urlparse

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, data, kind="application/json"):
            body = (data if isinstance(data, str) else
                    json.dumps(data, ensure_ascii=False)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/":
                    self.send(PAGE, "text/html")
                elif url.path == "/prophets":
                    self.send([p[0] for p in PROPHETS])
                elif url.path == "/prophet":
                    self.send(library.prophet(int(q["n"])))
                elif url.path == "/read":
                    self.send(library.read(q["s"], q["lang"], *(int(q[k]) for k in "bcfl")))
                elif url.path == "/full":
                    self.send(library.full(int(q["id"])))
                elif url.path == "/on":
                    self.send(library.on(q["s"], *(int(q[k]) for k in "bcv"),
                                         int(q.get("l", 0))))
                elif url.path == "/explain":
                    self.send(library.topic_explanation(int(q["n"]), q["s"], q["lang"], model))
                elif url.path == "/books":
                    self.send(library.books())
                elif url.path == "/results":
                    self.send(read_results("results_new.csv" if q.get("f") == "new"
                                           else "results_compare.csv"))
                elif url.path == "/versus":
                    self.send(versus(model))
                elif url.path == "/questions":
                    self.send(library.example_questions())
                elif url.path == "/topics":
                    self.send(library.topics())
                elif url.path == "/sources":
                    self.send([dict(zip(("title", "url", "count", "kind", "note"), r))
                               for r in library.rows("SELECT * FROM sources")])
                else:
                    self.send_error(404)
            except OllamaError as e:
                self.send({"error": str(e)})
            except (KeyError, ValueError, IndexError) as e:
                self.send({"error": f"Bad request: {e}"})

        def do_POST(self):
            try:
                size = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(size))
                question = data["question"].strip()
                if self.path == "/summary":
                    self.send(library.summary(int(data["id"]), data["text"], question,
                                              "ar" if data["lang"] == "ar" else "en", model))
                    return
                if data.get("both"):
                    self.send(library.answer_both(
                        question, model, bool(data.get("alone")),
                        use_commentary=with_commentary, method=method, evidence=evidence,
                        summaries=False))
                    return
                only = data.get("only") if data.get("only") in ("quran", "bible") else None
                result = library.answer(question, model, with_commentary, method=method,
                                        evidence=evidence, only=only, summaries=False)
                if data.get("alone"):       # the model without the database, as in the test
                    lang = result["language"]
                    result["alone"] = generate(model, (ASK_ONE[lang, only] if only else "")
                                               + question + "\n" + INSTRUCTION[lang])
                self.send(result)
            except OllamaError as e:
                self.send({"error": str(e)})
            except (KeyError, ValueError) as e:
                self.send({"error": f"Bad request: {e}"})

    return Handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3.5:9b")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--search", choices=METHODS, default="all")
    parser.add_argument("--evidence", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--with-commentary", action="store_true",
                        help="the short answer also reads the commentaries")
    args = parser.parse_args()
    print("Opening the database...", flush=True)
    library = Library()
    if args.search in ("rerank", "combined", "all"):
        from reranker import Reranker
        library.reranker = Reranker()
    server = ThreadingHTTPServer(("127.0.0.1", args.port),
                                 handler(library, args.model, args.search, args.evidence,
                                         args.with_commentary))
    print(f"Ready. Open http://localhost:{args.port} in your browser. Stop with Ctrl+C.",
          flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
