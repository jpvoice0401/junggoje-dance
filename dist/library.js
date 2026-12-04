'use strict';
const sourcePages=[...document.querySelectorAll('.source-page')];
const originalParagraphs=new Map([...document.querySelectorAll('.source-transcript p')].map(p=>[p,p.textContent]));
const pageText=sourcePages.map(p=>({number:Number(p.dataset.page),title:p.querySelector('h2').textContent,text:[...p.querySelectorAll('.source-transcript p')].map(x=>x.textContent).join(' ')}));
let currentPage=1,readingAll=false,readerMode='text';
const sourceMain=document.getElementById('reader-main');
const pageSelect=document.getElementById('source-page-select');
const escapeHTML=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const compact=s=>s.toLocaleLowerCase().replace(/\s/g,'');
function sourceMatch(text,query){
 const q=compact(query);if(!q)return null;
 let normalized='',map=[];
 for(let i=0;i<text.length;i++){if(!/\s/.test(text[i])){normalized+=text[i].toLocaleLowerCase();map.push(i);}}
 const n=normalized.indexOf(q);return n<0?null:{start:map[n],end:map[n+q.length-1]+1};
}
function selectSourcePage(number,move=false){
 currentPage=Math.max(1,Math.min(sourcePages.length,Number(number)||1));
 sourcePages.forEach(p=>p.hidden=!readingAll&&Number(p.dataset.page)!==currentPage);
 pageSelect.value=String(currentPage);
 document.querySelectorAll('[data-source-page]').forEach(a=>{if(Number(a.dataset.sourcePage)===currentPage)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
 document.getElementById('source-position').textContent=`${currentPage} / ${sourcePages.length}`;
 document.getElementById('source-prev').disabled=currentPage===1;
 document.getElementById('source-next').disabled=currentPage===sourcePages.length;
 if(move){const target=readingAll?document.getElementById(`page-${currentPage}`):sourceMain;target.scrollIntoView({block:'start',behavior:'auto'});}
 document.title=`${currentPage}쪽 · ${pageText[currentPage-1].title} — 중고제 자료집`;
}
function navigateSource(number){const hash=`#page-${number}`;if(location.hash===hash)selectSourcePage(number,true);else location.hash=hash;}
function switchView(mode){readerMode=mode;sourceMain.dataset.view=mode;document.getElementById('view-text').setAttribute('aria-pressed',String(mode==='text'));document.getElementById('view-original').setAttribute('aria-pressed',String(mode==='original'));}
function switchReading(all){readingAll=all;document.getElementById('read-all').setAttribute('aria-pressed',String(all));document.getElementById('read-single').setAttribute('aria-pressed',String(!all));selectSourcePage(currentPage);}
function highlightSource(query){for(const [paragraph,text] of originalParagraphs){const found=sourceMatch(text,query);if(found)paragraph.innerHTML=escapeHTML(text.slice(0,found.start))+'<mark>'+escapeHTML(text.slice(found.start,found.end))+'</mark>'+escapeHTML(text.slice(found.end));else paragraph.textContent=text;}}
function searchSource(){
 const query=document.getElementById('source-search').value.trim();
 const results=document.getElementById('source-search-results');document.getElementById('source-search-clear').hidden=!query;
 highlightSource(query);
 if(!query){results.hidden=true;document.getElementById('source-search-matches').replaceChildren();return;}
 results.hidden=false;
 const matches=pageText.map(p=>({...p,found:sourceMatch(p.text,query)})).filter(p=>p.found);
 document.getElementById('source-search-summary').textContent=`‘${query}’ · ${sourcePages.length}쪽 전체에서 ${matches.length}개 쪽을 찾았습니다`;
 const container=document.getElementById('source-search-matches');container.replaceChildren();
 if(!matches.length){const p=document.createElement('p');p.textContent='일치하는 원문이 없습니다. 다른 이름이나 낱말로 검색해 보세요.';container.append(p);}
 for(const match of matches){const a=document.createElement('a');a.href=`#page-${match.number}`;a.dataset.sourcePage=String(match.number);const strong=document.createElement('strong');strong.textContent=`${match.number}쪽 · ${match.title}`;const snippet=document.createElement('span');const start=Math.max(0,match.found.start-45),end=Math.min(match.text.length,match.found.end+85);snippet.textContent=(start?'…':'')+match.text.slice(start,end)+(end<match.text.length?'…':'');a.append(strong,snippet);container.append(a);}
}
document.getElementById('source-search-form').addEventListener('submit',e=>{e.preventDefault();searchSource();});
let searchTimer;document.getElementById('source-search').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(searchSource,150);});
document.getElementById('source-search-clear').addEventListener('click',()=>{document.getElementById('source-search').value='';searchSource();document.getElementById('source-search').focus();});
document.getElementById('view-text').addEventListener('click',()=>switchView('text'));
document.getElementById('view-original').addEventListener('click',()=>switchView('original'));
document.getElementById('read-single').addEventListener('click',()=>switchReading(false));
document.getElementById('read-all').addEventListener('click',()=>switchReading(true));
document.getElementById('source-size').addEventListener('change',e=>sourceMain.style.setProperty('--reading-size',e.target.value+'px'));
pageSelect.addEventListener('change',()=>navigateSource(pageSelect.value));
document.getElementById('source-prev').addEventListener('click',()=>navigateSource(currentPage-1));
document.getElementById('source-next').addEventListener('click',()=>navigateSource(currentPage+1));
document.addEventListener('click',e=>{const a=e.target.closest('[data-source-page]');if(a){const page=Number(a.dataset.sourcePage);if(location.hash===`#page-${page}`){e.preventDefault();selectSourcePage(page,true);}document.getElementById('toc-toggle').setAttribute('aria-expanded','false');document.getElementById('toc-content').classList.remove('open');}});
document.getElementById('toc-toggle').addEventListener('click',e=>{const button=e.currentTarget;const expanded=button.getAttribute('aria-expanded')!=='true';button.setAttribute('aria-expanded',String(expanded));document.getElementById('toc-content').classList.toggle('open',expanded);});
window.addEventListener('hashchange',()=>selectSourcePage((location.hash.match(/^#page-(\d+)$/)||[])[1]||1,true));
switchView(new URLSearchParams(location.search).get('view')==='original'?'original':'text');
selectSourcePage((location.hash.match(/^#page-(\d+)$/)||[])[1]||1);
