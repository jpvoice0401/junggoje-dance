import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const source=fs.readFileSync('dist/ambient.js','utf8');
const flush=async()=>{await Promise.resolve();await Promise.resolve();};
function setup({blocked=false,saved=null,random=null}={}){
 const nodes=new Map(),docEvents=new Map();let instance;
 class Element{constructor(){this.listeners={};this.textContent='';this.attrs={};this.classList={toggle:()=>{}};}setAttribute(k,v){this.attrs[k]=v;}addEventListener(k,f){(this.listeners[k]??=[]).push(f);}click(){for(const f of this.listeners.click??[])f({target:this});}closest(){return null;}}
 const get=id=>{if(!nodes.has(id))nodes.set(id,new Element());return nodes.get(id);};
 class FakeAudio extends Element{constructor(){super();instance=this;this.paused=true;this.ended=false;this.currentTime=0;this.duration=600;this.attempts=0;this.allow=!blocked;}play(){this.attempts++;if(!this.allow){const e=new Error('blocked');e.name='NotAllowedError';return Promise.reject(e);}this.paused=false;this.fire('play');return Promise.resolve();}pause(){this.paused=true;this.fire('pause');}fire(name){for(const f of this.listeners[name]??[])f({target:this});}}
 const memory=new Map(saved?[['junggoje-music',JSON.stringify(saved)]]:[]);
 const context={document:{createElement:()=>new Element(),body:{append:()=>{}},getElementById:get,querySelectorAll:()=>[],addEventListener:(name,f)=>{(docEvents.get(name)??docEvents.set(name,[]).get(name)).push(f);}},window:{addEventListener:()=>{}},sessionStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},Audio:FakeAudio};
 if(random!==null){context.Math=Object.create(Math);context.Math.random=()=>random;}
 vm.runInNewContext(source,context);
 return {get,audio:instance,memory,docEvents};
}
const starts=[];
for(const random of [0,.49,.99]){const player=setup({random});await flush();starts.push(player.audio.src);}
assert.equal(new Set(starts).size,3,'new visits can start with any of the three tracks');
const normal=setup();await flush();assert.equal(normal.audio.paused,false);
const sequence=[normal.audio.src];
for(let i=1;i<30;i++){normal.audio.fire('ended');await flush();sequence.push(normal.audio.src);assert.notEqual(sequence[i],sequence[i-1],'no immediate repeats, including between rounds');}
for(let i=0;i<sequence.length;i+=3)assert.equal(new Set(sequence.slice(i,i+3)).size,3,'every shuffled round plays all three tracks');
assert.match(normal.get('ambient-status').textContent,/무작위/);
normal.get('ambient-previous').click();await flush();assert.equal(normal.audio.src,sequence.at(-2),'previous follows listening history');
normal.get('ambient-next').click();await flush();assert.equal(normal.audio.src,sequence.at(-1),'next restores forward history');
normal.get('ambient-next').click();await flush();
const continued=setup({saved:JSON.parse(normal.memory.get('junggoje-music'))});await flush();assert.equal(continued.audio.src,normal.audio.src,'navigation resumes the current track');
normal.get('ambient-next').click();continued.get('ambient-next').click();await flush();assert.equal(continued.audio.src,normal.audio.src,'navigation retains the remaining shuffled order');
normal.get('ambient-toggle').click();await flush();assert.equal(normal.audio.paused,true);assert.equal(normal.audio.autoplay,false);
const attempts=normal.audio.attempts;normal.get('ambient-next').click();await flush();assert.equal(normal.audio.attempts,attempts);assert.equal(normal.audio.autoplay,false);assert.equal(normal.audio.paused,true);
const blocked=setup({blocked:true});await flush();assert.equal(blocked.audio.paused,true);assert.match(blocked.get('ambient-status').textContent,/눌러서/);
blocked.audio.allow=true;blocked.get('ambient-toggle').click();await flush();assert.equal(blocked.audio.paused,false);
const quiet=setup({saved:{enabled:false,index:2,time:35}});await flush();assert.equal(quiet.audio.attempts,0);assert.match(quiet.audio.src,/seungmu/);assert.equal(quiet.audio.autoplay,false);
console.log('PASS: random initial track; ten complete shuffled rounds; no consecutive repeats; previous/next follow history; shuffled order survives navigation; off stays off; blocked autoplay can be started explicitly; saved off preference is respected.');
