'use strict';
(()=>{
 const tracks=[{title:'태평무',artist:'한영숙류',src:'assets/taepyeong-web.mp3'},{title:'살풀이춤',artist:'한영숙류',src:'assets/salpuri-web.mp3'},{title:'승무',artist:'심화영류',src:'assets/seungmu.mp3'}];
 let saved={};try{saved=JSON.parse(sessionStorage.getItem('junggoje-music')||'{}');}catch{}
 const trackIds=tracks.map((_,i)=>i),validTrack=i=>Number.isInteger(i)&&i>=0&&i<tracks.length;
 function shuffle(values){const result=[...values];for(let i=result.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[result[i],result[j]]=[result[j],result[i]];}return result;}
 let index=validTrack(saved.index)?saved.index:Math.floor(Math.random()*tracks.length);
 let history=Array.isArray(saved.history)&&saved.history.length>0&&saved.history.length<=100&&saved.history.every(validTrack)?saved.history:[index];
 let cursor=Number.isInteger(saved.cursor)&&saved.cursor>=0&&saved.cursor<history.length&&history[saved.cursor]===index?saved.cursor:-1;
 if(cursor<0){history=[index];cursor=0;}
 let queue=Array.isArray(saved.queue)&&saved.queue.length<=3&&saved.queue.every(validTrack)&&new Set(saved.queue).size===saved.queue.length?saved.queue:shuffle(trackIds.filter(i=>i!==index));
 let enabled=saved.enabled!==false,blocked=false,playRequest=0;
 const player=document.createElement('aside');player.className='ambient-player';player.setAttribute('aria-label','배경 음악 · 세 곡 무작위 재생');
 player.innerHTML='<div class="ambient-track"><span class="ambient-waves" aria-hidden="true"><i></i><i></i><i></i><i></i></span><div><span id="ambient-label">태평무</span><small id="ambient-status">세 곡 무작위 재생</small></div></div><div class="ambient-actions"><button id="ambient-previous" aria-label="이전 음악">이전</button><button id="ambient-toggle" aria-pressed="false">음악 켜기</button><button id="ambient-next" aria-label="다음 음악">다음</button></div><label class="ambient-volume">음량<input type="range" id="ambient-volume" min="0" max="1" step="0.05" value="0.35" aria-label="배경 음악 음량"></label>';
 document.body.append(player);
 const audio=new Audio();audio.preload='none';audio.volume=.35;audio.autoplay=enabled;audio.setAttribute('aria-label','중고제 배경 음악');
 const toggle=document.getElementById('ambient-toggle'),status=document.getElementById('ambient-status'),label=document.getElementById('ambient-label');
 function persist(){try{sessionStorage.setItem('junggoje-music',JSON.stringify({index,enabled,history,cursor,queue,time:Number.isFinite(audio.currentTime)?audio.currentTime:0}));}catch{}}
 function update(){const playing=!audio.paused&&!audio.ended;player.classList.toggle('is-playing',playing);toggle.textContent=playing?'음악 끄기':'음악 켜기';toggle.setAttribute('aria-pressed',String(playing));label.textContent=tracks[index].title+' · '+tracks[index].artist;status.textContent=playing?'세 곡 · 무작위 재생 중':blocked?'눌러서 음악을 시작하세요':enabled?'음악을 준비하고 있습니다':'음악 꺼짐';}
 async function play(){if(!enabled)return;const request=++playRequest;try{await audio.play();if(request!==playRequest)return;blocked=false;update();}catch(error){if(request!==playRequest||error.name==='AbortError')return;blocked=true;update();}}
 function loadTrack(next,resume=0){index=(next+tracks.length)%tracks.length;audio.autoplay=enabled;audio.src=tracks[index].src;audio.addEventListener('loadedmetadata',()=>{if(resume>0&&resume<audio.duration)audio.currentTime=resume;},{once:true});update();if(enabled)play();persist();}
 function advance(direction){
  if(direction<0){if(cursor===0)return;cursor--;}
  else if(cursor<history.length-1){cursor++;}
  else{
   if(queue.length===0){const first=shuffle(trackIds.filter(i=>i!==index))[0];queue=[first,...shuffle(trackIds.filter(i=>i!==first))];}
   history.push(queue.shift());cursor++;
   if(history.length>100){history.shift();cursor--;}
  }
  loadTrack(history[cursor]);
 }
 function stop(){enabled=false;audio.autoplay=false;blocked=false;++playRequest;audio.pause();update();persist();}
 toggle.addEventListener('click',()=>{if(!audio.paused){stop();}else{enabled=true;blocked=false;play();persist();}});
 document.getElementById('ambient-next').addEventListener('click',()=>advance(1));document.getElementById('ambient-previous').addEventListener('click',()=>advance(-1));
 document.getElementById('ambient-volume').addEventListener('input',e=>audio.volume=Number(e.target.value));
 audio.addEventListener('ended',()=>{if(enabled)advance(1);});
 audio.addEventListener('play',()=>{document.querySelectorAll('audio').forEach(other=>{if(other!==audio)other.pause();});blocked=false;update();});audio.addEventListener('pause',update);
 audio.addEventListener('error',()=>{status.textContent='음원을 불러오지 못했습니다. 다음 곡을 선택해 주세요.';});
 document.addEventListener('play',e=>{if(e.target.tagName==='AUDIO'&&e.target!==audio)stop();},true);
 // A normal user gesture can unlock sound when the browser blocks autoplay.
 function unlock(e){if(enabled&&blocked&&!e.target.closest('.ambient-player'))play();}
 document.addEventListener('pointerdown',unlock);document.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key))unlock(e);});
 window.addEventListener('pagehide',persist);loadTrack(index,Number(saved.time)||0);
})();
