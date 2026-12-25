// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Radtel RT-890: the 40 KB the radio keeps at 0x3C1000 (settings, 999 channels, DTMF), as CHIRP's .img files hold it.
// Layout and cable commands follow the Apache-2.0 open firmware for this radio and the published CHIRP memory map.
// MIKA and Radtel's own firmware share both.
(()=>{
'use strict';
const SIZE=0xA000,BASE=0x3C1000,NCH=999,LISTS=8,EX=0x100,LS=0x9000,NFM=30,MAGIC890=0xA12B,NOTX=1000000;	// NOTX: 10 MHz, below 136 MHz, where the firmware refuses to key
const o=i=>0x1000+32*i,all890=()=>all(NCH,hasCh);
const hasCh=i=>{const f=rd32(o(i));return f!==0&&f!==0xffffffff&&!(img[o(i)+16]&1)};
const tin=v=>{const k=v>>12,x=v&4095;return k===0&&x?(x/10).toFixed(1):k===1||k===2?'D'+(x&511).toString(8).padStart(3,'0')+(k===1?'N':'I'):''};
const tout=s=>{const v=tenc(s);if(!v)return 0x3000;const k=v>>12,x=v&4095;return k===1?x:(k===2?0x1800:0x2800)|x&511};
const MODES=['FM','AM','LSB','USB'];
function getCh(i){const a=o(i),f=img[a+16],tx=rd32(a+6),no=tx===NOTX||tx===0||tx===0xffffffff;
 return{name:gname(a+22,10),rx:rd32(a),tx:no?0:tx,perm:no?1:0,mode:MODES[f>>1&3],narrow:!!(f&128),rxt:tin(rd16(a+4)),txt:tin(rd16(a+10)),high:!(f&64),scan:!!(f&32),busy:f>>3&3,lists:img[a+19],scr:img[a+18],enc:img[a+15]>>6,mute:img[a+15]&32?img[a+15]&16?2:1:0,gol:rd32(a+12)&0xffffff,cc:1,ts:0,contact:-1,group:-1}}
function setCh(i,c){const a=o(i);if(!hasCh(i))img.fill(0,a,a+32);const no=c.perm===1||!c.tx;
 wr32(a,c.rx);wr16(a+4,tout(c.rxt));wr32(a+6,no?NOTX:c.tx);wr16(a+10,tout(c.txt));
 img[a+16]=Math.max(0,MODES.indexOf(c.mode))<<1|(c.busy||0)<<3|(c.scan?32:0)|(c.high?0:64)|(c.narrow?128:0);img[a+19]=c.lists||0;if(c.scr!==undefined){img[a+18]=c.scr;wr32(a+12,((c.gol&0xffffff)|(c.mute===2?0x10000000:0)|(c.mute?0x20000000:0)|(c.enc&3)*0x40000000)>>>0)}pname(a+22,10,c.name,32)}
const clear=i=>{img.fill(255,o(i),o(i)+22);img.fill(32,o(i)+22,o(i)+32)};
// CHIRP keeps comments beside the memory, by channel number: they go with their channel
const note=(i,v)=>{const m=extra&&extra.mem_extra,k=String(i+1).padStart(4,'0')+'_comment';if(!m)return'';const w=m[k];if(v!==undefined){if(v)m[k]=v;else delete m[k]}return w||''};
function delCh(i){clear(i);note(i,null)}
function swapCh(a,b){const t=img.slice(o(a),o(a)+32);img.copyWithin(o(a),o(b),o(b)+32);img.set(t,o(b));const n=note(a),m=note(b);note(a,m||null);note(b,n||null);for(const p of[0x3c,0x3e,0x70,0x72,0x74,0x76]){const v=rd16(p);if(v===a)wr16(p,b);else if(v===b)wr16(p,a)}}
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
const KEYS=['None','Monitor','Frequency detect','Repeater mode','Preset channel','Local alarm','Remote alarm','Weather channels','Send tone','Roger beep','FM radio','Scan','Flashlight','AM fix','VOX','TX power','Squelch level','Dual standby','Backlight','Frequency step','Key beep','Scan list on/off','DTMF decode','Dual display','Show TX frequency','Lock','Spectrum','Next color theme','AGC mode','Night mode: red, green, off','Mic gain','Modulation','Bandwidth'];
const num=n=>[...Array(n)].map((_,i)=>String(i)),hasSet=()=>!blank(0x30,0x20)&&img.subarray(0x30,0x50).some(x=>x);
// What MIKA adds is in the same 40 KB since V2.2: its own settings at 0x100, scan list names and FM presets at 0x9000
const hasEx=()=>rd16(EX+22-1)===MAGIC890,hasLs=()=>rd16(LS)===MAGIC890;
function addEx(){img.set([5,10,11,13,14,15,16,17,18,19,4,24,25,22,23,0x27,0x5e,0x44,0x11,0x8f,0,0x2b,0xa1,2],EX)}
function addLs(){if(!hasLs()){img.fill(255,LS,LS+0x1000);wr16(LS,MAGIC890)}}
const val=(get,set,p={})=>[[get,set],p],STEP=['250 Hz','1.25 kHz','2.5 kHz','5 kHz','6.25 kHz','10 kHz','12.5 kHz','20 kHz','25 kHz','50 kHz','100 kHz','500 kHz','1 MHz','5 MHz','10 Hz'];
const one=(a,s,n)=>{const[g,p]=bits(a,s,n);return[()=>Math.max(0,g()-1),v=>p(v+1)]};
const all8=[()=>img[EX+15]&1?8:img[EX]>>5,v=>{img[EX+15]=img[EX+15]&~1|(v===8?1:0);if(v<8)img[EX]=img[EX]&31|v<<5}];
const listNames=()=>[...Array(LISTS).keys()].map(lname);
// [heading, rows]. A row: name, [get, set], choices (0: on or off), then the number of the radio's menu and MIKA's own settings only
const SETS=()=>[['Receiving',[['Squelch level',bits(0x32,4,4),num(10),1],['Frequency step',bits(0x31,0,4),STEP,2],['Dual display',bits(0x32,0,1),0,17],['Dual standby',bits(0x3b,6,1),0],['Power save',bits(0x31,4,1),0,25],['Weather alert watch',bits(0x32,1,1),0,41],['AM fix',bits(EX,2,1),0,0,1],['Upper VFO shows channels',bits(0x3b,1,1),0],['Lower VFO shows channels',bits(0x3b,2,1),0]]],
 ['Squelch tuning',[['Uses',bits(EX+19,0,2),['Signal','Signal and noise','Signal and glitch','All three'],30,1],['Signal',bits(EX+16,0,8),num(255),31,1],['Noise',bits(EX+17,0,8),num(255),32,1],['Glitch',bits(EX+18,0,8),num(255),33,1]]],
 ['Transmitting',[['Time limit',bits(0x35,0,8),TIMER,21],['Microphone gain',bits(EX+15,1,6),num(32),16,1],['TX priority',bits(0x31,7,1),['Selected VFO','Busy VFO'],18],['Tail tone',bits(0x44,4,1),0,19],['Roger beep',bits(0x31,5,2),['Off','Tone 1','Tone 2','Send ID'],20],['Repeater mode',bits(0x32,2,2),['Normal','Talkaround','Reverse'],6],['VOX',bits(0x44,3,1),0],['VOX level (0 is most sensitive)',bits(0x36,4,4),num(10),23],['VOX delay',bits(0x36,0,4),num(10),24],['Send tone, Hz',[()=>rd16(0x37),v=>wr16(0x37,v)],[[1000,'1000'],[1450,'1450'],[1750,'1750'],[2100,'2100']]]]],
 ['Scanning',[['List to scan',all8,[...listNames(),'All channels marked Scan'],80,1],['Direction',bits(0x3b,4,1),['Up','Down'],26],['Delay on each channel',bits(EX+19,2,6),num(62),27,1],['Go on after a signal',one(EX,0,2),['When it ends','After 5 seconds','Stay there'],28,1],['Blink the light',bits(EX,4,1),0,29,1]]],
 ['Screen and sound',[['Color theme',bits(EX+20,0,8),THEMES,42,1],['Backlight',bits(0x33,0,8),TIMER,43],['Standby screen',bits(EX+23,0,8),['Off','Dim 1 (darkest)','Dim 2','Dim 3','Dim 4'],83,1],['Key lock after',bits(0x34,0,8),TIMER,44],['Start-up picture',bits(0x30,7,1),0,45],['Start-up voltage',bits(0x30,6,1),0,46],['Start-up tone',bits(0x30,3,1),0,47],['Start-up text',bits(0x30,5,1),0,48],['Voice prompts',bits(0x30,2,1),0,49],['Key beep',bits(0x30,1,1),0,50]]],
 ['Preset channels',[1,2,3,4].map(k=>['Preset '+k,[()=>rd16(0x6e+2*k),v=>wr16(0x6e+2*k,v)],all890().map(i=>[i,`${i+1}  ${gname(o(i)+22,10)}`])])],
 ['DTMF',[['Delay before sending',bits(0x8d20,0,8),[...Array(21)].map((_,i)=>i*100+' ms'),34],['Length of a digit',bits(0x8d21,0,8),[...Array(18)].map((_,i)=>(i+3)*10+' ms'),35],['Send by itself',bits(0x8d22,0,8),['Off','At the start','At the end','Start and end'],36],['What is sent',bits(0x8d23,0,8),[...Array(16)].map((_,i)=>`${i+1}  ${dtmf(i)}`),37],['Show received digits',bits(0x8d24,0,1),0,38]]],
 ['Transmit allowed',[['174–240 MHz',0x54],['240–320 MHz',0x55],['320–400 MHz',0x56],['480–560 MHz',0x57]].map(([n,a])=>[n,[()=>+(img[a]===0),v=>{img[a]=v?0:255}],0])],
 ['Side keys',[['Upper, long press',bits(0x40,0,8),KEYS,51],['Upper, short press',bits(0x41,0,8),KEYS,52],['Lower, long press',bits(0x42,0,8),KEYS,53],['Lower, short press',bits(0x43,0,8),KEYS,54]]],
 ['Keys, long press',['0','1','2','3','4','5','6','7','8','9','*','#','MENU','EXIT'].map((k,i)=>[k,bits(EX+1+i,0,8),KEYS,55+i,1])]];
const DT='0123456789ABCD*#',dtmf=i=>{const a=0x8d30+16*i,n=img[a+15];return n>14?'':[...img.slice(a,a+n)].map(c=>String.fromCharCode(c)).filter(c=>DT.includes(c)).join('')};
const setDtmf=(i,v)=>{v=v.toUpperCase().replace(/\s/g,'');if([...v].some(c=>!DT.includes(c)))return say('DTMF has 0 to 9, A to D, * and #.'),false;const a=0x8d30+16*i;img.fill(255,a,a+15);[...v].forEach((c,k)=>{img[a+k]=c.charCodeAt(0)});img[a+15]=v.length};
let setsTouched=false;
function settings(m){if(!hasSet())return m.replaceChildren(el('div',{className:'page'},el('div',{},el('h2',{textContent:'Settings'}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}))));
 const top=$('.page')?.scrollTop||0,tch=()=>{setsTouched=true;touch()},txt=(a,n)=>inp(gname(a,n).trimEnd(),v=>{pname(a,n,v,32);tch();draw()},{maxLength:n});
 const ctl=([,[get,set],opt,,own])=>{const off=own&&!hasEx();if(!opt)return el('input',{type:'checkbox',disabled:off,checked:!off&&!!get(),onchange(e){set(+e.target.checked);tch()}});
  const O=opt.map((t,k)=>Array.isArray(t)?t:[k,t]),e=sl(off?'':get(),[...(off?[['','MIKA V2.2 only']]:O),...(!off&&!O.some(x=>x[0]===get())?[[get(),`Other (${get()})`]]:[])],v=>{set(+v);tch()});e.disabled=!!off;return e};
 const lab=x=>x[3]?`${x[0]}  (menu ${x[3]})`:x[0];
 m.replaceChildren(el('div',{className:'page set'},el('div',{},
  ...(hasEx()?[]:[el('p',{className:'note',textContent:'Some settings below are MIKA V2.2’s own, and this file doesn’t have them yet. Install MIKA V2.2, let the radio start once and read it again. Or add them here with their starting values.'}),el('div',{className:'lnk'},btn('Add MIKA settings',()=>{addEx();tch();draw()}))]),
  el('h2',{textContent:'Names'}),el('fieldset',{},...field('Start-up text',txt(0,16)),...field('Personal ID  (menu 39)',txt(0x20,16))),
  ...SETS().flatMap(([t,L])=>[el('h2',{textContent:t}),el('fieldset',{},...L.flatMap(x=>field(lab(x),ctl(x))))]),
  el('h2',{textContent:'DTMF numbers'}),el('fieldset',{},...[...Array(16).keys()].flatMap(i=>field('Number '+(i+1),inp(dtmf(i),v=>{if(setDtmf(i,v)===false)return false;tch();draw()},{maxLength:14})))),
  el('p',{className:'note',textContent:'The rest of the radio’s menu belongs to a channel (menus 3 to 5, 7 to 15, 22, 72 to 79 and 82): it is on the Channels page. List names (menu 81) are on the Scan lists page, FM stations and FM standby on the FM radio page.'}),
  el('p',{className:'note',textContent:'“Transmit allowed” opens bands outside the radio’s rated 136–174 and 400–480 MHz. Transmit only where your license lets you.'}),el('p',{className:'note',textContent:'Settings reach the radio when you choose “Channels and settings” in Write radio.'}))));$('.page').scrollTop=top}
/* ---------- broadcast FM ---------- */
const fa=i=>LS+0x80+12*i,fmHas=i=>{const f=rd16(fa(i));return hasLs()&&f>=640&&f<=1080},fmAll=()=>all(NFM,fmHas);
const fmHz=v=>{const f=Math.round(parseFloat(String(v).replace(',','.'))*10);return f>=640&&f<=1080?f:null};
function fmradio(m){listview(m,[['#','n'],['Station'],['MHz','n']],fmAll(),i=>[i+1,gname(fa(i)+2,10),(rd16(fa(i))/10).toFixed(1)],
 [btn('New station',()=>{addLs();const i=free(NFM,fmHas);if(i<0)return say(`All ${NFM} places are used.`);wr16(fa(i),1000);pname(fa(i)+2,10,'Station '+(i+1),32);touch();pick(i)}),btn('Sort by frequency',()=>{const L=fmAll().map(i=>img.slice(fa(i),fa(i)+12)).sort((a,b)=>(a[0]|a[1]<<8)-(b[0]|b[1]<<8));if(!L.length)return;img.fill(255,fa(0),fa(NFM));L.forEach((x,i)=>img.set(x,fa(i)));touch();sel=-1;draw()}),
  ...(hasSet()?[el('label',{},el('input',{type:'checkbox',checked:!!(img[0x3b]&128),onchange(e){img[0x3b]=img[0x3b]&127|(e.target.checked?128:0);setsTouched=true;touch()}}),' FM standby: channels interrupt the music (menu 40)')]:[])],
 ()=>{const i=sel;if(!fmHas(i))return[];return[el('h2',{textContent:'Station '+(i+1)}),el('fieldset',{},...field('Name',inp(gname(fa(i)+2,10),v=>{pname(fa(i)+2,10,v,32);touch();draw()},{maxLength:10})),...field('Frequency',inp((rd16(fa(i))/10).toFixed(1),v=>{const f=fmHz(v);if(f===null){say('Enter 64.0 to 108.0 MHz.');return false}wr16(fa(i),f);touch();draw()},{inputMode:'decimal'}))),
  el('div',{className:'lnk'},btn('Delete',()=>{img.fill(255,fa(i),fa(i)+12);touch();sel=-1;draw()},'del')),
  el('p',{className:'note',textContent:'On the radio, hold 0 for FM. Then * and # go through this list, and the station’s name is shown at the top right. Holding * adds the station you hear, or takes it out. EXIT switches FM off. Needs MIKA V2.2.'})]})}
/* ---------- scan lists ---------- */
const inList=l=>all890().filter(i=>img[o(i)+19]>>l&1);
const lname=l=>hasLs()&&img[LS+16+10*l]>32&&gname(LS+16+10*l,10)||`List ${l+1}`;
function lists(m){listview(m,[['#','n'],['Scan list'],['Channels','n']],[...Array(LISTS).keys()],l=>[l+1,lname(l),inList(l).length],[],()=>{const l=sel,M=inList(l),flip=(i,on)=>{img[o(i)+19]=img[o(i)+19]&~(1<<l)|(on?1<<l:0);if(on)img[o(i)+16]|=32;touch();draw()};
 const add=el('input',{placeholder:'Type a channel name or slot',list:'chans',onchange(){const v=add.value.trim(),n=/^(\d+)\b/.exec(v),i=n&&+n[1]<=NCH&&hasCh(+n[1]-1)?+n[1]-1:all890().find(k=>gname(o(k)+22,10).trimEnd().toLowerCase()===v.toLowerCase());if(i===undefined||i<0)return say('No channel by that name.');flip(i,1)}});
 return[el('h2',{textContent:`Scan list ${l+1}`}),el('fieldset',{},...field('Name',inp(lname(l),v=>{addLs();pname(LS+16+10*l,10,v,32);touch();draw()},{maxLength:10})),...field('Add channel',add)),el('datalist',{id:'chans'},...all890().map(k=>el('option',{value:`${k+1} ${getCh(k).name}`}))),el('div',{className:'mem'},...M.map(i=>el('div',{},el('span',{textContent:`${i+1}  ${getCh(i).name}`}),el('button',{textContent:'×','aria-label':'Remove',onclick(){flip(i,0)}})))),el('p',{className:'note',textContent:'A channel can be in several lists. Only channels with Scan on are scanned, whatever list they are in. Names need MIKA V2.2.'})]})}
/* ---------- cable ---------- */
async function read(k){for(let t=0;t<4;t++){const c=[0x52,k>>8&255,k&255,0];c[3]=sum(c,3);const r=await xf(c,132,1200,t>0);if(r.length===132&&r[0]===0x52&&r[1]===(k>>8&255)&&r[2]===(k&255)&&sum(r,131)===r[131])return r.slice(3,131);if(r.length&&r[0]===255&&r.length<8&&t>1)throw new Err('The radio is in firmware update mode, or refused to answer. Switch it off and on without touching the side keys.')}throw new Err('No answer from the radio. Switch it on normally, wait until it shows its frequencies, and check that the plug is pushed all the way in.')}
let since=0;	// when the radio first answered
async function hello(p){await api('/open?port='+encodeURIComponent(p));for(let t=0;t<5;t++){const r=await xf([0x35,0x38,5,0x10,0x82],1,800,true);if(r[0]===6){since=Date.now();return}await new Promise(f=>setTimeout(f,200))}throw new Err('No answer from the radio. Switch it on normally, wait until it shows its frequencies, and check that the plug is pushed all the way in.')}
const bye=async()=>{try{await xf([0x35,0x38,5,0xee,0x60],0,1)}catch(e){}try{await api('/close')}catch(e){}};
async function readAll(name,f0,f1){const n=new Uint8Array(SIZE);for(let i=0;i<SIZE;i+=128){if(stop)throw new Err('');n.set(await read((BASE+i)/128),i);if(!(i&1023))step(name,f0+(f1-f0)*i/SIZE)}if(!looks(n))throw new Err('What the radio sent doesn’t look like an RT-890’s memory, so it is left alone.');return n}
// The radio erases all 40 KB when the first block comes, so all of it is always sent
// Some firmware saves its own settings some 4.6 s after switching on, over whatever the cable just wrote: wait until that is past
async function put(d,f0,f1){while(Date.now()-since<7000){step('Waiting until the radio has started…',f0);await new Promise(f=>setTimeout(f,250))}for(let i=0;i<SIZE;i+=128){const k=i/128,c=new Uint8Array(132);c[0]=0x49;c[1]=k>>8;c[2]=k&255;c.set(d.subarray(i,i+128),3);c[131]=sum(c,131);const r=await xf(c,1,i?3000:15000,true);if(r[0]!==6)throw new Err(`The radio ${r.length?'refused':'didn’t confirm'} a block. Its memory is now incomplete. Don’t switch it off: choose Write radio again. The backup made just before is in the backups folder.`);if(!(i&1023))step('Writing…',f0+(f1-f0)*i/SIZE)}}
function plan(old,how){let want=img.slice();if(how==='channels'||!hasSet()){want=old.slice();want.set(img.subarray(0x1000,0x1000+32*NCH),0x1000);if(hasLs())want.set(img.subarray(LS,LS+0x1000),LS)}else if(img.subarray(0x8d20,0x8e60).every(x=>x===255))want.set(old.subarray(0x8ce0,0x8e60),0x8ce0);
 // A file from before MIKA V2.2 doesn't take away what the radio has
 if(!hasEx())want.set(old.subarray(EX,EX+0x20),EX);if(!hasLs())want.set(old.subarray(LS,LS+0x1000),LS);
 // A slot the radio starts on, or a preset, that is empty now: the first channel instead
 const first=all890()[0];for(const p of[0x3c,0x3e,0x70,0x72,0x74,0x76]){const v=want[p]|want[p+1]<<8;if(v>=NCH||!hasCh(v)){want[p]=first&255;want[p+1]=first>>8}}
 const eq=(a,b)=>a.every((x,i)=>x===b[i]);return eq(want,old)?[]:[{name:how==='channels'?'Channels, scan lists and FM stations':'Channels and settings',size:SIZE,write:(a,b)=>put(want,a,b),good:now=>eq(now,want)}]}
/* ---------- firmware ---------- */
const FW=60416,enter='Hold both side keys and switch the radio on. The screen stays dark: that is the update mode.';
function check(d){if(d.length!==FW)return`RT-890 firmware has exactly ${FW.toLocaleString()} bytes; this file has ${d.length.toLocaleString()}. An .exe or .zip has to be unpacked first.`;const s=word(d,0),r=word(d,4);return s<0x20000400||s>0x20004000||r<0x08001400||r>=0x08010000||!(r&1)?'This isn’t RT-890 firmware.':''}
async function write(d){let ok=false;for(let i=0;i<60&&!ok;i++){if(stop)throw new Err('');step('Looking for the radio in update mode…',0);const r=await xf([0x52,0,0,0x52],132,400,true);if(r.length>=132)throw new Err('The radio is running normally, not in update mode. Switch it off, hold both side keys and switch it on. Nothing was changed.');ok=r.length>0&&r[0]===255}
 if(!ok)throw new Err('The radio isn’t in update mode. Switch it off, hold both side keys, switch it on and try again. Nothing was changed.');
 $('#db').replaceChildren();step('Erasing the old firmware…',.02);await new Promise(f=>setTimeout(f,200));const e=[0x39,0,0,0x55,0];e[4]=sum(e,4);if((await xf(e,1,15000,true))[0]!==6)throw new Err('The radio didn’t confirm the erase. Switch it off, hold both side keys, switch it on and install again.');
 for(let a=0;a<FW;a+=128){const c=new Uint8Array(132);c[0]=0x57;c[1]=a>>8;c[2]=a&255;c.set(d.subarray(a,a+128),3);c[131]=sum(c,131);const r=await xf(c,1,5000,true);if(r[0]!==6)throw new Err(`The radio didn’t confirm block ${a/128+1} of 472. The firmware on it is incomplete, which can be repaired: switch it off, hold both side keys, switch it on and install again.`);if(!(a&1023))step(`Writing ${a/1024+1} of 59 KB…`,.05+.95*a/FW)}}
addRadio({id:'rt890',name:'Radtel RT-890',short:'RT-890',nch:NCH,nameLen:10,ext:'.img',accept:'.img,.updat,.bin',setWord:'Scan lists',
 modes:MODES.map(m=>[m,m]),tabs:{'Scan lists':lists,'FM radio':fmradio,Settings:settings},
 startText:'For radios with MIKA or Radtel’s own firmware. Opens the .img files CHIRP saves, the .updat files of Radtel’s program and full memory backups. Files saved here are CHIRP .img files.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',
 fileHint:'An RT-890 .img or .updat file starts at 40,960 bytes, a full memory backup has 4,194,304.',
 how:'Switch the radio on normally and wait until it shows its frequencies. No keys to hold, and don’t press any until it is finished.',after:'The radio restarts by itself.',
 blank(){const n=new Uint8Array(SIZE).fill(255);for(let i=0;i<NCH;i++)n.fill(32,o(i)+22,o(i)+32);return n},
 parse,build,summary:()=>`${all890().length} channels.`,hasCh,getCh,setCh,delCh,swapCh,dupCh(i,j){img.copyWithin(o(j),o(i),o(i)+32)},
 sets:()=>[...Array(LISTS).keys()].map(l=>({name:lname(l),m:inList(l)})).filter(z=>z.m.length),
 names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Busy lock',sl(c.busy,[[0,'Off'],[1,'Carrier'],[2,'Tone'],...(c.busy>2?[[3,'Other']]:[])],v=>{c.busy=+v;up()})),...field('Scrambler',sl(c.scr>8?0:c.scr,num(9).map((t,k)=>[k,k?t:'Off']),v=>{c.scr=+v;up()})),...field('DCS encrypt',sl(c.enc,num(4).map((t,k)=>[k,k?t:'Off']),v=>{c.enc=+v;up()})),...field('Mute code',sl(c.mute,[[0,'Off'],[1,'23 bits'],[2,'24 bits']],v=>{c.mute=+v;up()})),...(c.mute?field('Code number',inp(String(c.gol),v=>{if(!/^\d{1,8}$/.test(v)||+v>0xffffff){say('A mute code is 0 to 16777215.');return false}c.gol=+v;up()},{inputMode:'numeric'})):[])),el('div',{className:'ticks'},el('span',{textContent:'Scan lists'}),...[...Array(LISTS).keys()].map(l=>el('label',{},el('input',{type:'checkbox',checked:!!(c.lists>>l&1),onchange(e){c.lists=c.lists&~(1<<l)|(e.target.checked?1<<l:0);if(e.target.checked)c.scan=true;up()}}),lname(l)))),...(note(sel)?[el('p',{className:'note',textContent:'CHIRP comment: '+note(sel)})]:[])]},
 notes(c){const n=[],f=c.tx;if(c.rx<1000000||c.rx>130000000)n.push('Outside what this radio can receive.');if(c.perm!==1&&f){const b=f>=17400000&&f<=24000000?0x54:f>24000000&&f<=32000000?0x55:f>32000000&&f<40000000?0x56:f>48000000&&f<=56000000?0x57:0;if(f<13600000)n.push('This radio doesn’t transmit below 136 MHz, so this one is receive only.');else if(f>56000000)n.push('Above 560 MHz the radio has no transmit calibration. Set Allow to Receive only.');else if(b&&hasSet()&&img[b]!==0)n.push('Transmitting in this band is switched off in Settings.');else if(b)n.push('Outside the radio’s rated transmit bands.')}
  if(c.perm===1)n.push('Receive only is stored as a transmit frequency of 10 MHz, where the firmware refuses to key. In talkaround or reverse repeater mode the radio uses the receive frequency instead, so keep Repeater mode on Normal.');return n},
 fit(c){if(c.mode==='DMR')return'DMR, which this radio can’t do';if(c.mode==='SSB')return'SSB without a sideband';if(c.rx<1000000||c.rx>130000000)return'outside this radio’s range';return{...c,name:plain(c.name).slice(0,10).trimEnd()}},
 picker(){const e=sl('',[['','No scan list'],...[...Array(LISTS).keys()].map(l=>[l,lname(l)+(inList(l).length?` (has ${inList(l).length})`:'')])],()=>{});return{el:e,say:'Names are cut to 10 characters. Put them on:',done(put){if(e.value!=='')for(const i of put)img[o(i)+19]|=1<<+e.value}}},
 problems:()=>[],
 async askWrite(){if(!hasSet())return'channels';const s=sl(setsTouched?'all':'channels',[['channels','Channels, scan lists and FM stations'],['all','Channels and settings']],()=>{});return await ask('Write radio','What should go to the radio? Settings that you leave out stay as they are on it.',[['Cancel',0],['Continue',1,'go']],s)?s.value:null},
 hello,bye,readAll,plan,
 memory:{size:0x400000,unit:128,read,say:'This reads all 4 MB: calibration, settings, channels, fonts and voice. It takes 10 to 15 minutes.'},
 fw:{name:'MIKA v2.2',file:'MIKA_v2.2_RT-890.bin',check,write,enter,
  about:['MIKA v2.2 is a new firmware built from open source. It replaces whatever is on the radio, starts with its own fresh settings and keeps your channels. Twelve color themes, US weather channels, spectrum and waterfall.','New in v2.2: VOX no longer gets stuck, only channels marked Scan are scanned, EXIT stays on the station you hear, EXIT leaves the FM radio, the spectrum stays in the band you choose (2 and 5) and UP and DOWN go to the next signal, FM radio tunes reliably and has named presets, the weather watch opens for the alert tone only, scan lists have names, and Reset can erase the whole radio. A dim white-on-black standby screen stays when the backlight goes off (menu 83). Themes for the four seasons, Default and Night Green. Settings and channels of v2.1 are kept.','It is for radios with circuit board 2.0. Boards marked 2.1Q need different firmware.'],
  warn:'Have you made the full backup? This version was tested in an emulator first.',
  done:'The radio starts MIKA by itself. You see the MIKA picture, and PTT transmits right away. Menu 42 changes the colors; menu 71 should say MIKA V2.2.',
  back:'Install the .bin of Radtel’s own firmware here in the same way. No firmware replaces the update mode, so a failed or interrupted update can always be repeated.'},
 help:[['Changing channels on an RT-890','Switch the radio on normally, then Read radio, edit, Write radio. The radio restarts by itself after a write.','A channel set to “Receive only” doesn’t transmit when you press PTT. This was checked with MIKA; other firmware may differ, so try it with a dummy load first.'],['Keys while switching on','Both side keys: firmware update mode.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP with its RT-890 driver.']],
});
})();
