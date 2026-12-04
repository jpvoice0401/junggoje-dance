'use strict';
const homeMenu=document.querySelector('.home-menu-button'),homeNav=document.getElementById('home-nav');
function closeHomeMenu(){homeMenu.setAttribute('aria-expanded','false');homeNav.classList.remove('open');}
homeMenu.addEventListener('click',()=>{const open=homeMenu.getAttribute('aria-expanded')!=='true';homeMenu.setAttribute('aria-expanded',String(open));homeNav.classList.toggle('open',open);});
homeNav.addEventListener('click',e=>{if(e.target.closest('a'))closeHomeMenu();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeHomeMenu();}});
const journeyLinks=[...document.querySelectorAll('.journey-navigation a')];
const journeyChapters=[...document.querySelectorAll('.artist-chapter')];
let journeyFrame=0;
function updateJourney(){
 journeyFrame=0;
 const boundary=document.querySelector('.home-header').offsetHeight+document.querySelector('.journey-navigation').offsetHeight+12;
 let active=journeyChapters[0];
 for(const chapter of journeyChapters){if(chapter.getBoundingClientRect().top<=boundary)active=chapter;else break;}
 journeyLinks.forEach(a=>{if(a.hash==='#'+active.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
}
function scheduleJourney(){if(!journeyFrame)journeyFrame=requestAnimationFrame(updateJourney);}
window.addEventListener('scroll',scheduleJourney,{passive:true});
window.addEventListener('resize',scheduleJourney);
window.addEventListener('load',scheduleJourney);
scheduleJourney();
function revealStoryHash(){
 const id=decodeURIComponent(location.hash.slice(1));
 const target=id?document.getElementById(id):null;
 if(!target)return;
 let parent=target.closest('details');
 while(parent){parent.open=true;parent=parent.parentElement?.closest('details');}
 scheduleJourney();
}
window.addEventListener('hashchange',revealStoryHash);
window.addEventListener('load',revealStoryHash);
revealStoryHash();
