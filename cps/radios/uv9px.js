// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Wouxun KG-UV9PX+ with the firmware of its maker: 999 channels of 16 bytes, their names, and all settings, in 32 KB. The file is the radio's
// memory as CHIRP's .img files have it. Numbers are high byte first.
// Layout and cable commands as published for the KG-UV9PX. There is no MIKA firmware for this radio, and it is meant to keep its own.
(()=>{
'use strict';
const NCH=999,BL=64,SIZE=0x8000,CH=0xa00,NM=0x4900,VAL=0x7000,FM=0x740,NFM=20,GRP=0x940,GNM=0x970,CID=0x7400,CNM=0x74a0,o=i=>CH+16*i,nm=i=>NM+8*i;
const b16=(a,d=img)=>d[a]<<8|d[a+1],p16=(a,v,d=img)=>{d[a]=v>>8&255;d[a+1]=v&255},b32=(a,d=img)=>(b16(a,d)*65536+b16(a+2,d)),p32=(a,v)=>{p16(a,Math.floor(v/65536));p16(a+2,v&65535)};
const NONE=0xffffffff,TOP=99999999;	// a frequency above 999.99999 MHz is an empty place
const RX=[[10800000,18099750],[21900000,25099750],[35000000,39999750],[40000000,51299750],[70000000,98699750]],can=f=>RX.some(([a,b])=>f>=a&&f<=b),air=f=>f>=10800000&&f<13600000;
// A tone: 885 is 88.5 Hz, 0x8000 and the code is DCS, 0x4000 with it inverted
const tin=v=>v===0||v===65535?'':v&0x8000?tdec((v&0x4000?0x3000:0x2000)|v&0x1ff):tdec(0x1000|v&4095);
const tout=s=>{const v=tenc(s||'');if(!v)return 0;const k=v>>12,x=v&4095;if(k===1)return x;return DCS.includes(x)||x===0o645?0x8000|(k===3?0x4000:0)|x:null};
const hasCh=i=>{const f=b32(o(i));return f>0&&f<=TOP};
// Byte 12: mute in bits 2 to 4. Byte 13: 64 scan, bits 3 and 4 power (0 Low, 1 Medium, 2 High), 4 AM, bits 0 and 1 width (0 wide, 1 narrow)
function getCh(i){const a=o(i),tx=b32(a+4),f=img[a+13],p=f>>3&3,t=tx>0&&tx<=TOP?tx:0;
 return{name:gname(nm(i),8),rx:b32(a),tx:t,perm:t?0:1,mode:f&4?'AM':'FM',narrow:!!(f&3),rxt:tin(b16(a+10)),txt:tin(b16(a+8)),high:p>1,mid:p===1,scan:!!(f&64),mute:img[a+12]>>2&7}}
function setCh(i,c){const a=o(i),fresh=!hasCh(i),was=fresh?null:getCh(i);if(fresh){img.fill(0,a,a+16);img.set([0xe3,0x80,0xfc,255],a+12);img[VAL+i]=0x41;pname(nm(i),8,'',0)}
 const am=c.mode==='AM';p32(a,c.rx);if(c.perm===1||!c.tx){if(!was||was.tx)p32(a+4,NONE)}else if(!was||c.tx!==was.tx)p32(a+4,am?NONE:c.tx);	// nothing new on AM transmits
 if(!was||c.txt!==was.txt)p16(a+8,tout(c.txt)||0);if(!was||c.rxt!==was.rxt)p16(a+10,tout(c.rxt)||0);
 let f=img[a+13];if(!was||c.high!==was.high||c.mid!==was.mid)f=f&0xc7|(c.high?2:c.mid?1:0)<<3;if(!was||c.narrow!==was.narrow)f=f&0xfc|(c.narrow?1:0);if(am&&(!was||was.mode!=='AM'))f=f&0xfc|1;
 img[a+13]=f&0xbb|(am?4:0)|(c.scan?64:0);if(c.mute!==undefined)img[a+12]=img[a+12]&0xe3|(c.mute&7)<<2;
 if(c.name!==gname(nm(i),8))pname(nm(i),8,c.name||'',0)}
const delCh=i=>{wipe(o(i),16);img.fill(0,nm(i),nm(i)+8);img[VAL+i]=0xfc};
const dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+16);img.copyWithin(nm(j),nm(i),nm(i)+8);img[VAL+j]=img[VAL+i]};
const PRI=0x8a4;
function swapCh(a,b){for(const[f,n]of[[o,16],[nm,8],[i=>VAL+i,1]]){const t=img.slice(f(a),f(a)+n);img.copyWithin(f(a),f(b),f(b)+n);img.set(t,f(b))}
 for(const w of[PRI,0x861,0x871]){const v=b16(w)-1;if(v===a)p16(w,b+1);else if(v===b)p16(w,a+1)}}	// the priority channel and the two in use move along
/* ---------- files ---------- */
const txt=(d,a,n)=>String.fromCharCode(...d.slice(a,a+n)).replace(/[^ -~].*$/s,'').trim(),kind=d=>txt(d,0x938,8),isPX=d=>/PX/.test(kind(d))||/9PX/.test(txt(d,0x50,10));
const looks=d=>{let bad=0;for(let i=0;i<NCH;i++){const f=b32(o(i),d);if(f<=TOP&&!can(f))bad++}return bad<=2};
function parse(d){if(d.length<SIZE||d.length>SIZE+4096)return null;const s=d.slice(0,SIZE),ex=chirpNotes(d,SIZE,SIZE);if(d.length>SIZE&&!ex||!looks(s))return null;return ex?.model==='KG-UV9PX'||isPX(s)?{img:s,extra:ex}:null}
// The radio needs a frequency in each of its 20 FM places. Those left empty here get the first station once more, and the page shows a station only once
function fmFill(d){const L=[...Array(NFM).keys()].map(i=>b16(FM+2*i,d)),f=L.find(x=>x>=875&&x<=1080);if(f)L.forEach((x,i)=>{if(x===65535)p16(FM+2*i,f,d)});return!!f}
function build(m,raw){const d=m.slice();if(!raw)fmFill(d);return chirpFile(d,extra||{mem_extra:{},rclass:'KGUV9PXRadio',vendor:'Wouxun',model:'KG-UV9PX',variant:'',chirp_version:'next-20261120'})}
function blankImg(){const d=new Uint8Array(SIZE).fill(255);d.fill(0,NM,NM+8*NCH);d.fill(0xfc,VAL,VAL+NCH);return d}
/* ---------- settings ---------- */
// heading, rows: name, where, choices (0: on or off), or what it is: 'ch' a channel, 'mhz' in steps of 0.1 MHz, 'lim' whole MHz, 'ms' in tens of milliseconds, 'pw' 6 digits, 'id' a caller ID, a number: a text that long
const L=t=>t.map((x,i)=>[i,x]),each=(a,b,f)=>[...Array(b-a+1).keys()].map(k=>[k+a,f(k+a)]),SHOW=L(['Frequency (VFO)','Channel number','Number and frequency','Number and name']);
const STEP=L([2.5,5,6.25,10,12.5,25,50,100].map(x=>x+' kHz')),WHEN=L(['Off','At the start','At the end','Both']),secs=s=>s<60?s+' s':Math.floor(s/60)+' min'+(s%60?` ${s%60} s`:'');
const SCAN=L(['After about 5 seconds','After the signal','Never: stays on a signal']),WHERE=L(['This band','The range below','All bands']);
const both=(t,f,k)=>[[`${t}, side A`,0x860+f,k],[`${t}, side B`,0x870+f,k]],groups=()=>[[0,'All channels'],...each(1,10,i=>`${i}: ${gname(GNM+8*(i-1),8)||'no name'}`)];
const savers=()=>[[0,'Off'],...each(1,4,i=>{const a=0x8e0+4*(i-1);return`${i}: listens ${b16(a)*10} ms, sleeps ${b16(a+2)*10} ms`})];
const SETS=[['Receiving',[...both('Squelch',5,[[0,'0 (open)'],...each(1,9,i=>i)]),['Dual watch',0x883,[[0,'On'],[1,'Off']]],['Selected side',0x882,L(['A, the upper one','B, the lower one'])],...both('Display',0,SHOW),...both('Channel in use',1,'ch'),...both('Frequency step',7,STEP),['AM by itself in the air band',0x887,0],['The other side is silent',0x88e,L(['Never','While this one receives','While this one transmits','Both'])],['Lamp while receiving',0x8bd,0]]],
 ['Scanning',[...both('Scan resumes',8,SCAN),...both('Frequency scan covers',10,WHERE),...both('Channel scan covers',3,groups),['Range on side A, from',0x8b0,'mhz'],['Range on side A, to',0x8b2,'mhz'],['Range on side B, from',0x8b4,'mhz'],['Range on side B, to',0x8b6,'mhz'],['Priority channel is scanned',0x8a3,0],['Priority channel',PRI,'ch'],['Scan looks at the tone too',0x888,0],['A tone that was found is saved for',0x8ab,L(['Receiving','Transmitting','Both'])]]],
 ['Transmitting',[['Time limit',0x890,each(0,39,i=>secs(15*(i+1)))],['Time limit alert',0x891,[[0,'Off'],...each(1,10,i=>i+' s before')]],...both('Busy lock',4,0),['VOX',0x8ad,[[0,'Off'],...each(1,10,i=>i+' of 10')]],['VOX ends after',0x8ae,[[0,'At once'],...each(1,4,i=>i+' s')]],['Roger beep',0x89a,WHEN],['Repeater tone burst',0x897,L(['1000 Hz','1450 Hz','1750 Hz','2100 Hz'])]]],
 ['Sounds',[['Startup beep',null],['Key beep',0x886,0],['Voice prompts',0x896,0]]],
 ['Screen',[['Colors',0x7600,L(['Classic','Covert','Day 1','Day 2'])],['Light goes off after',0x89c,[[0,'Off'],...each(1,30,i=>i+' s'),[31,'Always on']]],['Brightness',0x898,each(1,5,i=>i+' of 5')],['Light is dimmed instead of off',0x8bc,0],['Start picture',0x8bb,L(['Battery voltage','Picture, if the radio has one'])],['Your message',0x8f0,16],['Text for the second side',0x50,10],['Menu language',0x884,L(['English','Chinese, switched off on this model'])]]],
 ['Radio',[['Battery saver',0x89d,savers],['Switches itself off after',0x8ac,[[0,'Never'],...each(1,10,i=>i*15+' min')]],['Keys are locked now',0x889,0],['Keys lock by themselves',0x89f,0],['The lock covers',0x89e,L(['The keys','Keys and knob','Keys and PTT','Everything'])],['Menu works in channel mode',0x880,0],['The radio’s menu has Reset',0x881,0],['Password for a reset',0x40,'pw'],['Password for changing the mode',0x48,'pw']]],
 ['Repeater',[['The radio works as',0x88f,L(['A normal radio','A repeater in one direction','A repeater in both directions'])],['Speaker while repeating',0x8a1,0],['PTT while repeating',0x8a0,0],['Goes on after the signal for',0x8af,[[0,'Off'],...each(1,50,i=>i*100+' ms')]],['Confirmation tone',0x8a2,0]]],
 ['Calls with DTMF',[['Own caller ID',0x8c0,'id'],['Caller ID is sent',0x892,WHEN],['Caller ID, delay',0x894,each(0,29,i=>(i+1)*100+' ms')],['Heard while sending',0x8a8,L(['Nothing','Keys','Caller ID','Both'])],['Length of a tone',0x8a9,each(0,21,i=>80+20*i+' ms')],['Rings for',0x899,[[0,'Off'],...each(1,10,i=>i+' s')]],...both('Number to call',6,()=>each(0,19,i=>`${i+1}: ${gname(CNM+8*i,6)||'no name'}`)),['Code for remote control',0x8d0,'scc']]],
 ['Battery saver, times',each(1,4,i=>i).flatMap(([i])=>[[`Saver ${i} listens`,0x8e0+4*(i-1),'ms'],[`Saver ${i} sleeps`,0x8e2+4*(i-1),'ms']])],
 ['Frequency limits',[['Transmits on 2 m, from',0x74,'lim',136,180],['Transmits on 2 m, to',0x76,'lim',136,180],['Transmits on 70 cm, from',0x78,'lim',400,512],['Transmits on 70 cm, to',0x7a,'lim',400,512],
  ...[['108 to 180 MHz, side A',0x60,108,180],['136 to 180 MHz, side B',0x7c,136,180],['219 to 250 MHz',0x70,219,250],['350 to 399 MHz',0x68,350,399],['400 to 512 MHz',0x64,400,512],['700 to 986 MHz',0x6c,700,986]].flatMap(([t,a,x,y])=>[[`Receives ${t}: from`,a,'lim',x,y],[`Receives ${t}: to`,a+2,'lim',x,y]])]]];
const wide=k=>['ch','mhz','lim','ms'].includes(k),len=k=>typeof k==='number'&&k?k:wide(k)?2:['pw','id','scc'].includes(k)?6:1;
// Digits, one in each byte. In a caller ID 0 is stored as 10; 12 ends it
const digits=(a,d=img)=>{let s='';for(let k=0;k<6;k++){const x=d[a+k];if(x>10)break;s+=x%10}return s};
const hasSet=()=>!blank(0x880,BL),none=(m,h)=>page(m,el('h2',{textContent:h}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
const pickOf=(v,c,to)=>sl(v,c.some(([k])=>k===v)?c:[[v,`as on the radio (${v})`],...c],to),done=()=>{touch();draw()};
const num=(v,lo,hi,put,t,more={})=>inp(v,x=>{const n=+String(x).replace(',','.');if(!String(x).trim()||!(n>=lo&&n<=hi)){say(t);return false}put(n);done()},{inputMode:'decimal',...more});
function ctl(r){const[,a,k0,lo,hi]=r;if(a===null)return noSound('No switch: none is known in its maker’s firmware');const k=typeof k0==='function'?k0():k0;
 if(k===0)return el('input',{type:'checkbox',checked:img[a]===1,onchange(e){img[a]=e.target.checked?1:0;done()}});
 if(Array.isArray(k))return pickOf(img[a],k,v=>{img[a]=+v;done()});
 if(k==='ch')return num(b16(a),1,NCH,n=>p16(a,Math.round(n)),`Channels are 1 to ${NCH}.`);
 if(k==='mhz')return num((b16(a)/10).toFixed(1),108,986.9,n=>p16(a,Math.round(n*10)),'Enter MHz, 108 to 986.9.');
 if(k==='lim')return num(Math.floor(b16(a)/10),lo,hi,n=>p16(a,Math.floor(n)*10),`Whole MHz, ${lo} to ${hi}.`);
 if(k==='ms')return num(b16(a)*10,0,18000,n=>p16(a,Math.round(n/10)),'Enter milliseconds, 0 to 18000.');
 if(k==='pw')return inp(gname(a,6),v=>{if(!/^\d{6}$/.test(v)){say('A password has 6 digits. 000000 is none.');return false}pname(a,6,v);done()},{maxLength:6,inputMode:'numeric'});
 if(k==='id'||k==='scc')return idBox(a,k==='id');
 return inp(gname(a,k),v=>{if(a===0x50&&!/PX/.test(kind(img))&&!/9PX/.test(v)){say('This program knows the radio by the 9PX in this text: leave it in.');return false}pname(a,k,plain(v).trimEnd().padEnd(k));done()},{maxLength:k})}
function idBox(a,ten){return inp(digits(a),v=>{if(!(ten?/^[1-9]\d{2,5}$/:/^\d{3,6}$/).test(v)){say(ten?'3 to 6 digits, and the first isn’t 0.':'3 to 6 digits.');return false}for(let k=0;k<6;k++)img[a+k]=k<v.length?(ten&&v[k]==='0'?10:+v[k]):!ten||k===v.length?12:0xf0;done()},{maxLength:6,inputMode:'numeric'})}
function settings(m){if(!hasSet())return none(m,'Settings');
 page(m,...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),...(h==='Frequency limits'?[el('p',{className:'note',textContent:'Up to the end of the MHz: 174 goes to 174.9975. Wider limits don’t make the radio work well there, and what you may transmit on doesn’t change. Outside the ham bands and GMRS that is your own responsibility.'})]:[]),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('p',{className:'note',textContent:'Power, width, tones and mute belong to a channel. A side in VFO mode has them on the VFO page. The side keys are on the Buttons page.'}),
  el('p',{className:'note',textContent:`Write radio sends the settings together with the channels.${kind(img)?` The radio’s memory calls itself ${kind(img)}.`:''}`}))}
/* ---------- buttons ---------- */
const NEW=' (not tried on this model)',KEYS=[
 [0x88b,L(['Nothing','Call the number','Siren on the other radio','Alarm (SOS)','Transmit on the other side','Scan'+NEW,'Stopwatch'+NEW,'Flashlight'+NEW])],
 [0x88c,L(['Nothing','Scan','Stopwatch','Flashlight','Direction of the shift','Light of the keys'])],
 [0x88d,L(['Nothing','Call the number','Siren on the other radio','Alarm (SOS)','Transmit on the other side','Scan','Stopwatch','Flashlight'])]];
function buttons(m){if(!hasSet())return none(m,'Buttons');
 page(m,el('h2',{textContent:'Buttons'}),keygrid([['Side key PF1',KEYS[0],'Transmit on the other side'],['Side key PF2','FM broadcast',KEYS[1]],['Side key PF3','Monitor',KEYS[2]]],([a,k])=>pickOf(img[a],k,v=>{img[a]=+v;done()}),'130px 1fr 1fr'),
  el('p',{className:'note',textContent:'Each side key has one press that can be changed, and one that its maker’s firmware keeps. Power, Weather and Spectrum, as on MIKA and KITSUNE radios, aren’t among its functions.'}),
  el('p',{className:'note',textContent:'Scan, Stopwatch and Flashlight on PF1 are known from the KG-UV9GX, a close relative. If the key does nothing or something odd, choose another one and write again.'}))}
/* ---------- FM broadcast ---------- */
const fmradio=m=>fmpage(m,{n:NFM,fa:i=>FM+2*i,na:()=>FM,nl:0,pad:255,once:true,get:i=>b16(FM+2*i),put:(i,f)=>p16(FM+2*i,f),ok:()=>true,first(){},
 how:'PF2 switches FM broadcast on and off. * looks for a station there. The radio has 20 places and keeps no names. It needs a frequency in each, so places you leave empty get the first station again; this list shows it once. How FM broadcast works on the radio is up to its maker’s firmware.'});
/* ---------- scan groups, caller IDs, VFO ---------- */
const table=(cols,heads,rows)=>el('fieldset',{style:'grid-template-columns:'+cols},...heads.map(t=>el('b',{textContent:t})),...rows.flat()),name=(e,t)=>{e.setAttribute('aria-label',t);return e},tx=t=>el('span',{textContent:t});
function scangroups(m){if(!hasSet())return none(m,'Scan groups');const box=(a,t)=>name(num(b16(a),1,NCH,n=>p16(a,Math.round(n)),`Channels are 1 to ${NCH}.`),t);
 page(m,el('h2',{textContent:'Scan groups'}),table('40px 1fr 1fr 1fr 1fr',['','Name','From channel','To channel','Channels in it'],each(1,10,i=>i).map(([i])=>{const a=GRP+4*(i-1),n=GNM+8*(i-1),x=b16(a),y=b16(a+2);let c=0;for(let k=x;k<=y&&k<=NCH;k++)if(k>0&&hasCh(k-1))c++;
  return[tx(i),name(inp(gname(n,8),v=>{pname(n,8,v,0);done()},{maxLength:8}),`Name of group ${i}`),box(a,`Group ${i} from`),box(a+2,`Group ${i} to`),tx(x>y?'From is after To':c)]})),
  el('p',{className:'note',textContent:'A group is all channels from one number to another. Channels don’t have to be in one. Settings, under Scanning, has what the channel scan covers on each side: a group or all channels. Single channels are left out with Scan on the Channels page.'}))}
function callers(m){if(!hasSet())return none(m,'Call list');
 page(m,el('h2',{textContent:'Call list'}),table('40px 1fr 1fr',['','Name','Caller ID'],each(0,19,i=>i).map(([i])=>[tx(i+1),name(inp(gname(CNM+8*i,6),v=>{pname(CNM+8*i,6,v,0);done()},{maxLength:6}),`Name of number ${i+1}`),name(idBox(CID+8*i,true),`Caller ID ${i+1}`)])),
  el('p',{className:'note',textContent:'For calling one radio with DTMF tones. Settings, under Calls with DTMF, has your own ID and which number each side calls.'}))}
const VFO=[['Side A, 2 m and air band',0x800,10800000,18099750],['Side A, 70 cm',0x810,40000000,51299750],['Side A, 350 to 399 MHz',0x820,35000000,39999750],['Side A, 700 to 986 MHz',0x830,70000000,98699750],['Side A, 219 to 250 MHz',0x840,21900000,25099750],['Side B, 2 m',0x780,13600000,18099750],['Side B, 70 cm',0x790,40000000,51299750]],MUTE=L(['Tone','Tone or DTMF','Tone and DTMF']);
const bits=(a,l,n,c)=>{const v=img[a]>>l&(1<<n)-1,put=x=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|x<<l&k;done()};return c?pickOf(v,c,x=>put(+x)):el('input',{type:'checkbox',checked:!!v,onchange(e){put(e.target.checked?1:0)}})};
function vfos(m){if(!hasSet())return none(m,'VFO');const dl=el('datalist',{id:'tones'},...CTC.map(t=>el('option',{value:t})));
 const fr=(a,x,y)=>inp(mhz(b32(a)),v=>{const f=hz(v);if(f===null||f<x||f>y){say(`This VFO is for ${mhz(x)} to ${mhz(y)} MHz.`);return false}p32(a,f);done()},{inputMode:'decimal'}),off=a=>num(b32(a)/1e5,0,99.99,n=>p32(a,Math.round(n*1e5)),'Enter MHz, such as 0.6 or 5.');
 const tone=a=>inp(tin(b16(a)),v=>{const t=tenc(v)===null?null:tout(v);if(t===null){say('A tone is 60.0 to 260.0 Hz, or a DCS code such as D023N.');return false}p16(a,t);done()},{list:'tones',placeholder:'none'});
 page(m,...VFO.flatMap(([t,a,x,y])=>{const f=(n,e)=>{const r=field(n,e);e.setAttribute('aria-label',`${t}: ${n}`);return r},send=a<0x820;return[el('h2',{textContent:t}),el('fieldset',{},...f('Frequency',fr(a,x,y)),...(send?[...f('Shift',bits(a+14,0,2,L(['None','+','−']))),...f('Shift by, MHz',off(a+4)),...f('TX tone',tone(a+8)),...f('Power',bits(a+13,3,2,L(['Low','Medium','High'])))]:[]),
  ...f('RX tone',tone(a+10)),...f('Width',bits(a+13,0,2,L(['25 kHz','12.5 kHz']))),...f('AM',bits(a+13,2,1)),...f('Opens with',bits(a+12,2,3,MUTE)),...f('Scan',bits(a+13,6,1)))]}),
  el('p',{className:'note',textContent:'What each side starts with in frequency mode, for each band. The radio changes these itself while you tune.'}),dl)}
/* ---------- cable ---------- */
// A packet: 7D, command, FF to the radio or 00 from it, length, data, and the low 4 bits of the sum. Data and sum travel scrambled, each byte with the one sent before it
const ID=0x80,END=0x81,RD=0x82,WR=0x83;
function pack(c,d){const s=c+255+d.length+d.reduce((a,x)=>a+x,0)&15,r=[0x7d,c,255,d.length];let k=0x52;for(const x of[...d,s])r.push(k^=x);return r}
function unpack(c,r){if(r.length<5||r[0]!==0x7d||r[1]!==c||r[2]!==0||r.length!==r[3]+5)return null;let k=0x52,s=c+r[3];const d=[];for(const x of r.slice(4)){d.push(k^x);k=x}const e=d.pop();return((s+d.reduce((a,x)=>a+x,0))&15)===e?d:null}
const talk=async(c,d,n,ms)=>unpack(c,await xf(pack(c,d),n+5,ms,true));
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on and wait until it shows its frequencies.';
const str=b=>String.fromCharCode(...b).replace(/[^ -~]+/g,' ').trim();
let other='';
// The whole UV9 family answers KG-UV9D. Which one it is, is in its memory
async function knock(){other='';const r=await talk(ID,[],74,900);if(!r)return false;const n=str(r.slice(0,9));if(!n.startsWith('KG-UV9D')){other=n||'?';throw new Err(`This radio calls itself “${other}”, and not KG-UV9D as the KG-UV9PX+ does. It is left alone. Nothing was changed.`)}return true}
async function blk(a){for(let t=0;t<4;t++){const r=await talk(RD,[a>>8,a&255,BL],BL+2,900);if(r&&r[0]===a>>8&&r[1]===(a&255))return r.slice(2);await nap(300);if(t>0)await knock()}
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
async function right(){const d=new Uint8Array(SIZE).fill(255);d.set(await blk(0x40),0x40);d.set(await blk(0x900),0x900);if(isPX(d))return true;other=kind(d)||txt(d,0x50,10)||'?';return false}
const open=p=>api('/open?baud=19200&port='+encodeURIComponent(p));
const bye=async()=>{try{await xf(pack(END,[]),0,1);await nap(60)}catch(e){}try{await api('/close')}catch(e){}};
async function hello(p){await open(p);for(let t=0;;t++){if(stop)throw new Err('');if(await knock())break;if(t>7)throw new Err(LOST);await nap(300)}
 if(!await right())throw new Err(`This is a radio of the KG-UV9 family, but not a KG-UV9PX or PX+: its memory says “${other}”. It may be laid out in another way, so it is left alone. Nothing was changed.`)}
async function who(p){await open(p);for(let t=0;t<3;t++){if(stop)throw new Err('');try{if(await knock()){const y=await right();await bye();return y?{fw:''}:null}}catch(e){if(other)return null;throw e}await nap(250)}return null}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=BL){if(stop)throw new Err('');if(!(a&0x1ff))step(name,f0+(f1-f0)*a/SIZE);d.set(await blk(a),a)}
 if(!looks(d)||!isPX(d))throw new Err('What the radio sent doesn’t look like a KG-UV9PX’s memory, so it is left alone.');return d}
// Where the maker's program and CHIRP write, in the same pieces: address, size, how many. Nothing else is ever written
const MAP=[[0x40,16,1],[0x50,10,1],[0x60,20,1],[0x74,8,1],[0x7c,4,1],[FM,40,1],[0x780,16,2],[0x800,16,5],[0x860,16,10],[GRP,64,2],[CH,64,249],[0x4840,48,1],[NM,32,249],[0x6820,24,1],[VAL,8,124],[0x73e0,1,7],[CID,64,5],[0x7600,1,1]].flatMap(([a,n,k])=>[...Array(k).keys()].map(i=>[a+i*n,n]));
async function put(d,todo,f0,f1){for(let k=0;k<todo.length;k++){const[a,n]=todo[k];if(!(k&7))step('Writing… Don’t touch the cable.',f0+(f1-f0)*k/todo.length);let ok=false;
  for(let t=0;t<3&&!ok;t++){const r=await talk(WR,[a>>8,a&255,...d.slice(a,a+n)],2,2500);ok=!!r&&r[0]===a>>8&&r[1]===(a&255);if(!ok)await nap(300)}
  if(!ok)throw new Err('The radio didn’t confirm a block, so its memory is incomplete now. Switch it off and on and choose Write radio again. Backups… at the top has the copy from just before.')}}
const KNOWN=[...SETS.flatMap(([,R])=>R).filter(r=>r[1]!==null).map(r=>[r[1],len(r[2])]),...KEYS.map(k=>[k[0],1]),[GRP,40],[GNM,80],...each(0,19,i=>i).flatMap(([i])=>[[CID+8*i,6],[CNM+8*i,6]]),...VFO.map(v=>[v[1],15])],CHANS=[[CH,16*NCH],[NM,8*NCH],[VAL,NCH]];
// Everything the pages show comes from the file. What isn't known stays as it is on the radio. A radio in channel mode has to have the channel it is on
function plan(old){const want=old.slice(),take=[...CHANS],from=img.slice();if(hasSet())take.push(...KNOWN.filter(([a,n])=>!blank(a,n)));if(fmFill(from))take.push([FM,2*NFM]);for(const[a,n]of take)want.set(from.subarray(a,a+n),a);
 const has=n=>n>0&&n<=NCH&&b32(o(n-1),want)<=TOP,first=[...Array(NCH).keys()].find(i=>has(i+1))+1;for(const w of[0x861,0x871,PRI])if(!has(b16(w,want)))p16(w,first,want);take.push([0x861,2],[0x871,2],[PRI,2]);
 const same=(d,a,n)=>{for(let i=a;i<a+n;i++)if(d[i]!==want[i])return false;return true},todo=MAP.filter(([a,n])=>!same(old,a,n));
 return todo.length?[{name:'Channels and settings',size:SIZE,write:(a,b)=>put(want,todo,a,b),good:now=>take.every(([a,n])=>same(now,a,n))}]:[]}
const limit=()=>[[0x74,136,174],[0x78,400,512]].map(([a,x,y])=>{const l=b16(a),h=b16(a+2);return l>=1000&&h<=5130&&l<=h?[l*1e4,h*1e4+99750]:[x*1e5,y*1e5+99750]});
addRadio({id:'uv9px',name:'Wouxun KG-UV9PX+',short:'KG-UV9PX',nch:NCH,nameLen:8,ext:'.img',accept:'.img,.bin',setWord:'',modes:[['FM','FM'],['AM','AM']],tabs:{'FM memory':fmradio,Settings:settings,Buttons:buttons,'Scan groups':scangroups,'Call list':callers,VFO:vfos},
 startText:'For the KG-UV9PX+ and KG-UV9PX with the firmware they came with. Opens the .img files CHIRP saves for them. Files saved here open in CHIRP too.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A KG-UV9PX .img file starts at 32,768 bytes. The .kg files of Wouxun’s own program can’t be opened.',
 how:'Switch the radio on normally, set the volume low and push the plug all the way in. No keys to hold.',after:'If the radio doesn’t show the changes, switch it off and on.',
 blank:blankImg,parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Opens with',pickOf(c.mute||0,MUTE,v=>{c.mute=+v;up()})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx;if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio doesn’t have that DCS code.');if(!can(c.rx))n.push('Outside what this radio can receive.');
  if(air(c.rx)&&c.mode!=='AM')n.push('The air band is AM.');if(c.mode==='AM'&&t)n.push('This AM channel still has a transmit frequency: set Allow to Receive only.');
  if(t&&!limit().some(([a,b])=>t>=a&&t<=b))n.push('Outside the radio’s transmit limits: it won’t transmit here. They are on the Settings page, for 2 m and 70 cm. On 1.25 m it only receives.');
  if(t>46755000&&t<46772500&&t%2500===1250)n.push('GMRS 8 to 14 allows half a watt and narrow only. The maker’s firmware doesn’t see to that, and Low is about 2 W.');return n},
 fit(c){if(!['FM','AM'].includes(c.mode))return c.mode+', which this radio can’t do';if(!can(c.rx))return'outside this radio’s range';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,8).trimEnd()}},
 picker:()=>({el:null,say:'Names are cut to 8 characters.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>blk(i*BL),why:'Do this once, before you change anything.',say:'This reads the whole 32 KB: channels, all settings, and tables that look like the calibration. The firmware isn’t in it.'},
 noFw:'This radio keeps the firmware it came with. There is no MIKA firmware for it, and nothing here installs one. No firmware file or way to update it is known.',
 help:[['Changing channels and settings on a KG-UV9PX+','Switch the radio on normally, then Read radio, edit, Write radio. Only what differs is sent, and then everything is read back and compared. Reading takes about half a minute.','The radio keeps its maker’s firmware, so the menus and buttons of MIKA and KITSUNE are not on it. All its settings are here, on the pages Settings, Buttons, FM memory, Scan groups, Call list and VFO.','The program asks the radio which one it is first. The whole KG-UV9 family gives the same first answer, so it looks into the memory too, and leaves the others alone.','The tables that look like the calibration are in the backup, but they are never written.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Wouxun KG-UV9PX.']],
});
})();
