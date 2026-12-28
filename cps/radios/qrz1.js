// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Explorer QRZ-1 (made by TYT, a relative of the TH-UV88) with the firmware of its maker: 200 channels of 21 bytes, the names' last 10 letters
// at 0x1960, settings, 24 FM stations. The file is the radio's memory as CHIRP's .img files have it.
// Layout and cable commands as published for the TH-UV88 family. RT Systems' .QRZ1 files are read too: they hold a list of channels, the settings
// and what was on the radio when it was read last. There is no KITSUNE firmware for this radio.
(()=>{
'use strict';
const NCH=200,BL=32,SIZE=0x22a0,NX=0x1960,AV=0x1180,SK=0x11a0,FM=0x2180,NFM=24,FMAP=0x21e0,FMCUR=0x21e4,TXT=0x1940,LIM=0x1680,o=i=>21*i,x=i=>NX+10*i;
const RX=[[13600000,17400000],[40000000,48000000]],can=f=>RX.some(([a,b])=>f>=a&&f<=b);
// An unused place as the radio has them
const EMPTY=[0x18,0x6c,0xdc,2,0x18,0x6c,0xdc,2,255,15,255,15,0,4,1,32,32,32,32,32,32];
const bit=(m,i)=>img[m+(i>>3)]>>(i&7)&1,put1=(m,i,v)=>{const k=1<<(i&7),a=m+(i>>3);img[a]=v?img[a]|k:img[a]&~k};
// A tone: tenths of Hz, or up to 511 a DCS code; 0xfff is none. Whether a code is inverted is in the second word: bit 15 receiving, 14 transmitting
const tin=(v,inv)=>{v&=0xfff;return v===0||v>2600?'':v>511?tdec(0x1000|v):tdec((inv?0x3000:0x2000)|v)};
const rxt=a=>tin(rd16(a+8),img[a+11]&128),txt=a=>tin(rd16(a+10),img[a+11]&64);
function wtone(a,t,rx){const v=tenc(t||''),k=v>>12,w=a+(rx?8:10),inv=rx?128:64;wr16(w,rd16(w)&0xf000|(v?v&4095:0xfff));img[a+11]=k===3?img[a+11]|inv:img[a+11]&~inv}
const full=i=>{const a=o(i),b=x(i);let s='';for(let k=0;k<16;k++){const c=img[k<6?a+15+k:b+k-6];s+=c>=32&&c<127?String.fromCharCode(c):' '}return s.trimEnd()};
function wname(i,s){s=plain(s).slice(0,16).padEnd(16);for(let k=0;k<16;k++)img[k<6?o(i)+15+k:x(i)+k-6]=s.charCodeAt(k);img[o(i)+13]=s.trim()?img[o(i)+13]|4:img[o(i)+13]&~4}
const hasCh=i=>!!bit(AV,i)&&can(rd32(o(i)));
// Byte 12: power in bits 6 and 7 (0 High, 1 Medium, 2 Low), width in 4 and 5 (25, 20, 12.5 kHz), busy lock in 2 and 3, 1 no transmitting. Byte 14: step
function getCh(i){const a=o(i),tx=rd32(a+4),f=img[a+12],t=can(tx)&&!(f&1)?tx:0,w=f>>4&3,p=f>>6;
 return{name:full(i),rx:rd32(a),tx:t,perm:t?0:1,mode:'FM',narrow:w===2,w20:w===1,rxt:rxt(a),txt:txt(a),high:p===0||p===3,mid:p===1,scan:!!bit(SK,i),busy:f>>2&3,step:img[a+14]&15}}
function setCh(i,c){const a=o(i),was=hasCh(i)?getCh(i):null;if(!was){img.set(EMPTY,a);img.fill(32,x(i),x(i)+10)}
 wr32(a,c.rx);if(c.perm===1||!c.tx){if(!was||was.tx)wr32(a+4,0xffffffff)}else if(!was||was.tx!==c.tx){wr32(a+4,c.tx);img[a+12]&=~1}
 if(!was||was.rxt!==c.rxt)wtone(a,c.rxt,true);if(!was||was.txt!==c.txt)wtone(a,c.txt,false);
 let f=img[a+12];if(!was||was.high!==c.high||was.mid!==c.mid)f=f&0x3f|(c.high?0:c.mid?1:2)<<6;if(!was||was.narrow!==c.narrow||!was.w20!==!c.w20)f=f&0xcf|(c.narrow?2:c.w20?1:0)<<4;if(c.busy!==undefined)f=f&0xf3|(c.busy&3)<<2;img[a+12]=f;
 if(c.step!==undefined)img[a+14]=img[a+14]&0xf0|c.step&15;put1(AV,i,1);put1(SK,i,c.scan);if(!was||c.name!==was.name)wname(i,c.name||'')}
const delCh=i=>{img.set(EMPTY,o(i));img.fill(32,x(i),x(i)+10);put1(AV,i,0);put1(SK,i,1)};
const dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+21);img.copyWithin(x(j),x(i),x(i)+10);put1(AV,j,bit(AV,i));put1(SK,j,bit(SK,i))};
const USE=[0x1141,0x1142];
function swapCh(a,b){for(const[f,n]of[[o,21],[x,10]]){const t=img.slice(f(a),f(a)+n);img.copyWithin(f(a),f(b),f(b)+n);img.set(t,f(b))}for(const m of[AV,SK]){const t=bit(m,a);put1(m,a,bit(m,b));put1(m,b,t)}
 if(hasSet())for(const w of USE)if(img[w]===a)img[w]=b;else if(img[w]===b)img[w]=a}	// the channels in use move along
/* ---------- files ---------- */
const u32=(d,a)=>(d[a]|d[a+1]<<8|d[a+2]<<16|d[a+3]<<24)>>>0,ascii=(d,a,n)=>String.fromCharCode(...d.slice(a,a+n));
const looks=d=>{let bad=0;for(let i=0;i<NCH;i++)if(d[AV+(i>>3)]>>(i&7)&1&&!can(u32(d,21*i)))bad++;return bad<=2},limits=d=>u32(d,LIM)===13600000&&u32(d,LIM+4)===17400000;
// RT Systems: a line of 295 bytes for each channel, the settings, FM stations, and at the end the memory as it was read. The lines and settings are newer
const RT={head:'^Explorer QRZ-1\0',size:74856,ch:0x5e,line:0x127,set:0xf5e5-0x113a,text:0xe457,fm:0xdc5f},TONES=[670,693,719,744,770,797,825,854,885,915,948,974,1000,1035,1072,1109,1148,1188,1230,1273,1318,1365,1413,1462,1514,1567,1598,1622,1655,1679,1713,1738,1773,1799,1835,1862,1899,1928,1966,1995,2035,2065,2107,2181,2257,2291,2336,2418,2503,2541,625];
const CODES=[...DCS,...[...Array(511).keys()].map(i=>i+1).filter(c=>!DCS.includes(c))],STEPS={18:0,0:1,1:2,3:3,4:4,7:5,9:6,10:7};
function fromRT(d){const s=d.slice(d.length-0x2400,d.length-0x2400+SIZE),cp=(a,n,k)=>s.set(d.subarray(a+k,a+k+n),a);cp(0x116c,11,RT.set);cp(TXT,32,RT.text);cp(FM,NFM*4+8,RT.fm);
 const keep=img;img=s;try{for(let i=0;i<NCH;i++){const r=RT.ch+RT.line*i,g=k=>d[r+k],w=k=>g(k)|g(k+1)<<8,rx=Math.round(u32(d,r+1)/10),tx=Math.round(u32(d,r+5)/10);if(!(g(0)&1)||!can(rx)){if(bit(AV,i))delCh(i);continue}
   const a=o(i),same=bit(AV,i)&&rd32(a)===rx,b=img.slice(a,a+21);let n='';for(let k=0;k<15&&w(15+2*k);k++)n+=String.fromCharCode(w(15+2*k));if(g(0x48)&128)for(let k=0;k<11&&w(0x56+2*k);k++)n+=String.fromCharCode(w(0x56+2*k));
   const h=w(0x31),m=g(0x2d)&31,no=(g(13)&127)===7||!can(tx),wd=g(14)&63,ct=k=>TONES[g(k)]?(TONES[g(k)]/10).toFixed(1):'',dc=(k,inv)=>CODES[k]?tdec((inv?0x3000:0x2000)|CODES[k]):'',tc=()=>dc(g(0x30)|(h&0x30)<<4,h&1),rc=()=>dc(g(0x4b)|(h&0xc0)<<2,h&2);
   const T={0:['',''],1:[ct(0x2e),''],2:[ct(0x2e),ct(0x2f)],3:[tc(),rc()],9:[tc(),''],10:[ct(0x2e),rc()],11:[tc(),ct(0x2f)]}[m]||(same?[txt(a),rxt(a)]:['','']);
   setCh(i,{name:n,rx,tx:no?0:tx,perm:no?1:0,narrow:wd===3,w20:wd===2||wd===0&&same&&(b[12]>>4&3)===1,txt:T[0],rxt:T[1],high:(g(0x35)&15)!==0&&(g(0x35)&15)!==1,mid:(g(0x35)&15)===1,scan:!g(0x34),busy:g(0x4c)&3,step:same?b[14]&15:STEPS[g(0x32)&127]??1})}
  return img}finally{img=keep}}
function parse(d){if(d.length===RT.size&&ascii(d,0,RT.head.length)===RT.head){const s=fromRT(d);return looks(s)?{img:s,extra:null}:null}
 if(d.length<SIZE||d.length>SIZE+4096)return null;const s=d.slice(0,SIZE),ex=chirpNotes(d,SIZE,SIZE+64);if(d.length>SIZE&&!ex||!looks(s))return null;return ex?ex.model==='QRZ-1'?{img:s,extra:ex}:null:limits(s)?{img:s,extra:null}:null}
// A deleted station has ffff in the upper half of its frequency: as the radio has an empty place, it is 88 MHz and not marked as used
function fmFix(d){for(let i=0;i<NFM;i++)if(d[FM+4*i+2]===255&&d[FM+4*i+3]===255&&d[FMAP+(i>>3)]>>(i&7)&1){d.set([0,0x47,0x86,0],FM+4*i);d[FMAP+(i>>3)]&=~(1<<(i&7))}return d}
const build=m=>chirpFile(fmFix(m.slice()),extra||{mem_extra:{},rclass:'QRZ1',vendor:'Explorer',model:'QRZ-1',variant:'',chirp_version:'next-20261120'});
function blankImg(){const d=new Uint8Array(SIZE).fill(255);for(let i=0;i<NCH;i++){d.set(EMPTY,o(i));d.fill(32,x(i),x(i)+10)}d.fill(0,AV,AV+26);for(let i=0;i<NFM;i++)d.set([0,0x47,0x86,0],FM+4*i);d.fill(0,FMAP,FMAP+4);return d}
/* ---------- settings ---------- */
// heading, rows: name, address, choices (0: on or off; 'ch' a channel, 'fm' a frequency), the lowest bit, how many bits
const L=(t,a=0)=>t.map((v,i)=>[i+a,v]),MODE=L(['Frequency','Channel']);
const SETS=[['Receiving',[['Squelch',0x116c,L(['0 (open)',1,2,3,4,5,6,7,8,9]),0,4],['Dual watch',0x1174,0,4,1],['Side A shows',0x1140,MODE,4,1],['Side B shows',0x1140,MODE,5,1],['Channel in use, side A',0x1141,'ch',0,8],['Channel in use, side B',0x1142,'ch',0,8],['Scan resumes',0x1170,[[1,'After the signal'],[0,'After some seconds'],[2,'Never: stays on a signal']],2,2]]],
 ['FM broadcast',[['A signal interrupts FM broadcast',0x1174,0,6,1],['Tuned to, MHz',FMCUR,'fm',0,8],['FM broadcast allowed *',0x116f,0,2,1]]],
 ['Transmitting',[['Time limit',0x116e,L(['Off','30 s','1 min','1 min 30 s','2 min','2 min 30 s','3 min','3 min 30 s','4 min','4 min 30 s']),0,4],['PTT transmits on',0x116d,L(['The side that received last','The selected side']),0,1],['VOX',0x1175,0,7,1],['VOX level',0x1175,L(['1 of 7','2 of 7','3 of 7','4 of 7','5 of 7','6 of 7','7 of 7']),0,3],['VOX ends after',0x1175,L([...Array(10).keys()].map(i=>(i+1)/2+' s')),3,4],['Roger beep *',0x116f,0,6,1]]],
 ['Sounds',[['Startup beep',null,'No switch: none is known in its maker’s firmware'],['Key beep',0x116d,0,7,1],['Voice prompts',null,'None: the memory has a switch for them, but it does nothing on this radio']]],
 ['Screen',[['Light',0x1170,L(['Off','On','Automatic']),0,2],['Brightness',0x1174,L(['1 of 7','2 of 7','3 of 7','4 of 7','5 of 7','6 of 7','7 of 7']),0,3],['Channels show',0x1170,L(['Frequency','Channel number','Name']),4,2],['Start picture',0x116d,L(['None','Battery voltage','Your text']),3,2],['Text, line 1',TXT,'txt',0,8],['Text, line 2',TXT+16,'txt',0,8]]],
 ['Radio',[['Battery saver',0x1176,L(['Off','1:1','1:2','1:4']),2,2],['Keys lock by themselves',0x1174,0,5,1],['The lock covers',0x1176,L(['Everything','PTT','The keys','The keys and side keys']),0,2]]]];
const gbit=([,a,,l,n])=>img[a]>>l&(1<<n)-1,pbit=([,a,,l,n],v)=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|v<<l&k},done=()=>{touch();draw()};
const hasSet=()=>!blank(0x116c,11),none=(m,h)=>page(m,el('h2',{textContent:h}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
const pickOf=(v,c,to)=>sl(v,c.some(([k])=>k===v)?c:[[v,`as on the radio (${v})`],...c],to);
const region=()=>({0:'136 to 174 and 400 to 480 MHz',3:'144 to 146 and 430 to 440 MHz (Europe)',4:'144 to 148 and 420 to 450 MHz (USA)'})[img[0x191e]&15];
const sends=t=>{const r=img[0x191e];return r===255||!([3,4].includes(r&15))||(r&15?(r&15)===4?[[14400000,14800000],[42000000,45000000]]:[[14400000,14600000],[43000000,44000000]]:RX).some(([a,b])=>t>=a&&t<=b)};
function ctl(r){const[,a,k]=r;if(a===null)return noSound(k);
 if(k==='ch')return inp(img[a]+1,v=>{if(!/^\d+$/.test(v.trim())||+v<1||+v>NCH){say(`Channels are 1 to ${NCH}.`);return false}img[a]=+v-1;done()},{inputMode:'numeric'});
 if(k==='fm')return inp((rd32(a)/1e5).toFixed(1),v=>{const f=fmHz(v);if(f===null)return false;wr32(a,f*1e4);done()},{inputMode:'decimal'});
 // The last of the 16 places doesn't show, and line 1 is in the memory twice
 if(k==='txt')return inp(gname(a,16),v=>{v=plain(v).slice(0,15);pname(a,16,v,32);if(a===TXT)pname(0x1160,12,v,32);done()},{maxLength:15});
 const v=gbit(r),to=v=>{pbit(r,+v);done()};return k?pickOf(v,k,to):el('input',{type:'checkbox',checked:v===1,onchange(e){to(e.target.checked?1:0)}})}
function settings(m){if(!hasSet())return none(m,'Settings');
 page(m,...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('p',{className:'note',textContent:`When this file was read, the radio transmitted on ${region()||'a range this program doesn’t know'}. That is set in the radio. This program never writes it, so an unlocked radio stays unlocked. GigaParts, who sell it, have their own way to unlock it for MARS and CAP.`}),
  el('p',{className:'note',textContent:'* Not in the radio’s menu. RT Systems’ program for this radio says that this place switches FM broadcast; CHIRP, going by a relative, says that it removes the tail noise. Roger beep is known from the relative. Leave them as they are if you don’t need them.'}),
  el('p',{className:'note',textContent:'Whether side A or B is selected can’t be set: the radio always starts with B after it was programmed.'}),
  el('p',{className:'note',textContent:'Power, width, tones and busy lock belong to a channel. Write radio sends the settings together with the channels.'}))}
/* ---------- FM broadcast ---------- */
const fmradio=m=>fmpage(m,{n:NFM,fa:i=>FM+4*i+2,na:()=>FM,nl:0,pad:32,get:i=>bit(FMAP,i)?Math.round(rd32(FM+4*i)/1e4):0,put:(i,f)=>{wr32(FM+4*i,f*1e4);put1(FMAP,i,1)},ok:()=>true,first(){},
 how:'Hold # for FM broadcast, and hold it again to leave. There, # changes between this list and tuning by frequency, and Up and Down go to the next station or tune. The radio has 24 places and keeps no names for them.'});
/* ---------- buttons ---------- */
// All of them are fixed in its maker's firmware: a page to look them up
function buttons(m){page(m,el('h2',{textContent:'Buttons'}),keygrid([['Upper side key','Flashlight','–'],['Lower side key, MONI','–','Monitor'],['A/B','Switches side A and B; in the menu, back','–'],['MENU','Menu; with 1 to 9 or 0 after it, menu 1 to 10','Saves the VFO in a channel'],['*','–','Locks the keys, 2 seconds'],['#','Channels or VFO; in FM, list or frequency','FM broadcast']],()=>null),
 el('p',{className:'note',textContent:'As the radio’s manual gives them. None can be changed: neither the radio’s menu nor its memory has a place for that. Which keys the lock covers is on the Settings page.'}),
 el('p',{className:'note',textContent:'Power, Weather and Spectrum, as on the side keys of MIKA and KITSUNE radios, aren’t possible with this firmware. Power is menu 9: press MENU, then 9.'}))}
/* ---------- VFO ---------- */
const VFO=[['Side A, 2 m',0x10bc,0],['Side A, 70 cm',0x10e6,1],['Side B, 2 m',0x10fb,0],['Side B, 70 cm',0x1125,1]],WIDTH=L(['25 kHz','20 kHz','12.5 kHz']),BUSY=L(['Off','On a signal with another tone','On any signal']),STEP=L([2.5,5,6.25,10,12.5,25,50,100].map(k=>k+' kHz'));
function vfos(m){if(!hasSet())return none(m,'VFO');const dl=el('datalist',{id:'tones'},...CTC.map(t=>el('option',{value:t}))),bits=(a,l,n,c)=>pickOf(img[a]>>l&(1<<n)-1,c,v=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|+v<<l;done()});
 const tone=(a,rx)=>inp(rx?rxt(a):txt(a),v=>{if(tenc(v)===null){say('A tone is 60.0 to 260.0 Hz, or a DCS code such as D023N.');return false}wtone(a,v,rx);done()},{list:'tones',placeholder:'none'});
 page(m,...VFO.flatMap(([t,a,u])=>{const f=(n,e)=>{const r=field(n,e);e.setAttribute('aria-label',`${t}: ${n}`);return r},[lo,hi]=RX[u],d=rd32(a+4)-rd32(a),sh=[[0,'None'],...[60000,-60000,500000,-500000].map(s=>[s,(s>0?'+':'−')+Math.abs(s)/1e5+' MHz'])];
  const set=(rx,s)=>{wr32(a,rx);wr32(a+4,rx+s);wr32(a+15,Math.abs(s))};
  return[el('h2',{textContent:t}),el('fieldset',{},...f('Frequency',inp(mhz(rd32(a)),v=>{const n=hz(v);if(n===null||n<lo||n>hi){say(`This VFO is for ${mhz(lo)} to ${mhz(hi)} MHz.`);return false}set(n,d);done()},{inputMode:'decimal'})),
   ...f('Shift',sl(d,sh.some(([k])=>k===d)?sh:[[d,(d>0?'+':'−')+Math.abs(d)/1e5+' MHz'],...sh],v=>{set(rd32(a),+v);done()})),...f('TX tone',tone(a,false)),...f('RX tone',tone(a,true)),...f('Power',bits(a+12,6,2,L(['High','Medium','Low']))),...f('Width',bits(a+12,4,2,WIDTH)),...f('Busy lock',bits(a+12,2,2,BUSY)),...f('Step',bits(a+14,0,4,STEP)))]}),
  el('p',{className:'note',textContent:'What each side starts with in frequency mode, for each band. The radio changes these itself while you tune.'}),dl)}
/* ---------- cable ---------- */
// To the radio FE FE EE EF, a command, FD; from it FE FE EF EE. A block has its address in 4 bytes, its length in 2, and a sum
const HEAD=[0xfe,0xfe,0xef,0xee],cmd=c=>[0xfe,0xfe,0xee,0xef,c,0x55,0x56,0x37,0x38,0xfd],same=(r,b)=>b.every((v,i)=>r[i]===v),OK=[...HEAD,0xe6,0,0xfd],where=a=>[0,0,a>>8,a&255,0,BL],chk=b=>-b.reduce((s,v)=>s+v,0)&255;
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on, wait until it shows its frequencies, and try again.';
let other='',mode=0;const text=b=>String.fromCharCode(...b).replace(/[^ -~]+/g,' ').trim();
const leave=async()=>{try{await xf(cmd(0xe5),0,1)}catch(e){}mode=0;await nap(150)};
async function enter(m,n=4){other='';for(let t=0;t<n;t++){if(stop)throw new Err('');const r=await xf(cmd(0xe0),36,900,true);
  if(r.length>=9&&same(r,[...HEAD,0xe1])){const who=text(r.slice(5,9));if(who!=='UV78'){other=who||'?';await leave();throw new Err(`This radio calls itself “${other}”, and not UV78 as the QRZ-1 does. It is left alone. Nothing was changed.`)}
   const q=await xf(cmd(m),7,2000,true);if(q.length===7&&same(q,OK)){mode=m;return true}}
  await leave();await nap(400)}return false}
const open=p=>api('/open?baud=57600&port='+encodeURIComponent(p)),RD=0xe2,WR=0xe3;
const bye=async()=>{await leave();try{await api('/close')}catch(e){}};
async function hello(p){await open(p);mode=0;if(!await enter(RD,8))throw new Err(LOST)}
async function who(p){await open(p);mode=0;try{if(!await enter(RD,3))return null;await bye();return{fw:''}}catch(e){if(other)return null;throw e}}
// A block whose sum is wrong is read again until it comes twice the same
async function rd(a){let last=null;for(let t=0;t<6;t++){if(mode!==RD&&!await enter(RD))break;const r=await xf([0xfe,0xfe,0xee,0xef,0xeb,...where(a),0xfd],BL+13,1200,true);
  if(r.length===BL+13&&same(r,[...HEAD,0xe4])&&r[BL+12]===0xfd){const d=r.slice(11,11+BL);if(same(r.slice(5),where(a))&&chk(r.slice(5,11+BL))===r[11+BL]||last&&d.every((v,i)=>v===last[i]))return d;last=d}
  else if(t){await leave();await nap(300)}}
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=BL){if(stop)throw new Err('');if(!(a&0xff))step(name,f0+(f1-f0)*a/SIZE);d.set(await rd(a),a)}
 if(!looks(d)||d.every(v=>v===d[0]))throw new Err('What the radio sent doesn’t look like a QRZ-1’s memory, so it is left alone.');return d}
// All blocks in order, as its maker's program does it. That one leaves out 0x1680 to 0x193f, the frequency limits and the calibration: so are they here, always
const OUT=[...Array(SIZE/BL).keys()].map(k=>k*BL).filter(a=>a<LIM||a>=TXT);
async function put(d,f0,f1){await leave();if(!await enter(WR,8))throw new Err('The radio didn’t take the write command. Nothing was changed. Switch it off and on and try again.');
 for(let k=0;k<OUT.length;k++){const a=OUT[k],b=[...where(a),...d.slice(a,a+BL)];if(!(k&7))step('Writing… Don’t touch the cable.',f0+(f1-f0)*k/OUT.length);
  const r=await xf([0xfe,0xfe,0xee,0xef,0xe4,...b,chk(b),0xfd],7,2500,true);if(!(r.length===7&&same(r,OK))){mode=0;throw new Err('The radio didn’t confirm a block, so only a part is changed now. Switch it off and on and choose Write radio again. Backups… at the top has the copy from just before.')}}
 step('Asking the radio again…',f1);await leave();await nap(1000);if(!await enter(RD,12))throw new Err('Everything was sent, but the radio didn’t answer afterwards, so it couldn’t be checked. Switch it off and on, then choose Write radio once more: if all is well, it says that there is nothing to write.')}
// Channels and what the pages show come from the file; everything else stays as it is on the radio
const ROWS=SETS.flatMap(([,R])=>R).filter(r=>r[1]!==null&&typeof r[2]!=='string'),CHANS=[[0,21*NCH],[AV,25],[SK,25],[NX,10*NCH]],TEXTS=[[TXT,32],[0x1160,12]],LIVE=[...VFO.map(v=>[v[1],19]),[FMCUR,4],[0x1140,4]];
function plan(old){const want=old.slice(),src=fmFix(img.slice()),take=[...CHANS];if(hasSet()){take.push(...TEXTS,...VFO.map(v=>[v[1],19]),[FMCUR,4],...USE.map(a=>[a,1]))}
 if(hasSet()||src[FMAP]|src[FMAP+1]|src[FMAP+2])take.push([FM,4*NFM],[FMAP,3]);	// a new list without stations leaves those of the radio
 for(const[a,n]of take)want.set(src.subarray(a,a+n),a);if(hasSet())for(const[,a,,l,n]of ROWS){const k=(1<<n)-1<<l;want[a]=want[a]&~k|src[a]&k}
 // a side in channel mode has to have the channel it is on
 const first=[...Array(NCH).keys()].find(hasCh);for(const a of USE)if(!(want[a]<NCH&&hasCh(want[a])))want[a]=first;
 // the radio may change its VFOs and channels in use by itself: they are written, but not held against it afterwards
 const eq=b=>want.every((v,i)=>v===b[i]),live=i=>LIVE.some(([a,n])=>i>=a&&i<a+n);return eq(old)?[]:[{name:'Channels and settings',size:OUT.length*BL,write:(a,b)=>put(want,a,b),good:b=>want.every((v,i)=>v===b[i]||live(i))}]}
addRadio({id:'qrz1',name:'Explorer QRZ-1',short:'QRZ-1',nch:NCH,nameLen:10,ext:'.img',accept:'.img,.bin,.QRZ1,.qrz1',setWord:'',modes:[['FM','FM']],tabs:{'FM memory':fmradio,Settings:settings,Buttons:buttons,VFO:vfos},
 startText:'For the Explorer QRZ-1 with the firmware it came with. Opens CHIRP’s .img files and the .QRZ1 files of RT Systems. Files saved here open in CHIRP too.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A QRZ-1 .img file starts at 8,864 bytes, a .QRZ1 file has 74,856. The files of the TYT TH-UV88 can’t be opened.',
 how:'Switch the radio on normally, set the volume low and push the plug all the way in. No keys to hold.',after:'If the radio doesn’t show the changes, switch it off and on.',
 blank:blankImg,parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...(c.narrow?[]:field('20 kHz wide',el('input',{type:'checkbox',checked:!!c.w20,onchange(e){c.w20=e.target.checked;up()}}))),...field('Busy lock',pickOf(c.busy||0,BUSY,v=>{c.busy=+v;up()})),...field('Step in VFO',pickOf(c.step??1,STEP,v=>{c.step=+v;up()})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx;if(!can(c.rx)||t&&!can(t))n.push('This radio does 136 to 174 and 400 to 480 MHz only.');else if(t&&!sends(t))n.push(`When this file was read, the radio transmitted on ${region()} only. If it was unlocked since then, read it again.`);
  if(t>46755000&&t<46772500&&t%2500===1250)n.push('GMRS 8 to 14 allows half a watt and narrow only. The maker’s firmware doesn’t see to that: set Low and 12.5 kHz.');return n},
 fit(c){if(c.mode!=='FM')return c.mode+', which this radio can’t do';if(!can(c.rx)||c.perm!==1&&c.tx&&!can(c.tx))return'outside 136 to 174 and 400 to 480 MHz';return{...c,name:plain(c.name).slice(0,10).trimEnd()}},
 picker:()=>({el:null,say:'Names are cut to 10 characters.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>rd(i*BL),why:'Do this once, before you change anything. It holds what looks like the calibration, which is unique to your radio.',say:'This reads channels, all settings, the frequency limits and the tables that look like the calibration. The firmware isn’t in it.'},
 noFw:'There is no KITSUNE firmware for this radio, and nothing here installs one. No firmware file of its maker for the QRZ-1 is known, and none that others have written. The files for its relative, the TYT TH-UV88, are for another radio, and that family was made with more than one processor. It keeps the firmware it came with. Menu 27 on the radio shows which version that is.',
 help:[['Changing channels and settings on a QRZ-1','Switch the radio on normally, then Read radio, edit, Write radio. Everything is read back and compared afterwards.','The radio keeps its maker’s firmware, so the menus and buttons of MIKA and KITSUNE are not on it.','The frequency limits and the tables that look like the calibration are in the backup, but they are never written.'],
  ['On the radio','Its powers are 5, 2 and 1 W, as its manual gives them.','Three widths: 25 kHz, 20 kHz and 12.5 kHz. The radio calls them Wide, Medium and Narrow, in menu 21.','A channel that is receive only has no transmit frequency.','Two settings sound alike. Dual watch here is menu 5, Dual RX: the radio listens on both sides. “A signal interrupts FM broadcast” is menu 25, which the radio calls Dual Watch.','It also has places for DTMF, 2-tone and 5-tone calls. Its menu has nothing for them, so they aren’t shown here. They stay as they are.'],
  ['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Explorer QRZ-1.','.QRZ1 files are RT Systems’: they can be opened, and are saved as .img. Such a file has the channels you edited and, besides, what was on the radio before. This program takes what you edited.']],
});
})();
