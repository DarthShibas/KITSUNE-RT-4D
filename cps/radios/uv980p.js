// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Wouxun KG-UV980P, a mobile radio, with the firmware of its maker: 999 channels of 16 bytes, their names, and all settings, in 32 KB. The file is
// the radio's memory as CHIRP's .img files have it. Numbers are high byte first, frequencies and channel numbers in use are decimal digits (BCD).
// Layout and cable commands as published for the KG-UV980P. There is no MIKA firmware for this radio.
(()=>{
'use strict';
const NCH=999,BL=64,SIZE=0x8000,CH=0xa00,NM=0x4900,VAL=0x7000,FM=0x740,NFM=20,GRP=0x940,GNM=0x970,o=i=>CH+16*i,nm=i=>NM+8*i;
const b16=(a,d=img)=>d[a]<<8|d[a+1],p16=(a,v,d=img)=>{d[a]=v>>8&255;d[a+1]=v&255};
// Decimal digits, two in a byte. NaN if there is something else
const bcd=(a,n,d=img)=>{let v=0;for(let k=0;k<n;k++){const x=d[a+k];if((x>>4)>9||(x&15)>9)return NaN;v=v*100+(x>>4)*10+(x&15)}return v},pbcd=(a,n,v,d=img)=>{for(let k=n-1;k>=0;k--){const x=v%100;d[a+k]=Math.floor(x/10)<<4|x%10;v=Math.floor(v/100)}};
const NONE=[255,255,255,255],chn=(a,d=img)=>{const v=bcd(a,2,d);return v%10?NaN:v/10},pchn=(a,n,d=img)=>pbcd(a,2,n*10,d);	// a channel in use: three digits and a zero
// Bands: name, where the limits for receiving are, what they may be, where those for transmitting are. Limits are MHz times ten
const BANDS=[['2 m and air band, side A',0x60,108,180,0x78],['70 cm',0x64,400,520,0x7c],['10 m',0x68,26,33,0x80],['6 m',0x6c,47,54,0x84],['320 to 399 MHz',0x70,230,399],['700 to 985 MHz',0x74,700,999],['2 m, side B',0x88,108,180]],TXLOW={0x78:136};
const DEF=[[10800000,17999750],[40000000,47999750],[2600000,2999750],[5000000,5399750],[32000000,39999750],[70000000,98599750],[13600000,17499750]];
const range=(a,d=img)=>{const l=bcd(a,2,d),h=bcd(a+2,2,d);return l>0&&l<=h?[l*1e4,h*1e4+99750]:null},rxr=k=>range(BANDS[k][1])||DEF[k],can=f=>BANDS.some((_,k)=>{const[a,b]=rxr(k);return f>=a&&f<=b}),air=f=>f>=10800000&&f<13600000;
// A tone: 885 is 88.5 Hz. DCS is 0x8000 and the code read as a decimal number: 23 is D023. 0x4000 with it inverted
const tin=v=>v===0||v===65535?'':v&0x8000?tdec((v&0x4000?0x3000:0x2000)|parseInt(String(v&0x3ff),8)):tdec(0x1000|v&4095);
const tout=s=>{const v=tenc(s||'');if(!v)return 0;const k=v>>12,x=v&4095;if(k===1)return x;return DCS.includes(x)||x===0o645?0x8000|(k===3?0x4000:0)|+x.toString(8):null};
// 0x80 in the table: deleted on the radio, which leaves parts of the channel behind
const hasCh=i=>img[VAL+i]!==0x80&&bcd(o(i),4)>0;
// Byte 12: 0x18 what opens the speaker. Byte 13: 0x80 has a name, 0x40 scan, 0x20 unknown, 0x18 power (0 Low, 1 and 2 Medium, 3 High), 4 AM, 1 narrow. Byte 15: 0x10 compander, 0 to 8 scrambler
function getCh(i){const a=o(i),t=bcd(a+4,4),tx=t>0?t:0,f=img[a+13],p=f>>3&3;
 return{name:f&128?gname(nm(i),8):'',rx:bcd(a,4),tx,perm:tx?0:1,mode:f&4?'AM':'FM',narrow:!!(f&1),rxt:tin(b16(a+10)),txt:tin(b16(a+8)),high:p===3,mid:p===1||p===2,scan:!!(f&64),opens:img[a+12]>>3&3,comp:!!(img[a+15]&16),scr:img[a+15]&15}}
function setCh(i,c){const a=o(i),fresh=!hasCh(i),was=fresh?null:getCh(i);if(fresh){img.fill(0,a,a+16);img[a+12]=8;img[VAL+i]=0;pname(nm(i),8,'',0)}
 const am=c.mode==='AM',new_=k=>!was||c[k]!==was[k];if(new_('rx'))pbcd(a,4,c.rx);
 if(c.perm===1||!c.tx||am&&new_('tx')){if(!was||was.tx)img.set(NONE,a+4)}else if(new_('tx'))pbcd(a+4,4,c.tx);	// nothing new on AM transmits
 if(new_('txt'))p16(a+8,tout(c.txt)||0);if(new_('rxt'))p16(a+10,tout(c.rxt)||0);
 let f=img[a+13];if(new_('high')||new_('mid'))f=f&0xc7|(c.high?3:c.mid?1:0)<<3;if(new_('narrow'))f=f&0xfe|(c.narrow?1:0);f=f&0xbb|(am?4:0)|(c.scan?64:0);
 if(new_('name')){const n=c.name||'';f=f&0x7f|(n?128:0);pname(nm(i),8,n,0)}img[a+13]=f;
 if(c.opens)img[a+12]=img[a+12]&0xe7|(c.opens&3)<<3;if(c.comp!==undefined)img[a+15]=img[a+15]&0xef|(c.comp?16:0);if(c.scr!==undefined)img[a+15]=img[a+15]&0xf0|c.scr&15}
const delCh=i=>{wipe(o(i),16);wipe(nm(i),8);img[VAL+i]=255};
const dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+16);img.copyWithin(nm(j),nm(i),nm(i)+8);img[VAL+j]=0};
const USE=[0x8a1,0x8a4,0x8a6];	// the channels of side A and B, and the priority channel
function swapCh(a,b){for(const[f,n]of[[o,16],[nm,8],[i=>VAL+i,1]]){const t=img.slice(f(a),f(a)+n);img.copyWithin(f(a),f(b),f(b)+n);img.set(t,f(b))}
 for(const w of USE){const v=chn(w)-1;if(v===a)pchn(w,b+1);else if(v===b)pchn(w,a+1)}}	// they move along
/* ---------- files ---------- */
// The memory has no name of the model in it, so it is known by its limits: a 10 m band, and 2 m for transmitting. The KG-1000G is laid out alike but has no 10 m
const LIMS=BANDS.flatMap(b=>b[4]?[b[1],b[4]]:[b[1]]),inside=(r,a,b)=>!!r&&r[0]>=a*1e5&&r[1]<(b+1)*1e5,isIt=d=>LIMS.every(a=>range(a,d))&&inside(range(0x68,d),24,34)&&inside(range(0x80,d),24,34)&&inside(range(0x78,d),130,180);
const looks=d=>{let bad=0;for(let i=0;i<NCH;i++){const x=d.subarray(o(i),o(i)+4);if(x.every(v=>v===255)||x.every(v=>v===0))continue;const f=bcd(0,4,x);if(!(f>=2000000))bad++}return bad<=2};
function parse(d){if(d.length<SIZE||d.length>SIZE+4096)return null;const s=d.slice(0,SIZE),ex=chirpNotes(d,SIZE,SIZE);if(d.length>SIZE&&!ex||!looks(s))return null;return(ex?ex.model==='KG-UV980P':isIt(s))?{img:s,extra:ex}:null}
// The radio needs a frequency in each of its 20 FM places. Those left empty here get the first station once more, and the page shows a station only once
const fmGetAt=(i,d=img)=>{const v=b16(FM+2*i,d);return v===65535?65535:Math.floor(v/10)};
function fmFill(d){const L=[...Array(NFM).keys()].map(i=>fmGetAt(i,d)),f=L.find(x=>x>=875&&x<=1080);if(f)L.forEach((x,i)=>{if(x===65535)p16(FM+2*i,f*10,d)});return!!f}
function build(m,raw){const d=m.slice();if(!raw)fmFill(d);return chirpFile(d,extra||{mem_extra:{},rclass:'KG980PRadio',vendor:'Wouxun',model:'KG-UV980P',variant:'',chirp_version:'next-20261204'})}
const blankImg=()=>new Uint8Array(SIZE).fill(255);
/* ---------- settings ---------- */
// heading, rows: name, where, choices (0: on or off), or what it is: 'ch' a channel, 'lim' whole MHz, 'volt', 'pw' 6 digits, 'id' 3 to 6 digits, 'own' the text the radio shows
const L=t=>t.map((x,i)=>[i,x]),each=(a,b,f)=>[...Array(b-a+1).keys()].map(k=>[k+a,f(k+a)]),from1=t=>t.map((x,i)=>[i+1,x]),two=(t,a,b,k)=>[[`${t}, side A`,a,k],[`${t}, side B`,b,k]];
const LAMP=L(['Off','Red','Orange','Green']),STEP=L([2.5,5,6.25,10,12.5,20,25,30,50,100].map(x=>x+' kHz')),groups=()=>[[0,'All channels'],...each(1,10,i=>`${i}: ${grName(i-1)||'no name'}`)];
const grName=i=>{const t=gname(GNM+8*i,8);return/^P{7}/.test(t)?'':t};	// seven or eight P are the radio's own way of saying that there is none
const SETS=[['Receiving',[...two('Squelch',0x8cb,0x8cc,[[0,'0 (open)'],...each(1,9,i=>i)]),['Dual watch',0x8cf,[[0,'On'],[1,'Off']]],['Selected side',0x8c8,L(['A, on the left','B, on the right'])],...two('Display',0x8c9,0x8ca,from1(['Frequency (VFO)','Channel number','Number and frequency','Number and name'])),...two('Channel in use',0x8a1,0x8a4,'ch'),...two('Frequency step',0x8cd,0x8ce,STEP),['Band of side A',0x8de,L(['2 m','70 cm','10 m','6 m','320 to 399 MHz','700 to 985 MHz'])],['AM by itself in the air band',0x8d8,0],['Speaker',0x8ae,from1(['In the radio','In the microphone','Both'])]]],
 ['Scanning',[['Scan resumes',0x8b5,from1(['After a while, also on a signal (TO)','After the signal (CO)','Never: stops on a signal (SE)'])],...two('Channel scan covers',0x8aa,0x8ab,groups),['Priority channel is scanned',0x8bd,0],['Priority channel',0x8a6,'ch'],['Scan looks at the tone too',0x903,0],['A tone that was found is saved for',0x8dd,from1(['Receiving','Transmitting','Both'])]]],
 ['Transmitting',[['Time limit',0x8b2,each(1,60,i=>i+' min')],['Time limit alert',0x8b3,[[0,'Off'],...each(1,10,i=>i+' s before')]],['Medium power',0x8ac,from1(['20 W','10 W'])],['Busy lock, side A',0x8bc,0],['Busy lock, side B',0x8db,0],['Roger beep',0x8b4,L(['Off','At the start','At the end','Both'])],['Repeater tone burst',0x8bb,from1(['1750 Hz','2100 Hz','1000 Hz','1450 Hz'])]]],
 ['Sounds',[['Startup beep',null],['Key beep',0x8c2,0],['Voice prompts',0x8b1,L(['Off','Chinese','English'])]]],
 ['Screen',[['Light goes off after',0x8f3,[[0,'Never'],...each(1,20,i=>i+' s'),[21,'Light is off']]],['Light while waiting',0x8c6,LAMP],['Light while receiving',0x8c7,LAMP],['Light while transmitting',0x8c5,LAMP],['Your text',0x50,'own']]],
 ['Radio',[['Fan',0x8d5,L(['While transmitting','When hot, and while transmitting','Always'])],['Switches itself off after',0x8d3,[[0,'Never'],...each(1,5,i=>i*30+' min')]],['Switches off at low voltage',0x8d4,0],['Doesn’t transmit at low voltage',0x905,0],['Lowest voltage for transmitting',0x906,'volt'],['Keys are locked now',0x8c3,0],['Keys lock by themselves',0x8d2,0],['The radio’s menu can be used',0x8c0,0],['Password for changing the mode',0x4c,'pw']]],
 ['Repeater',[['The radio works as',0x8d6,L(['A normal radio','A cross-band repeater, one direction (X-DIRPT)','A cross-band repeater, both directions (X-TWRPT)','The receiver of a repeater (RPT-RX)','A two-way repeater (T-W RPT)'])],['Speaker while repeating',0x8d0,0],['PTT while repeating',0x8d1,0],['Goes on after the signal for',0x8ad,[[0,'Off'],...each(1,50,i=>i*100+' ms')]],['Confirmation tone',0x8dc,0]]],
 ['Calls with DTMF',[['Own caller ID',0x8e0,'id'],['Caller ID is sent',0x8b9,0],['Caller ID, when',0x8b7,from1(['At the start','At the end','Both'])],['Caller ID, delay',0x8bf,each(1,10,i=>i*100+' ms')],['Heard while sending',0x8b6,L(['Nothing','Keys','Caller ID','Both'])],['Length of a tone',0x8d9,each(0,21,i=>80+20*i+' ms')],['Pause between tones',0x8da,each(0,22,i=>60+20*i+' ms')],['Rings for',0x8b8,[[0,'Off'],...each(1,10,i=>i+' s')]]]],
 ['Remote control',[['Can be controlled by another radio',0x8ba,0],['Remote switching (RC POWER)',0x8b0,L(['Stop','Open'])],['Code MCC',0x8e4,'id'],['Code SCC',0x8e8,'id'],['Code CTRL',0x8ec,'id']]],
 ['Frequency limits',[...BANDS.flatMap(([t,a,x,y])=>[[`Receives ${t}: from`,a,'lim',x,y],[`Receives ${t}: to`,a+2,'lim',x,y]]),...BANDS.filter(b=>b[4]).flatMap(([t,,x,y,a])=>{t=t.split(' and')[0];x=TXLOW[a]||x;return[[`Transmits on ${t}, from`,a,'lim',x,y],[`Transmits on ${t}, to`,a+2,'lim',x,y]]})]]];
const len=k=>k==='own'?8:['pw','id'].includes(k)?3:['ch','lim','volt'].includes(k)?2:1;
const hasSet=()=>!blank(0x8a0,96),none=(m,h)=>page(m,el('h2',{textContent:h}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
const pickOf=(v,c,to)=>sl(v,c.some(([k])=>k===v)?c:[[v,`as on the radio (${v})`],...c],to),done=()=>{touch();draw()};
const num=(v,lo,hi,put,t)=>inp(v,x=>{const n=+String(x).replace(',','.');if(!String(x).trim()||!(n>=lo&&n<=hi)){say(t);return false}put(n);done()},{inputMode:'decimal'}),chNum=(v,put)=>num(v,1,NCH,n=>put(Math.round(n)),`Channels are 1 to ${NCH}.`);
// Six digits in three bytes; a C ends a shorter number
const six=a=>[...img.slice(a,a+3)].map(x=>x.toString(16).padStart(2,'0')).join(''),psix=(a,s)=>{for(let k=0;k<3;k++)img[a+k]=parseInt(s.slice(2*k,2*k+2),16)};
// The text the radio shows: letters and digits, each less 48; 0x50 ends it
const own=()=>{let s='';for(let k=0;k<8;k++){const x=img[0x50+k];if(x>=0x50)break;s+=String.fromCharCode(x+48)}return s};
function ctl(r){const[,a,k0,lo,hi]=r;if(a===null)return noSound('No switch: none is known in its maker’s firmware');const k=typeof k0==='function'?k0():k0;
 if(k===0)return el('input',{type:'checkbox',checked:img[a]===1,onchange(e){img[a]=e.target.checked?1:0;done()}});
 if(Array.isArray(k))return pickOf(img[a],k,v=>{img[a]=+v;done()});
 if(k==='ch')return chNum(chn(a)||'',n=>pchn(a,n));
 if(k==='lim')return num(Math.floor(bcd(a,2)/10)||'',lo,hi,n=>pbcd(a,2,Math.floor(n)*10),`Whole MHz, ${lo} to ${hi}.`);
 if(k==='volt')return num((b16(a)/100).toFixed(1),9.5,10.5,n=>p16(a,Math.round(n*10)*10),'9.5 to 10.5 volts.');
 if(k==='pw')return inp(six(a),v=>{if(!/^\d{6}$/.test(v)){say('A password has 6 digits. 000000 is none.');return false}psix(a,v);done()},{maxLength:6,inputMode:'numeric'});
 if(k==='id')return inp(six(a).replace(/[^\d].*/,''),v=>{const mine=a===0x8e0;if(!(mine?/^[1-9]\d{2,5}$/:/^\d{3,6}$/).test(v)){say(mine?'3 to 6 digits, and the first isn’t 0.':'3 to 6 digits.');return false}psix(a,v.padEnd(6,'c'));done()},{maxLength:6,inputMode:'numeric'});
 return inp(own(),v=>{if(!/^[0-9A-Za-z]{0,8}$/.test(v)){say('Letters and digits, up to 8, without a space.');return false}for(let i=0;i<8;i++)img[a+i]=i<v.length?v.charCodeAt(i)-48:0x50;done()},{maxLength:8})}
function settings(m){if(!hasSet())return none(m,'Settings');
 page(m,...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),...(h==='Frequency limits'?[el('p',{className:'note',textContent:'Up to the end of the MHz: 174 goes to 174.9975. Wider limits don’t make the radio work well there and can harm its transmitter. What you may transmit on doesn’t change: outside the ham bands and GMRS that is your own responsibility.'})]:[]),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('p',{className:'note',textContent:'Power, width, tones, compander and scrambler belong to a channel. A side in VFO mode has them on the VFO page. The keys are on the Buttons page.'}),
  el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))}
/* ---------- buttons ---------- */
const KEY=L(['Nothing','Change the side or band (B/SW)','MENCH, as its maker calls it','Power (H-M-L)','Channels or frequency (VFO/MR)','Direction of the shift (SET-D)','Dual watch (TDR)','Squelch (SQL)','Scan','FM broadcast','Look for a CTCSS tone','Look for a DCS code']),KEYS=[['Key A',0x8f0,KEY],['Key B',0x8f1,KEY],['Key C',0x8f2,KEY],['Key PF1',0x8d7,L(['Nothing','Stun another radio','Kill another radio','Monitor','Inspection'])]];
function buttons(m){if(!hasSet())return none(m,'Buttons');
 page(m,el('h2',{textContent:'Buttons'}),el('fieldset',{},...KEYS.flatMap(([n,a,k])=>field(n,pickOf(img[a],k,v=>{img[a]=+v;done()})))),
  el('p',{className:'note',textContent:'A, B, C and PF1 are the keys its maker’s firmware lets you change, to the functions in these lists. The other keys are fixed. Weather and Spectrum, as on MIKA and KITSUNE radios, aren’t among its functions.'}),
  el('p',{className:'note',textContent:'Stun and Kill are its maker’s DTMF commands to another radio that allows remote control. Use them only on your own radios.'}))}
/* ---------- FM broadcast ---------- */
const fmradio=m=>fmpage(m,{n:NFM,fa:i=>FM+2*i,na:()=>FM,nl:0,pad:255,once:true,get:i=>fmGetAt(i),put:(i,f)=>p16(FM+2*i,f*10),ok:()=>true,first(){},
 how:'Give FM broadcast to key A, B or C on the Buttons page to switch it on with one press. The radio has 20 places and keeps no names. It needs a frequency in each, so places you leave empty get the first station again; this list shows it once. How FM broadcast works on the radio is up to its maker’s firmware.'});
/* ---------- scan groups, VFO ---------- */
const table=(cols,heads,rows)=>el('fieldset',{style:'grid-template-columns:'+cols},...heads.map(t=>el('b',{textContent:t})),...rows.flat()),name=(e,t)=>{e.setAttribute('aria-label',t);return e},tx=t=>el('span',{textContent:t});
function scangroups(m){if(!hasSet())return none(m,'Scan groups');const box=(a,t)=>name(chNum(b16(a),n=>p16(a,n)),t);
 page(m,el('h2',{textContent:'Scan groups'}),table('40px 1fr 1fr 1fr 1fr',['','Name','From channel','To channel','Channels in it'],[...Array(10).keys()].map(i=>{const a=GRP+4*i,x=b16(a),y=b16(a+2);let c=0;for(let k=x;k<=y&&k<=NCH;k++)if(k>0&&hasCh(k-1))c++;
  return[tx(i+1),name(inp(grName(i),v=>{pname(GNM+8*i,8,v,0);done()},{maxLength:8}),`Name of group ${i+1}`),box(a,`Group ${i+1} from`),box(a+2,`Group ${i+1} to`),tx(x>y?'From is after To':c)]})),
  el('p',{className:'note',textContent:'A group is all channels from one number to another. Channels don’t have to be in one. Settings, under Scanning, has what the channel scan covers on each side: a group or all channels. Single channels are left out with Scan on the Channels page.'}))}
const VFO=['Side A, 2 m and air band','Side A, 70 cm','Side A, 10 m','Side A, 6 m','Side A, 320 to 399 MHz','Side A, 700 to 985 MHz','Side B'].map((t,k)=>[t,0x830+16*k,k]),OPENS=from1(['Tone','Tone or DTMF','Tone and DTMF']),SCR=[[0,'Off'],...each(1,8,i=>i)];
const bits=(a,l,n,c)=>{const v=img[a]>>l&(1<<n)-1,put=x=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|x<<l&k;done()};return c?pickOf(v,c,x=>put(+x)):el('input',{type:'checkbox',checked:!!v,onchange(e){put(e.target.checked?1:0)}})};
function vfos(m){if(!hasSet())return none(m,'VFO');const dl=el('datalist',{id:'tones'},...CTC.map(t=>el('option',{value:t})));
 const fr=(a,k)=>{const[x,y]=rxr(k);return inp(mhz(bcd(a,4)||0),v=>{const f=hz(v);if(f===null||(k===6?!can(f):f<x||f>y)){say(k===6?'Outside what this radio can receive.':`This VFO is for ${mhz(x)} to ${mhz(y)} MHz.`);return false}pbcd(a,4,f);done()},{inputMode:'decimal'})},off=a=>num((bcd(a,4)||0)/1e5,0,99.99,n=>pbcd(a,4,Math.round(n*1e5)),'Enter MHz, such as 0.6 or 5.');
 const tone=a=>inp(tin(b16(a)),v=>{const t=tenc(v)===null?null:tout(v);if(t===null){say('A tone is 60.0 to 260.0 Hz, or a DCS code such as D023N.');return false}p16(a,t);done()},{list:'tones',placeholder:'none'});
 page(m,...VFO.flatMap(([t,a,k])=>{const f=(n,e)=>{const r=field(n,e);e.setAttribute('aria-label',`${t}: ${n}`);return r},send=k<4||k===6;return[el('h2',{textContent:t}),el('fieldset',{},...f('Frequency',fr(a,k)),...(send?[...f('Shift',bits(a+14,0,2,L(['None','+','−']))),...f('Shift by, MHz',off(a+4)),...f('TX tone',tone(a+8)),...f('Power',bits(a+13,3,2,[[0,'Low'],[1,'Medium'],[2,'Medium, the second one'],[3,'High']]))]:[]),
  ...f('RX tone',tone(a+10)),...f('Width',bits(a+13,0,1,L(['25 kHz','12.5 kHz']))),...f('AM',bits(a+13,2,1)),...f('Opens with',bits(a+12,3,2,OPENS)),...f('Compander',bits(a+15,4,1)),...f('Scrambler',bits(a+15,0,4,SCR)))]}),
  el('p',{className:'note',textContent:'What each side starts with in frequency mode. Side A keeps one for each band. The radio changes these itself while you tune.'}),dl)}
/* ---------- cable ---------- */
// A packet: DA, command, FF to the radio or 00 from it, length, data, and the low 4 bits of the sum. Data and sum travel scrambled, each byte with the one sent before it
const ID=0x80,END=0x81,RD=0x82,WR=0x83,HEAD=0xda,SEED=0x57;
function pack(c,d){const s=c+255+d.length+d.reduce((a,x)=>a+x,0)&15,r=[HEAD,c,255,d.length];let k=SEED;for(const x of[...d,s])r.push(k^=x);return r}
function unpack(c,r){if(r.length<5||r[0]!==HEAD||r[1]!==c||r[2]!==0||r.length!==r[3]+5)return null;let k=SEED,s=c+r[3];const d=[];for(const x of r.slice(4)){d.push(k^x);k=x}const e=d.pop();return((s+d.reduce((a,x)=>a+x,0))&15)===e?d:null}
const talk=async(c,d,n,ms)=>unpack(c,await xf(pack(c,d),n+5,ms,true));
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on and wait until it shows its frequencies.';
let other='';
// How long the first answer is isn't known: its fourth byte says it. The sum of the very first one can be wrong, then it is asked again
async function knock(){other='';for(let t=0;t<3;t++){const h=await xf(pack(ID,[]),4,900,true);if(h.length<4||h[0]!==HEAD||h[1]!==ID)return false;const b=await xf([],h[3]+1,900),r=unpack(ID,[...h,...b]);if(!r){await nap(100);continue}
 const n=String.fromCharCode(...r.slice(0,10)).replace(/[^ -~].*$/s,'').trim();if(!n.startsWith('KG-UV950')){other=n||'?';throw new Err(`This radio calls itself “${other}”, and not KG-UV950R2 as the KG-UV980P does. It is left alone. Nothing was changed.`)}return true}return false}
async function blk(a){for(let t=0;t<4;t++){const r=await talk(RD,[a>>8,a&255,BL],BL+2,900);if(r&&r.length===BL+2&&r[0]===a>>8&&r[1]===(a&255))return r.slice(2);await nap(300);if(t>0)await knock()}
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
async function right(){const d=new Uint8Array(SIZE).fill(255);d.set(await blk(0x40),0x40);d.set(await blk(0x80),0x80);if(isIt(d))return true;other='?';return false}
const open=p=>api('/open?baud=19200&port='+encodeURIComponent(p));
const bye=async()=>{try{await xf(pack(END,[]),0,1);await nap(60)}catch(e){}try{await api('/close')}catch(e){}};
async function hello(p){await open(p);for(let t=0;;t++){if(stop)throw new Err('');if(await knock())break;if(t>7)throw new Err(LOST);await nap(300)}
 if(!await right())throw new Err('This radio answers like a KG-UV980P, but its memory has no 10 m band like one. It may be a KG-1000G or another relative, so it is left alone. Nothing was changed.')}
async function who(p){await open(p);for(let t=0;t<3;t++){if(stop)throw new Err('');try{if(await knock()){const y=await right();await bye();return y?{fw:''}:null}}catch(e){if(other)return null;throw e}await nap(250)}return null}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=BL){if(stop)throw new Err('');if(!(a&0x1ff))step(name,f0+(f1-f0)*a/SIZE);d.set(await blk(a),a)}
 if(!looks(d)||!isIt(d))throw new Err('What the radio sent doesn’t look like a KG-UV980P’s memory, so it is left alone.');return d}
// Where CHIRP writes, in the same pieces: address, size, how many. Nothing else is ever written
const MAP=[[0x4c,12,1],[0x60,16,3],[FM,40,1],[0x830,16,13],[0x900,8,1],[GRP,64,2],[CH,64,249],[0x4840,48,1],[NM,64,124],[0x6800,8,7],[VAL,64,15],[0x73c0,39,1]].flatMap(([a,n,k])=>[...Array(k).keys()].map(i=>[a+i*n,n]));
async function put(d,todo,f0,f1){for(let k=0;k<todo.length;k++){const[a,n]=todo[k];if(!(k&7))step('Writing… Don’t touch the cable.',f0+(f1-f0)*k/todo.length);let ok=false;
  for(let t=0;t<3&&!ok;t++){const r=await talk(WR,[a>>8,a&255,...d.slice(a,a+n)],2,2500);ok=!!r&&r[0]===a>>8&&r[1]===(a&255);if(!ok)await nap(300)}
  if(!ok)throw new Err('The radio didn’t confirm a block, so its memory is incomplete now. Switch it off and on and choose Write radio again. Backups… at the top has the copy from just before.')}}
const KNOWN=[...SETS.flatMap(([,R])=>R).filter(r=>r[1]!==null).map(r=>[r[1],len(r[2])]),...KEYS.map(k=>[k[1],1]),[GRP,40],[GNM,80],...VFO.map(v=>[v[1],16])],CHANS=[[CH,16*NCH],[NM,8*NCH],[VAL,NCH]];
// Everything the pages show comes from the file. What isn't known stays as it is on the radio. A radio in channel mode has to have the channel it is on
function plan(old){const want=old.slice(),take=[...CHANS],from=img.slice();if(hasSet())take.push(...KNOWN.filter(([a,n])=>!blank(a,n)));if(fmFill(from))take.push([FM,2*NFM]);for(const[a,n]of take)want.set(from.subarray(a,a+n),a);
 const first=all(NCH,hasCh)[0]+1;for(const w of USE){const n=chn(w,want);if(!(n>0&&n<=NCH&&hasCh(n-1)))pchn(w,first,want);take.push([w,2])}
 const same=(d,a,n)=>{for(let i=a;i<a+n;i++)if(d[i]!==want[i])return false;return true},todo=MAP.filter(([a,n])=>!same(old,a,n));
 return todo.length?[{name:'Channels and settings',size:SIZE,write:(a,b)=>put(want,todo,a,b),good:now=>take.every(([a,n])=>same(now,a,n))}]:[]}
const mayTx=f=>BANDS.some(([,,,,a],k)=>{if(!a)return false;const[x,y]=range(a)||(k?DEF[k]:DEF[6]);return f>=x&&f<=y});
addRadio({id:'uv980p',name:'Wouxun KG-UV980P',short:'KG-UV980P',nch:NCH,nameLen:8,ext:'.img',accept:'.img,.bin',setWord:'',modes:[['FM','FM'],['AM','AM']],tabs:{'FM memory':fmradio,Settings:settings,Buttons:buttons,'Scan groups':scangroups,VFO:vfos},
 startText:'For the KG-UV980P mobile radio with the firmware it came with. Opens the .img files CHIRP saves for it. Files saved here open in CHIRP too.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A KG-UV980P .img file starts at 32,768 bytes. The .kg files of Wouxun’s own program can’t be opened.',
 how:'Switch the radio on normally and push the plug of the programming cable all the way in. No keys to hold.',after:'If the radio doesn’t show the changes, switch it off and on.',
 blank:blankImg,parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Opens with',pickOf(c.opens||1,OPENS,v=>{c.opens=+v;up()})),...field('Compander',el('input',{type:'checkbox',checked:!!c.comp,onchange(e){c.comp=e.target.checked;up()}})),...field('Scrambler',pickOf(c.scr||0,SCR,v=>{c.scr=+v;up()})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx;if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio doesn’t have that DCS code.');if(!can(c.rx))n.push('Outside what this radio receives with its limits on the Settings page.');
  if(air(c.rx)&&c.mode!=='AM')n.push('The air band is AM.');if(c.mode==='AM'&&t)n.push('This AM channel still has a transmit frequency: set Allow to Receive only.');
  if(t&&!mayTx(t))n.push('Outside the radio’s transmit limits: it won’t transmit here. They are on the Settings page, for 10 m, 6 m, 2 m and 70 cm.');
  if(c.scr&&t)n.push('Scrambled speech isn’t allowed on the ham bands and GMRS.');
  if(t>46755000&&t<46772500&&t%2500===1250)n.push('GMRS 8 to 14 allows half a watt and narrow only, and no mobile radio may transmit there. The maker’s firmware doesn’t see to that, also not with Low: set Allow to Receive only.');return n},
 fit(c){if(!['FM','AM'].includes(c.mode))return c.mode+', which this radio can’t do';if(!can(c.rx))return'outside this radio’s range';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,8).trimEnd()}},
 picker:()=>({el:null,say:'Names are cut to 8 characters.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>blk(i*BL),why:'Do this once, before you change anything.',say:'This reads the whole 32 KB: channels, all settings, and what else the radio keeps there. The firmware isn’t in it.'},
 noFw:'This radio keeps the firmware it came with. There is no MIKA firmware for it, and nothing here installs one. No firmware file or way to update it is known.',
 help:[['Changing channels and settings on a KG-UV980P','Switch the radio on normally, then Read radio, edit, Write radio. Only what differs is sent, and then everything is read back and compared. Reading takes about half a minute.','The radio keeps its maker’s firmware, so the menus and buttons of MIKA and KITSUNE are not on it. All its settings are here, on the pages Settings, Buttons, FM memory, Scan groups and VFO.','The program asks the radio which one it is first. The KG-1000G gives the same answer, so it looks at the radio’s frequency limits too, and leaves a radio without a 10 m band alone.','What isn’t known in the radio’s memory is in the backup, but it is never changed.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Wouxun KG-UV980P.']],
});
})();
