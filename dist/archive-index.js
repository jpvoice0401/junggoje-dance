'use strict';
function recordLabel(record){const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());return record.date>today?'예정된 공연':record.date===today?'오늘의 공연':'공연 기록';}
async function loadPerformanceIndex(){
 const container=document.getElementById('performance-records');
 try{
 const response=await fetch('performances.json');if(!response.ok)throw new Error('archive unavailable');
 const data=await response.json();const records=data.records.slice().sort((a,b)=>b.date.localeCompare(a.date));
 const year=document.getElementById('performance-year');
 [...new Set(records.map(r=>r.date.slice(0,4)))].sort().reverse().forEach(value=>{const option=document.createElement('option');option.value=value;option.textContent=value+'년';year.append(option);});
 function render(){
  const query=document.getElementById('performance-search').value.trim().toLocaleLowerCase();
  const filtered=records.filter(r=>(year.value==='all'||r.date.startsWith(year.value))&&[r.title,r.edition,r.region,r.venue,...r.participants,...r.works.map(w=>w.name)].join(' ').toLocaleLowerCase().includes(query));
  document.getElementById('performance-count').textContent=`등록된 공연 ${records.length}건 · 검색 결과 ${filtered.length}건`;
  container.replaceChildren();
  if(!filtered.length){const empty=document.createElement('p');empty.className='archive-empty';empty.textContent='조건에 맞는 공연 기록이 없습니다. 검색어나 연도를 바꿔보세요.';container.append(empty);}
  filtered.forEach(record=>{const link=document.createElement('a');link.className='performance-card';link.href='performance.html?id='+encodeURIComponent(record.id);const image=document.createElement('img');image.src=record.poster;image.alt=record.title+' '+record.edition+' 공연 포스터';image.loading='lazy';const info=document.createElement('div');const status=document.createElement('span');status.className='record-status';status.textContent=recordLabel(record);const title=document.createElement('h3');title.textContent=record.title+' · '+record.edition;const date=document.createElement('p');date.className='record-date';date.textContent=record.date.replaceAll('-','. ')+' · '+record.region;const venue=document.createElement('p');venue.textContent=record.venue;const summary=document.createElement('p');summary.className='record-summary';summary.textContent=record.summary.replace('. ','.\n');const action=document.createElement('span');action.className='underlined';action.textContent='공연 기록 열기';info.append(status,title,date,venue,summary,action);link.append(image,info);container.append(link);});
 }
 document.getElementById('performance-search').addEventListener('input',render);year.addEventListener('change',render);render();
 }catch{container.innerHTML='<p class="archive-empty">공연 목록을 불러오지 못했습니다. <a href="performance.html?id=seosan-2026">서산편 기록 열기</a></p>';}
}
loadPerformanceIndex();
