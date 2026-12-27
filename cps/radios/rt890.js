// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Radtel RT-890: the 40 KB the radio keeps at 0x3C1000 (settings, 999 channels, DTMF), as CHIRP's .img files hold it.
// Layout and cable commands follow the Apache-2.0 open firmware for this radio and the published CHIRP memory map.
// MIKA and Radtel's own firmware share both.
(()=>{
'use strict';
const SIZE=0xA000,BASE=0x3C1000,NCH=999,LISTS=8,EX=0x100,LS=0x9000,NFM=40,MAGIC890=0xA12B,NOTX=1000000;	// NOTX: 10 MHz, below 136 MHz, where the firmware refuses to key
const o=i=>0x1000+32*i,all890=()=>all(NCH,hasCh);
const hasCh=i=>{const f=rd32(o(i));return f!==0&&f!==0xffffffff&&!(img[o(i)+16]&1)};
const tin=v=>{const k=v>>12,x=v&4095;return k===0&&x?(x/10).toFixed(1):k===1||k===2?'D'+(x&511).toString(8).padStart(3,'0')+(k===1?'N':'I'):''};
const tout=s=>{const v=tenc(s);if(!v)return 0x3000;const k=v>>12,x=v&4095;return k===1?x:(k===2?0x1800:0x2800)|x&511};
const MODES=['FM','AM','LSB','USB'];
function getCh(i){const a=o(i),f=img[a+16],tx=rd32(a+6),no=tx===NOTX||tx===0||tx===0xffffffff;
 return{name:gname(a+22,10),rx:rd32(a),tx:no?0:tx,perm:no?1:0,mode:MODES[f>>1&3],narrow:!!(f&128),rxt:tin(rd16(a+4)),txt:tin(rd16(a+10)),high:!(f&64),mid:!!(f&64)&&img[a+17]===77,scan:!!(f&32),busy:f>>3&3,lists:img[a+19],scr:img[a+18],enc:img[a+15]>>6,mute:img[a+15]&32?img[a+15]&16?2:1:0,gol:rd32(a+12)&0xffffff,cc:1,ts:0,contact:-1,group:-1}}
function setCh(i,c){const a=o(i);if(!hasCh(i))img.fill(0,a,a+32);const no=c.perm===1||!c.tx;
 wr32(a,c.rx);wr16(a+4,tout(c.rxt));wr32(a+6,no?NOTX:c.tx);wr16(a+10,tout(c.txt));
 img[a+16]=Math.max(0,MODES.indexOf(c.mode))<<1|(c.busy||0)<<3|(c.scan?32:0)|(c.high?0:64)|(c.narrow?128:0);img[a+17]=c.mid&&!c.high?77:img[a+17]===77?0x11:img[a+17];img[a+19]=c.lists||0;if(c.scr!==undefined){img[a+18]=c.scr;wr32(a+12,((c.gol&0xffffff)|(c.mute===2?0x10000000:0)|(c.mute?0x20000000:0)|(c.enc&3)*0x40000000)>>>0)}pname(a+22,10,c.name,32)}
const clear=i=>{img.fill(255,o(i),o(i)+22);img.fill(32,o(i)+22,o(i)+32)};
// CHIRP keeps comments beside the memory, by channel number: they go with their channel
const note=(i,v)=>{const m=extra&&extra.mem_extra,k=String(i+1).padStart(4,'0')+'_comment';if(!m)return'';const w=m[k];if(v!==undefined){if(v)m[k]=v;else delete m[k]}return w||''};
function delCh(i){clear(i);note(i,null)}
function swapCh(a,b){const t=img.slice(o(a),o(a)+32);img.copyWithin(o(a),o(b),o(b)+32);img.set(t,o(b));const n=note(a),m=note(b);note(a,m||null);note(b,n||null);for(const p of[0x3c,0x3e]){const v=rd16(p);if(v===a)wr16(p,b);else if(v===b)wr16(p,a)}}
/* ---------- files ---------- */
const MAGIC=[0,255,...[...'chirp'].map(c=>c.charCodeAt(0)),0xee,...[...'img'].map(c=>c.charCodeAt(0)),0,1];
const looks=d=>{let ok=0,bad=0;for(let i=0;i<NCH;i++){const a=0x1000+32*i,f=(d[a]|d[a+1]<<8|d[a+2]<<16|d[a+3]<<24)>>>0;if(f===0||f===0xffffffff||d[a+16]&1)continue;f>=1000000&&f<=130000000?ok++:bad++}return bad===0&&(ok>0||d[0x1003]===255)};
function parse(d){if(d.length>=0x400000){const s=d.slice(BASE,BASE+SIZE);return looks(s)&&s.some(x=>x!==255)&&d.length===0x400000?{img:s}:null}
 if(d.length<SIZE||d.length>0x40000||d.length===0x43400)return null;const s=d.slice(0,SIZE);if(!looks(s))return null;let ex=null;
 for(let i=SIZE;i<=Math.min(d.length-MAGIC.length,SIZE+256);i++)if(MAGIC.every((m,k)=>d[i+k]===m)){try{ex=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(new TextDecoder().decode(d.slice(i+MAGIC.length))),c=>c.charCodeAt(0))))}catch(e){}break}
 if(d.length!==SIZE&&!ex&&d.length!==SIZE+128)return null;return{img:s,extra:ex}}
// As CHIRP writes it, so the file opens there too (this is the name of CHIRP's RT-890 driver)
function build(m,plainFile){const meta=!plainFile&&extra&&extra.vendor?extra:{mem_extra:{},rclass:'DynamicRadioAlias',vendor:'Radtel',model:'RT-890 M7OCM',variant:'',chirp_version:'next-20260220'};
 return[m,new Uint8Array(MAGIC),btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(meta).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')))))]}
/* ---------- settings ---------- */
const bits=(a,s,n)=>[()=>img[a]>>s&(1<<n)-1,v=>{const m=(1<<n)-1<<s;img[a]=img[a]&~m|v<<s&m}];
const TIMER=['Off','5 s','10 s',...[...Array(40)].map((_,k)=>{const s=15*(k+1);return s<60?s+' s':Math.floor(s/60)+' min'+(s%60?` ${s%60} s`:'')})];
const KEYS=['Nothing','Monitor','Copy frequency','Reverse: repeater mode','FM broadcast, station list','Local alarm','Remote alarm','Weather','Send tone','Roger beep','FM broadcast','Scan','Flashlight','AM fix','VOX','Power','Squelch','Dual watch','Backlight','Frequency step','Key beep','Scan list on/off','DTMF code heard','Dual display','Show TX frequency','Lock keys','Spectrum','Next theme','AGC mode','Night Red on/off','Microphone','Mode: FM, AM, SSB','Wide / narrow','Switch A/B','Channels / VFO'];
const num=n=>[...Array(n)].map((_,i)=>String(i)),hasSet=()=>!blank(0x30,0x20)&&img.subarray(0x30,0x50).some(x=>x);
// What MIKA adds is in the same 40 KB since V2.2: its own settings at 0x100, scan list names and FM presets at 0x9000
const hasEx=()=>rd16(EX+22-1)===MAGIC890,hasLs=()=>rd16(LS)===MAGIC890,has30=()=>hasEx()&&!!(img[EX]&8);	// bit 3: MIKA V3.0 has set what all MIKA and KITSUNE radios share
function addEx(){img.set([13,10,11,33,34,2,7,15,14,3,29,24,25,23,22,39,94,68,17,143,0,43,161,2,11,34],EX)}
function addLs(){if(!hasLs()){img.fill(255,LS,LS+0x1000);wr16(LS,MAGIC890)}}
const val=(get,set,p={})=>[[get,set],p],STEP=['250 Hz','1.25 kHz','2.5 kHz','5 kHz','6.25 kHz','10 kHz','12.5 kHz','20 kHz','25 kHz','50 kHz','100 kHz','500 kHz','1 MHz','5 MHz','10 Hz'];
const one=(a,s,n)=>{const[g,p]=bits(a,s,n);return[()=>Math.max(0,g()-1),v=>p(v+1)]};
const all8=[()=>img[EX+15]&1?8:img[EX]>>5,v=>{img[EX+15]=img[EX+15]&~1|(v===8?1:0);if(v<8)img[EX]=img[EX]&31|v<<5}];
const listNames=()=>[...Array(LISTS).keys()].map(lname);
// [heading, rows]. A row: name, [get, set], choices (0: on or off), then the number of the radio's menu and MIKA's own settings only
const SETS=()=>[['Receiving',[['Squelch',bits(0x32,4,4),['0 (open)',...num(10).slice(1)],1],['Frequency step',bits(0x31,0,4),STEP,2],['Scan list',all8,[...listNames(),'All channels marked Scan'],14,1],['Scan resumes',one(EX,0,2),['After the signal','After 5 seconds','Never: stays on a signal'],16,1],['Scan: delay on each channel',bits(EX+19,2,6),num(62),17,1],['Scan: direction',bits(0x3b,4,1),['Up','Down'],18],['Dual watch',bits(0x3b,6,1),0],['Dual display',bits(0x32,0,1),0,20],['Weather alert',bits(0x32,1,1),0,21],['AM fix',bits(EX,2,1),0,0,1],['Side A shows channels',bits(0x3b,1,1),0],['Side B shows channels',bits(0x3b,2,1),0]]],
 ['Transmitting',[['Time limit',bits(0x35,0,8),TIMER,24],['VOX',bits(0x44,3,1),0],['VOX level (0 is most sensitive)',bits(0x36,4,4),num(10),25],['VOX ends after',bits(0x36,0,4),num(10),26],['Microphone',bits(EX+15,1,6),num(32),27,1],['Quiet tail',bits(0x44,4,1),0,23],['Roger beep',bits(0x31,5,2),['Off','Tone 1','Tone 2','Send ID'],28],['TX priority',bits(0x31,7,1),['Selected side','Busy side'],29],['Repeater mode',bits(0x32,2,2),['Normal','Talkaround','Reverse'],9],['Send tone, Hz',[()=>rd16(0x37),v=>wr16(0x37,v)],[[1000,'1000'],[1450,'1450'],[1750,'1750'],[2100,'2100']]]]],
 ['Sounds',[['Startup beep',bits(0x30,3,1),0,40],['Key beep',bits(0x30,1,1),0,33],['Voice prompts',bits(0x30,2,1),0,34]]],
 ['Screen',[['Color theme',bits(EX+20,0,8),THEMES,30,1],['Light goes off after',bits(0x33,0,8),['Always on',...TIMER.slice(1)],31],['Standby screen',bits(EX+23,0,8),['Black','Darkest','Very dim','Dim','Less dim'],32,1],['Scan lamp: flashes while scanning',[()=>img[EX+15]>>7^1,v=>{img[EX+15]=img[EX+15]&127|(v?0:128)}],0,19,1],['Battery saver',bits(0x31,4,1),0,35],['Start picture',bits(0x30,7,1),0,38],['Start: voltage',bits(0x30,6,1),0,39],['Start: text',bits(0x30,5,1),0,41]]],
 ['Radio',[['Keys lock after',bits(0x34,0,8),['Never',...TIMER.slice(1)],36],['FM standby: channels interrupt the music',bits(0x3b,7,1),0,37]]],
 ['Squelch tuning',[['Uses',bits(EX+19,0,2),['Signal','Signal and noise','Signal and glitch','All three'],48,1],['Signal',bits(EX+16,0,8),num(255),49,1],['Noise',bits(EX+17,0,8),num(255),50,1],['Glitch',bits(EX+18,0,8),num(255),51,1]]],
 ['DTMF',[['Delay before sending',bits(0x8d20,0,8),[...Array(21)].map((_,i)=>i*100+' ms'),43],['Length of a digit',bits(0x8d21,0,8),[...Array(18)].map((_,i)=>(i+3)*10+' ms'),44],['Send by itself',bits(0x8d22,0,8),['Off','At the start','At the end','Start and end'],45],['What is sent',bits(0x8d23,0,8),[...Array(16)].map((_,i)=>`${i+1}  ${dtmf(i)}`),46],['Show received digits',bits(0x8d24,0,1),0,47]]],
 ['Transmit allowed',[['240–320 MHz',0x55],['320–400 MHz',0x56],['480–560 MHz',0x57]].map(([n,a])=>[n,[()=>+(img[a]===0),v=>{img[a]=v?0:255}],0])]];
const DT='0123456789ABCD*#',dtmf=i=>{const a=0x8d30+16*i,n=img[a+15];return n>14?'':[...img.slice(a,a+n)].map(c=>String.fromCharCode(c)).filter(c=>DT.includes(c)).join('')};
const setDtmf=(i,v)=>{v=v.toUpperCase().replace(/\s/g,'');if([...v].some(c=>!DT.includes(c)))return say('DTMF has 0 to 9, A to D, * and #.'),false;const a=0x8d30+16*i;img.fill(255,a,a+15);[...v].forEach((c,k)=>{img[a+k]=c.charCodeAt(0)});img[a+15]=v.length};
function settings(m){if(!hasSet())return m.replaceChildren(el('div',{className:'page'},el('div',{},el('h2',{textContent:'Settings'}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}))));
 const top=$('.page')?.scrollTop||0,tch=touch,txt=(a,n)=>inp(gname(a,n).trimEnd(),v=>{pname(a,n,v,32);tch();draw()},{maxLength:n});
 const ctl=([,[get,set],opt,,own])=>{const off=own&&!hasEx();if(!opt)return el('input',{type:'checkbox',disabled:off,checked:!off&&!!get(),onchange(e){set(+e.target.checked);tch()}});
  const O=opt.map((t,k)=>Array.isArray(t)?t:[k,t]),e=sl(off?'':get(),[...(off?[['','MIKA only']]:O),...(!off&&!O.some(x=>x[0]===get())?[[get(),`Other (${get()})`]]:[])],v=>{set(+v);tch()});e.disabled=!!off;return e};
 const lab=x=>x[3]&&has30()?`${x[0]}  (menu ${x[3]})`:x[0];
 m.replaceChildren(el('div',{className:'page set'},el('div',{},
  ...(hasEx()?[]:[el('p',{className:'note',textContent:'Some settings below are MIKA’s own, and this file doesn’t have them yet. Install MIKA, let the radio start once and read it again. Or add them here with their starting values.'}),el('div',{className:'lnk'},btn('Add MIKA settings',()=>{addEx();tch();draw()}))]),
  el('h2',{textContent:'Names'}),el('fieldset',{},...field('Start-up text',txt(0,16)),...field('Personal ID'+(has30()?'  (menu 42)':''),txt(0x20,16))),
  ...SETS().flatMap(([t,L])=>[el('h2',{textContent:t}),el('fieldset',{},...L.flatMap(x=>field(lab(x),ctl(x))))]),
  el('h2',{textContent:'DTMF numbers'}),el('fieldset',{},...[...Array(16).keys()].flatMap(i=>field('Number '+(i+1),inp(dtmf(i),v=>{if(setDtmf(i,v)===false)return false;tch();draw()},{maxLength:14})))),
  el('p',{className:'note',textContent:'What the buttons do is on the Buttons page. Power, bandwidth, mode, tones, busy lock, scrambler and scan lists belong to a channel: they are on the Channels page. List names are on the Scan lists page, FM stations on the FM memory page.'}),
  el('p',{className:'note',textContent:'“Transmit allowed” opens bands outside the radio’s rated 136–174 and 400–480 MHz. 174–240 MHz, with 1.25 m, only receives: just 0.07 W come out there. Transmit only where your license lets you.'}),el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))));$('.page').scrollTop=top}
/* ---------- broadcast FM ---------- */
const fa=i=>LS+0x80+12*i;
const fmradio=m=>fmpage(m,{n:has30()?NFM:30,fa,na:i=>fa(i)+2,nl:10,pad:32,ok:hasLs,first:addLs,note:NORDS+(has30()?'':' MIKA v3.0 has room for 40 stations.')});
/* ---------- buttons ---------- */
// Button, where its press and its hold are kept; text: fixed. The side keys are where the factory had them, the rest behind MIKA's own settings
const H=i=>EX+1+i,BTNS=[['Side key 1, upper',0x41,0x40],['Side key 2, lower',0x43,0x42],['MENU','Menu',H(12)],['EXIT','Back, switch A/B',H(13)],['▲ ▼','Channel, frequency','Keeps going'],...[1,2,3,4,5,6,7,8,9,0].map(k=>[String(k),'Digit',H(k)]),['*',EX+24,H(10)],['#',EX+25,H(11)]];
const STD=[[0x40,26],[0x41,15],[0x42,1],[0x43,7],...[10,11,33,34,2,7,15,14,3,29,24,25,23,22].map((v,i)=>[H(i),v]),[EX+24,11],[EX+25,34]];
function buttons(m){const P=(...k)=>m.replaceChildren(el('div',{className:'page set'},el('div',{},...k)));
 if(!hasSet()||!hasEx())return P(el('h2',{textContent:'Buttons'}),el('p',{textContent:'What the buttons do is not in what is open. It is there after MIKA has been installed and has started once: then choose Read radio.'}));
 const top=$('.page')?.scrollTop||0,n=has30()?KEYS.length:33,swap=(a,b)=>{const t=img[a];img[a]=img[b];img[b]=t};
 const pick=a=>typeof a==='string'?el('span',{className:'note',textContent:a}):sl(img[a],[...KEYS.slice(0,n).map((t,k)=>[k,t]),...(img[a]>=n?[[img[a],`Other (${img[a]})`]]:[])],v=>{img[a]=+v;touch()});
 const g=el('fieldset',{},...['Button','Short press','Hold down'].map(t=>el('b',{textContent:t})),...BTNS.flatMap(([t,p,h])=>[el('span',{textContent:t}),pick(p),pick(h)]));g.style.gridTemplateColumns='160px 1fr 1fr';
 P(el('h2',{textContent:'Buttons'}),g,el('p',{className:'note',textContent:STDKEYS+' What * and # do when pressed can be changed since MIKA v3.0.'}),
  el('div',{className:'lnk'},btn('Swap side key 1 and 2',()=>{swap(0x40,0x42);swap(0x41,0x43);touch();draw()}),btn('Standard buttons',()=>{for(const[a,v]of STD)img[a]=v<n?v:0;touch();draw()})),
  el('p',{className:'note',textContent:'Write radio sends this together with the channels and settings.'+(has30()?' On the radio it is in the menu, from 63 on.':'')}));$('.page').scrollTop=top}
/* ---------- scan lists ---------- */
const inList=l=>all890().filter(i=>img[o(i)+19]>>l&1);
const lname=l=>hasLs()&&img[LS+16+10*l]>32&&gname(LS+16+10*l,10)||`List ${l+1}`;
function lists(m){listview(m,[['#','n'],['Scan list'],['Channels','n']],[...Array(LISTS).keys()],l=>[l+1,lname(l),inList(l).length],[],()=>{const l=sel,M=inList(l),flip=(i,on)=>{img[o(i)+19]=img[o(i)+19]&~(1<<l)|(on?1<<l:0);if(on)img[o(i)+16]|=32;touch();draw()};
 const add=el('input',{placeholder:'Type a channel name or slot',list:'chans',onchange(){const v=add.value.trim(),n=/^(\d+)\b/.exec(v),i=n&&+n[1]<=NCH&&hasCh(+n[1]-1)?+n[1]-1:all890().find(k=>gname(o(k)+22,10).trimEnd().toLowerCase()===v.toLowerCase());if(i===undefined||i<0)return say('No channel by that name.');flip(i,1)}});
 return[el('h2',{textContent:`Scan list ${l+1}`}),el('fieldset',{},...field('Name',inp(lname(l),v=>{addLs();pname(LS+16+10*l,10,v,32);touch();draw()},{maxLength:10})),...field('Add channel',add)),el('datalist',{id:'chans'},...all890().map(k=>el('option',{value:`${k+1} ${getCh(k).name}`}))),el('div',{className:'mem'},...M.map(i=>el('div',{},el('span',{textContent:`${i+1}  ${getCh(i).name}`}),el('button',{textContent:'×','aria-label':'Remove',onclick(){flip(i,0)}})))),el('p',{className:'note',textContent:'A channel can be in several lists. Only channels with Scan on are scanned, whatever list they are in. Names need MIKA V2.2.'})]})}
/* ---------- cable ---------- */
async function read(k){for(let t=0;t<4;t++){const c=[0x52,k>>8&255,k&255,0];c[3]=sum(c,3);const r=await xf(c,132,1200,t>0);if(r.length===132&&r[0]===0x52&&r[1]===(k>>8&255)&&r[2]===(k&255)&&sum(r,131)===r[131])return r.slice(3,131);if(r.length&&r[0]===255&&r.length<8&&t>1)throw new Err('The radio is in firmware update mode, or refused to answer. Switch it off and on without touching PTT or the side keys.')}throw new Err('No answer from the radio. Switch it on normally, wait until it shows its frequencies, and check that the plug is pushed all the way in.')}
let since=0;	// when the radio first answered
async function hello(p){await api('/open?port='+encodeURIComponent(p));for(let t=0;t<5;t++){const r=await xf([0x35,0x38,5,0x10,0x82],1,800,true);if(r[0]===6){since=Date.now();return}await new Promise(f=>setTimeout(f,200))}throw new Err('No answer from the radio. Switch it on normally, wait until it shows its frequencies, and check that the plug is pushed all the way in.')}
const bye=async()=>{try{await xf([0x35,0x38,5,0xee,0x60],0,1)}catch(e){}try{await api('/close')}catch(e){}};
// Which radio is it? A read of the first block changes nothing. This one answers with a block of 128 bytes, an RT-4D with 1,024
// 1.2 s between two questions, no less: one that comes while an RT-4D with KITSUNE v2.7 restarts leaves it standing at its start picture
async function who(p){await api('/open?port='+encodeURIComponent(p));let u=null;for(let t=0;t<4;t++){const r=await xf([0x52,0,0,0x52],1028,1200,true);if(r.length===132&&r[0]===0x52&&!r[1]&&!r[2]&&sum(r,131)===r[131]){await bye();return{fw:''}}if(r.length===1&&r[0]===255)u='update';else if(r.length===1028)return null;else if(r.length)await new Promise(f=>setTimeout(f,300))/* the end of an older answer */}return u}
async function readAll(name,f0,f1){const n=new Uint8Array(SIZE);for(let i=0;i<SIZE;i+=128){if(stop)throw new Err('');n.set(await read((BASE+i)/128),i);if(!(i&1023))step(name,f0+(f1-f0)*i/SIZE)}if(!looks(n))throw new Err('What the radio sent doesn’t look like an RT-890’s memory, so it is left alone.');return n}
// The radio erases all 40 KB when the first block comes, so all of it is always sent
// Some firmware saves its own settings some 4.6 s after switching on, over whatever the cable just wrote: wait until that is past
async function put(d,f0,f1){while(Date.now()-since<7000){step('Waiting until the radio has started…',f0);await new Promise(f=>setTimeout(f,250))}for(let i=0;i<SIZE;i+=128){const k=i/128,c=new Uint8Array(132);c[0]=0x49;c[1]=k>>8;c[2]=k&255;c.set(d.subarray(i,i+128),3);c[131]=sum(c,131);const r=await xf(c,1,i?3000:15000,true);if(r[0]!==6)throw new Err(`The radio ${r.length?'refused':'didn’t confirm'} a block. Its memory is now incomplete. Don’t switch it off: choose Write radio again. The backup made just before is in the backups folder.`);if(!(i&1023))step('Writing…',f0+(f1-f0)*i/SIZE)}}
function plan(old,how){let want=img.slice();if(how==='channels'||!hasSet()){want=old.slice();want.set(img.subarray(0x1000,0x1000+32*NCH),0x1000);if(hasLs())want.set(img.subarray(LS,LS+0x1000),LS)}else if(img.subarray(0x8d20,0x8e60).every(x=>x===255))want.set(old.subarray(0x8ce0,0x8e60),0x8ce0);
 // A file from before MIKA V2.2 doesn't take away what the radio has
 if(!hasEx())want.set(old.subarray(EX,EX+0x20),EX);else if((old[EX+21]|old[EX+22]<<8)===MAGIC890)want[EX]=want[EX]&~8|old[EX]&8;	// whether the shared buttons were set once is the radio's to know
 if(!hasLs())want.set(old.subarray(LS,LS+0x1000),LS);
 // A slot the radio starts on that is empty now: the first channel instead
 const first=all890()[0];for(const p of[0x3c,0x3e]){const v=want[p]|want[p+1]<<8;if(v>=NCH||!hasCh(v)){want[p]=first&255;want[p+1]=first>>8}}
 const eq=(a,b)=>a.every((x,i)=>x===b[i]);return eq(want,old)?[]:[{name:how==='channels'?'Channels, scan lists and FM stations':'Channels and settings',size:SIZE,write:(a,b)=>put(want,a,b),good:now=>eq(now,want)}]}
/* ---------- firmware ---------- */
const FW=60416,enter='Switch the radio off, hold PTT and switch it on, as on all MIKA and KITSUNE radios. The screen says UPDATE MODE and the green lamp is on; it flashes during the update. If the radio has MIKA v3.0 or older, another firmware, or an update that broke off: hold both side keys instead of PTT. The screen then stays dark.',KEYS2='Switch it off, hold PTT and switch it on (MIKA v3.0 and older, or another firmware: hold both side keys)';
function check(d){if(d.length!==FW)return`RT-890 firmware has exactly ${FW.toLocaleString()} bytes; this file has ${d.length.toLocaleString()}. An .exe or .zip has to be unpacked first.`;const s=word(d,0),r=word(d,4);return s<0x20000400||s>0x20004000||r<0x08001400||r>=0x08010000||!(r&1)?'This isn’t RT-890 firmware.':''}
async function write(d){let ok=false;for(let i=0;i<60&&!ok;i++){if(stop)throw new Err('');step('Looking for the radio in update mode…',0);const r=await xf([0x52,0,0,0x52],132,400,true);if(r.length>=132)throw new Err('The radio is running normally, not in update mode. '+KEYS2+'. Nothing was changed.');ok=r.length>0&&r[0]===255}
 if(!ok)throw new Err('The radio isn’t in update mode. '+KEYS2+', and try again. Nothing was changed.');
 $('#db').replaceChildren();step('Erasing the old firmware…',.02);await new Promise(f=>setTimeout(f,200));const e=[0x39,0,0,0x55,0];e[4]=sum(e,4);if((await xf(e,1,15000,true))[0]!==6)throw new Err('The radio didn’t confirm the erase. Switch it off, hold both side keys, switch it on and install again.');
 for(let a=0;a<FW;a+=128){const c=new Uint8Array(132);c[0]=0x57;c[1]=a>>8;c[2]=a&255;c.set(d.subarray(a,a+128),3);c[131]=sum(c,131);const r=await xf(c,1,5000,true);if(r[0]!==6)throw new Err(`The radio didn’t confirm block ${a/128+1} of 472. The firmware on it is incomplete, which can be repaired: switch it off, hold both side keys, switch it on and install again.`);if(!(a&1023))step(`Writing ${a/1024+1} of 59 KB…`,.05+.95*a/FW)}}
addRadio({id:'rt890',name:'Radtel RT-890',short:'RT-890',nch:NCH,nameLen:10,ext:'.img',accept:'.img,.updat,.bin',setWord:'Scan lists',
 modes:MODES.map(m=>[m,m]),tabs:{'Scan lists':lists,'FM memory':fmradio,Settings:settings,Buttons:buttons},
 startText:'For radios with MIKA or Radtel’s own firmware. Opens the .img files CHIRP saves, the .updat files of Radtel’s program and full memory backups. Files saved here are CHIRP .img files.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',
 fileHint:'An RT-890 .img or .updat file starts at 40,960 bytes, a full memory backup has 4,194,304.',
 how:'Switch the radio on normally and wait until it shows its frequencies. No keys to hold, and don’t press any until it is finished.',after:'The radio restarts by itself.',
 blank(){const n=new Uint8Array(SIZE).fill(255);for(let i=0;i<NCH;i++)n.fill(32,o(i)+22,o(i)+32);return n},
 parse,build,summary:()=>`${all890().length} channels.`,hasCh,getCh,setCh,delCh,swapCh,dupCh(i,j){img.copyWithin(o(j),o(i),o(i)+32)},
 sets:()=>[...Array(LISTS).keys()].map(l=>({name:lname(l),m:inList(l)})).filter(z=>z.m.length),
 names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Busy lock',sl(c.busy,[[0,'Off'],[1,'Carrier'],[2,'Tone'],...(c.busy>2?[[3,'Other']]:[])],v=>{c.busy=+v;up()})),...field('Scrambler',sl(c.scr>8?0:c.scr,num(9).map((t,k)=>[k,k?t:'Off']),v=>{c.scr=+v;up()})),...field('DCS encrypt',sl(c.enc,num(4).map((t,k)=>[k,k?t:'Off']),v=>{c.enc=+v;up()})),...field('Mute code',sl(c.mute,[[0,'Off'],[1,'23 bits'],[2,'24 bits']],v=>{c.mute=+v;up()})),...(c.mute?field('Code number',inp(String(c.gol),v=>{if(!/^\d{1,8}$/.test(v)||+v>0xffffff){say('A mute code is 0 to 16777215.');return false}c.gol=+v;up()},{inputMode:'numeric'})):[])),el('div',{className:'ticks'},el('span',{textContent:'Scan lists'}),...[...Array(LISTS).keys()].map(l=>el('label',{},el('input',{type:'checkbox',checked:!!(c.lists>>l&1),onchange(e){c.lists=c.lists&~(1<<l)|(e.target.checked?1<<l:0);if(e.target.checked)c.scan=true;up()}}),lname(l)))),...(note(sel)?[el('p',{className:'note',textContent:'CHIRP comment: '+note(sel)})]:[])]},
 notes(c){const n=[],f=c.tx;if(c.rx<1000000||c.rx>130000000)n.push('Outside what this radio can receive.');if(c.perm!==1&&f){const b=f>24000000&&f<=32000000?0x55:f>32000000&&f<40000000?0x56:f>48000000&&f<=56000000?0x57:0;if(f>17400000&&f<24000000)n.push('This radio has next to no output from 174 to 240 MHz (0.07 W on 1.25 m), so MIKA only receives there.');else if(f<13600000)n.push('This radio doesn’t transmit below 136 MHz, so this one is receive only.');else if(f>56000000)n.push('Above 560 MHz the radio has no transmit calibration. Set Allow to Receive only.');else if(b&&hasSet()&&img[b]!==0)n.push('Transmitting in this band is switched off in Settings.');else if(b)n.push('Outside the radio’s rated transmit bands.')}
  if(c.perm!==1&&f>46755000&&f<46772500&&f%2500===1250)n.push('GMRS 8 to 14: MIKA always transmits narrow and with about 0.4 W here, as the FCC’s rules ask.');
  if(c.perm===1)n.push('Receive only is stored as a transmit frequency of 10 MHz, where the firmware refuses to key. In talkaround or reverse repeater mode the radio uses the receive frequency instead, so keep Repeater mode on Normal.');return n},
 fit(c){if(c.mode==='DMR')return'DMR, which this radio can’t do';if(c.mode==='SSB')return'SSB without a sideband';if(c.rx<1000000||c.rx>130000000)return'outside this radio’s range';return{...c,name:plain(c.name).slice(0,10).trimEnd()}},
 picker(){const e=sl('',[['','No scan list'],...[...Array(LISTS).keys()].map(l=>[l,lname(l)+(inList(l).length?` (has ${inList(l).length})`:'')])],()=>{});return{el:e,say:'Names are cut to 10 characters. Put them on:',done(put){if(e.value!=='')for(const i of put)img[o(i)+19]|=1<<+e.value}}},
 problems:()=>[],
 askWrite:async()=>hasSet()?'all':'channels',	// always everything the codeplug has; some files hold channels only
 hello,bye,readAll,plan,
 memory:{size:0x400000,unit:128,read,say:'This reads all 4 MB: calibration, settings, channels, fonts and voice. It takes 10 to 15 minutes.'},
 who,
 fw:{name:'MIKA v3.3',file:'MIKA_v3.3_RT-890.bin',check,write,enter,
  about:['New in v3.3: the start picture is the Shiba Inu of the new icon.','Since v3.2: the screen says PC LINK while the computer reads or writes, as on the RT-752.','Since v3.1: the update mode with PTT, as on all MIKA and KITSUNE radios. To install it over v3.0 or older, hold both side keys one last time. The lamp flashes during an update, and green while this program reads, red while it writes. It also flashes while the radio scans; menu 19 switches that off.','Since v3.0: the buttons and settings of all MIKA and KITSUNE radios, the same on each. The first start sets them once, so buttons and settings you had changed go back to the standard; the squelch, the theme, your channels and stations stay. The menu has the order and the names of the other radios. There is room for 40 FM stations. EXIT switches between A and B, # between channels and VFO, * scans, # held locks the keys.','Since v2.9: the three powers of all MIKA and KITSUNE radios. Low is 1 W, Medium about 2.5 W, High all the radio has. The menus for the strength of low power are gone.','Since v2.8: GMRS channels 8 to 14 always transmit narrow with about 0.4 W. Wide and Narrow work: before, both used the same very narrow filter.','Since v2.7: 1.25 m is receive only, because the radio puts out just 0.07 W there.','Since v2.6: EXIT ends a scan on the station you hear, or on the channel it is at, and Up and Down go on from there. The spectrum works like the RT-752’s and has the same keys. FM radio has the same keys as all the other radios: * looks for the next station, # shows the list, MENU saves.','MIKA v3.3 is a new firmware built from open source. It replaces whatever is on the radio, starts with its own fresh settings and keeps your channels. Twelve color themes, US weather channels, full-band spectrum.','Since v2.2 the spectrum always shows one whole band, without the waterfall, and up and down stop on real signals only. Settings and channels of v2.1 and v2.2 are kept.','It is for radios with circuit board 2.0. Boards marked 2.1Q need different firmware.'],
  warn:'Have you made the full backup? This version was tested in an emulator first.',
  done:'The radio starts MIKA by itself. You see the MIKA picture, and PTT transmits right away. Menu 30 changes the colors; menu 83 shows the version.',
  back:'Install the .bin of Radtel’s own firmware here in the same way. No firmware replaces the update mode, so a failed or interrupted update can always be repeated.'},
 help:[['Changing channels on an RT-890','Switch the radio on normally, then Read radio, edit, Write radio. The radio restarts by itself after a write.','A channel set to “Receive only” doesn’t transmit when you press PTT. This was checked with MIKA; other firmware may differ, so try it with a dummy load first.'],['Keys on MIKA','Held down: 0 FM broadcast, 1 scan, 2 switch A/B, 3 channels or VFO, 4 copy frequency, 5 weather, 6 power, 7 VOX, 8 reverse, 9 Night Red, # locks the keys. Side key 1 spectrum, side key 2 monitor.','Pressed: side key 1 power, side key 2 weather, * scan, # channels or VFO, EXIT goes back, and on the main screen between A and B. The Buttons page changes most of them.'],['Keys while switching on','PTT: firmware update mode, since MIKA v3.1. Both side keys: the update mode of the maker, which no firmware replaces. It works with every firmware, and also after an update that broke off.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP with its RT-890 driver.']],
});
})();
