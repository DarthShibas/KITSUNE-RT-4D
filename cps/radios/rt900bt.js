// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Radtel RT-900 BT, the model with Bluetooth, with the firmware of its maker, V1.20P: 999 channels of 32 bytes, then the two VFOs, the
// settings and DTMF codes. The file is the radio's memory as CHIRP's .img files have it, with the calibration, which is never written.
// Layout and cable commands as published for this radio. There is no MIKA firmware for it so far.
(()=>{
'use strict';
const NCH=999,BL=64,SIZE=0xf280,SET=0x9000,DTM=0xa000,DEND=0xa140,CEND=0x7d00,o=i=>32*i;
const D=[...DCS,0o645].sort((a,b)=>a-b);
const bcd=(d,a)=>{let v=0;for(let k=3;k>=0;k--){const x=d[a+k];if((x&15)>9||x>>4>9)return 0;v=v*100+(x>>4)*10+(x&15)}return v},wbcd=(a,v)=>{for(let k=0;k<4;k++){const x=v%100;img[a+k]=Math.floor(x/10)<<4|x%10;v=Math.floor(v/100)}};
const can=f=>f>=1800000&&f<=100000000,air=f=>f>=10800000&&f<=13697500,sends=f=>f>=13600000&&f<=18000000||f>=20000000&&f<=26000000||f>=33000000&&f<=52000000;
const tin=v=>v===0||v===65535?'':v>=600?(v/10).toFixed(1):v<=D.length?tdec(0x2000|D[v-1]):v<=2*D.length?tdec(0x3000|D[v-D.length-1]):'';
const tout=s=>{const v=tenc(s||'');if(!v)return 0;const k=v>>12,x=v&4095;if(k===1)return x;const n=D.indexOf(x);return n<0?null:n+1+(k===3?D.length:0)};
const hasCh=i=>img[o(i)]!==255&&bcd(img,o(i))>0;
// Byte 14, bits 0 and 1: 0 High, 1 Medium, 2 Low, not in the order of the UV-13 Pro. Byte 15: 64 narrow, 8 busy lock, 4 scan, 2 AM
function getCh(i){const a=o(i),rx=bcd(img,a),tx=bcd(img,a+4),p=img[a+14]&3,f=img[a+15],am=!!(f&2)||air(rx);
 return{name:gname(a+20,12),rx,tx,perm:tx?0:1,mode:am?'AM':'FM',narrow:!!(f&64),rxt:tin(rd16(a+8)),txt:tin(rd16(a+10)),high:p===0||p===3,mid:p===1,scan:!!(f&4),busy:!!(f&8)}}
function setCh(i,c){const a=o(i),new_=!hasCh(i),was=new_?-1:bcd(img,a+4);if(new_){img.fill(0,a,a+16);img.fill(255,a+16,a+32)}
 const am=c.mode==='AM',amWas=!new_&&(!!(img[a+15]&2)||air(bcd(img,a)));wbcd(a,c.rx);
 if(c.perm===1||!c.tx)img.fill(255,a+4,a+8);else if(c.tx!==was)am?img.fill(255,a+4,a+8):wbcd(a+4,c.tx);	// nothing new on AM transmits
 wr16(a+8,tout(c.rxt)||0);wr16(a+10,tout(c.txt)||0);const p=c.high?0:c.mid?1:2;if(!(c.high&&(img[a+14]&3)===3))img[a+14]=img[a+14]&0xfc|p;
 img[a+15]=img[a+15]&0xb3|(c.narrow?64:0)|(c.busy?8:0)|(c.scan?4:0);if(!am)img[a+15]&=0xfd;else if(!amWas||!air(c.rx))img[a+15]|=2;	// the air band is AM without the bit too
 if(c.name!==gname(a+20,12))pname(a+20,12,c.name||'')}
const delCh=i=>wipe(o(i),32),dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+32)};
const swapCh=(a,b)=>{const t=img.slice(o(a),o(a)+32);img.copyWithin(o(a),o(b),o(b)+32);img.set(t,o(b))};
/* ---------- files ---------- */
const looks=d=>{let bad=0,has=0;for(let i=0;i<NCH;i++)if(d[o(i)]!==255){can(bcd(d,o(i)))?has++:bad++}return bad<=2};
// CHIRP's .img, a backup made here, or a .bin that ends with the calibration
function parse(d){const ex=chirpNotes(d,0xf240,SIZE);if(d.length!==SIZE&&d.length!==0xf250&&!ex)return null;if(ex&&!/^RT-900/.test(ex.model||''))return null;
 const s=new Uint8Array(SIZE).fill(255);s.set(d.subarray(0,ex?Math.min(SIZE,mark(d)):Math.min(SIZE,d.length)));return looks(s)?{img:s,extra:ex}:null}
const mark=d=>{for(let i=0xf240;i<=SIZE;i++)if(MAGIC.every((m,k)=>d[i+k]===m))return i;return SIZE};
const build=m=>chirpFile(m,extra||{mem_extra:{},rclass:'RT900BT',vendor:'Radtel',model:'RT-900_BT',variant:'',chirp_version:'next-20261120'});
/* ---------- settings ---------- */
// heading, rows: name, byte behind 0x9000, choices (0: on or off), then the lowest bit and the number of bits if it isn't the whole byte
const L=t=>t.map((x,i)=>[i,x]),each=(a,b,f)=>[...Array(b-a+1).keys()].map(k=>[k+a,f(k+a)]),SHOW=L(['Name','Frequency','Channel number']),MODE=L(['Frequency','Channel']);
const SETS=[['Receiving',[['Squelch',0,[[0,'0 (open)'],...each(1,9,i=>i)]],['Scan resumes',10,[[1,'After the signal'],[0,'After some seconds'],[2,'Never: stays on a signal']]],['Dual watch',4,0],['One side on the screen, with dual watch off',0x24,0],['Side A shows',26,MODE,0,1],['Side B shows',26,MODE,4,1],['Noise reduction',0x31,0],['FM broadcast switched off',25,0]]],
 ['Transmitting',[['Time limit',5,[[0,'Off'],...each(1,5,i=>i*15+' s')]],['PTT transmits on',0x13,[[0,'The selected side'],[1,'Always A'],[2,'Always B']]],['Busy lock in the VFO',15,0],['VOX',2,[[0,'Off'],...each(1,9,i=>i+' of 9')]],['VOX ends after',32,each(0,15,i=>(i+5)*100+' ms')],['Quiet tail',20,0],['Roger beep',23,L(['Off','Beep','1200 Hz tone'])],['Repeater tail',21,[[0,'Off'],...each(1,10,i=>i*100+' ms')]],['Repeater tail, delay',22,[[0,'Off'],...each(1,10,i=>i*100+' ms')]],['Repeater tone burst',0x1e,L(['1000 Hz','1450 Hz','1750 Hz','2100 Hz'])],['DTMF ID is sent',11,L(['Never','At the start','At the end','Both'])],['DTMF ID, delay',12,L(['None','100 ms','200 ms','400 ms','600 ms','800 ms','1000 ms'])],['DTMF heard while sending',9,L(['Off','Keys','ID','Keys and ID'])]]],
 ['Sounds',[['Startup beep',null],['Key beep',6,0],['Voice prompts',7,0],['Language',8,L(['English','Chinese'])]]],
 ['Screen',[['Light goes off after',3,L(['Always on','5 s','10 s','15 s','20 s','30 s','1 min','2 min','3 min'])],['Channels on side A show',13,SHOW],['Channels on side B show',14,SHOW],['Menu closes after',33,[...each(0,9,i=>(i+1)*5+' s'),[10,'1 min']]],['Start picture',28,L(['Logo','Battery voltage'])]]],
 ['Radio',[['Keys lock by themselves',16,L(['Off','After 5 s','After 10 s','After 15 s'])],['Keys are locked now',27,0],['Battery saver',1,L(['Off','Normal','Super','Deep'])],['Bluetooth',0x1d,0],['Alarm',17,L(['Sounds here only','Sends a tone','Sends a code'])],['Alarm is heard here',18,0],['A tone that was found is saved for',41,L(['Both','Transmitting','Receiving'])]]]];
const KEYS=L(['FM broadcast','Power','Scan','Search for a frequency','Weather','Alarm (SOS)','AM or FM','Bluetooth']);
const BTNS=[['Side key 1 (PF2)',0x2a,0x2b],['Side key 2 (PF3)',0x2c,'Not known']];
const at=r=>[SET+r[1],r[3]||0,r[4]||8],gbit=([a,l,n],m=img)=>m[a]>>l&(1<<n)-1,pbit=([a,l,n],v)=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|v<<l&k};
const hasSet=()=>!blank(SET,BL),none=(m,h)=>page(m,el('h2',{textContent:h}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
const pickOf=(v,c,to)=>sl(v,c.some(([k])=>k===v)?c:[[v,`as on the radio (${v})`],...c],to);
function ctl(r){if(r[1]===null)return noSound('No switch: none is known in its maker’s firmware');const w=at(r),v=gbit(w),to=x=>{pbit(w,+x);touch();draw()};
 return r[2]?pickOf(v,r[2],to):el('input',{type:'checkbox',checked:v===1,onchange(e){to(e.target.checked?1:0)}})}
function settings(m){if(!hasSet())return none(m,'Settings');
 page(m,...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('p',{className:'note',textContent:'Power, width, tones and busy lock belong to a channel. The DTMF codes are kept as they are. The FM stations can’t be changed here: where the maker’s firmware keeps them isn’t known.'}),
  el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))}
function buttons(m){if(!hasSet())return none(m,'Buttons');
 page(m,el('h2',{textContent:'Buttons'}),keygrid(BTNS,b=>pickOf(img[SET+b],KEYS,v=>{img[SET+b]=+v;touch();draw()})),
  el('p',{className:'note',textContent:'The radio keeps its maker’s firmware, so only its side keys can be changed, and only to what is in these lists. As on MIKA and KITSUNE radios: Power on side key 1 and Weather on side key 2. Spectrum and Monitor aren’t in its lists.'}))}
/* ---------- cable ---------- */
const chars=s=>[...s].map(c=>c.charCodeAt(0)),HI=chars('PROGRAMBT80U'),GO=[...chars('SEND '),1,1,...Array(18).fill(0)],XO=[0x43,0x4f,0x20,0x37];
// Blocks travel scrambled, the same step both ways, but not the calibration
const mix=b=>b.map((x,i)=>{const k=XO[i&3];return k===32||x===0||x===255||x===k||x===(k^255)?x:x^k});
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on and wait until it shows its frequencies.';
// It answers with the bands it covers: 136 (or 100) to 180, 400 to 520, 200 to 260 and 330 to 400 MHz. Its relatives RT-900 without Bluetooth, RT-910 BT and GS-10B say the same
const BANDS=/^01(36|00)0180040005200200026001033004$/,hex=b=>[...b].map(x=>x.toString(16).padStart(2,'0')).join('');
let other=false;
async function knock(){other=false;const r=await xf(HI,1,900,true);if(r[0]!==6)return false;await nap(60);const F=await xf([0x46],16,1000,true);if(F.length<16)return false;
 if(!BANDS.test(hex(F))){other=true;throw new Err(`This radio answers in another way than an RT-900 BT with firmware V1.20P. Its memory may be laid out differently, so it is left alone. Nothing was changed.\n\nMenu 49 of the radio shows its version. Its answer: ${hex(F)}`)}
 return(await xf(GO,1,1500))[0]===6}
const open=p=>api('/open?baud=57600&port='+encodeURIComponent(p));
async function hello(p){await open(p);for(let t=0;t<8;t++){if(stop)throw new Err('');if(await knock())return;await nap(400)}throw new Err(LOST)}
// E ends the programming mode; the radio starts again after it
const bye=async()=>{try{await xf([0x45],0,1)}catch(e){}try{await api('/close')}catch(e){}};
async function who(p){await open(p);for(let t=0;t<3;t++){if(stop)throw new Err('');try{if(await knock()){await bye();return{fw:''}}}catch(e){if(other){await bye();return null}throw e}await nap(300)}return null}
const again=async n=>{for(let t=0;t<n;t++){if(stop)throw new Err('');if(await knock())return true;await nap(600)}return false};
async function rd(a){const h=[0x52,a>>8,a&255,BL];for(let t=0;t<4;t++){const r=await xf(h,BL+4,1200,true);if(r.length===BL+4&&h.every((x,i)=>x===r[i]))return a>=0xf000?r.slice(4):mix(r.slice(4));await nap(500);await again(3)}
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=BL){if(stop)throw new Err('');if(!(a&0x1ff))step(name,f0+(f1-f0)*a/SIZE);d.set(await rd(a),a)}
 if(!looks(d))throw new Err('What the radio sent doesn’t look like an RT-900 BT’s memory, so it is left alone.');return d}
// All of it, in order: a channel block that isn't sent is erased by this firmware. Not the hidden mode at 0xd000, and never the calibration
const OUT=[...Array(CEND/BL).keys()].map(k=>k*BL).concat(0x8000,SET,...[...Array((DEND-DTM)/BL).keys()].map(k=>DTM+k*BL));
async function put(d,f0,f1){for(let k=0;k<OUT.length;k++){const a=OUT[k];if(!(k&7))step('Writing… Don’t touch the cable.',f0+(f1-f0)*k/OUT.length);const r=await xf([0x57,a>>8,a&255,BL,...mix(d.slice(a,a+BL))],1,8000,true);
  if(r[0]!==6)throw new Err('The radio didn’t confirm a block, so its memory is incomplete now. Switch it off and on and choose Write radio again. Backups… at the top has the copy from just before.')}
 // It takes the new memory over when it starts again, so what is checked afterwards is what stays
 step('The radio starts again…',f1);await xf([0x45],0,1);await nap(2500);if(!await again(15))throw new Err('Everything was sent, but the radio didn’t answer after it started again, so it couldn’t be checked. Switch it off and on, then choose Write radio once more: if all is well, it says that there is nothing to write.')}
// Channels, settings, buttons and DTMF codes come from the file; the VFOs, and what isn't known, stay as they are on the radio
const KNOWN=[...SETS.flatMap(([,R])=>R).filter(r=>r[1]!==null).map(at),...BTNS.flatMap(b=>b.slice(1)).filter(b=>typeof b==='number').map(b=>[SET+b,0,8])];
function plan(old){const want=old.slice();want.set(img.subarray(0,o(NCH)));if(hasSet()){for(const[a,l,n]of KNOWN){const k=(1<<n)-1<<l;want[a]=want[a]&~k|img[a]&k}if(!blank(DTM,DEND-DTM))want.set(img.subarray(DTM,DEND),DTM)}
 const same=(a,b,x,y)=>{for(let i=x;i<y;i++)if(a[i]!==b[i])return false;return true},eq=b=>same(want,b,0,o(NCH))&&same(want,b,DTM,DEND)&&KNOWN.every(w=>gbit(w,want)===gbit(w,b));
 return eq(old)?[]:[{name:'Channels and settings',size:SIZE,write:(a,b)=>put(want,a,b),good:eq}]}
addRadio({id:'rt900bt',name:'Radtel RT-900 BT',short:'RT-900 BT',nch:NCH,nameLen:12,ext:'.img',accept:'.img,.bin',setWord:'',modes:[['FM','FM'],['AM','AM']],tabs:{Settings:settings,Buttons:buttons},
 startText:'For the model with Bluetooth and its maker’s firmware V1.20P. Opens the .img files CHIRP saves for it. Files saved here open in CHIRP too.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'An RT-900 BT .img file starts at 62,080 bytes. The .dat files of Radtel’s own program can’t be opened.',
 how:'Switch the radio on normally, set the volume low and push the plug all the way in. No keys to hold.',after:'If the radio doesn’t start again by itself, switch it off and on.',
 blank(){return new Uint8Array(SIZE).fill(255)},parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Busy lock',el('input',{type:'checkbox',checked:!!c.busy,onchange(e){c.busy=e.target.checked;up()}})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx;if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio doesn’t have that DCS code.');if(!can(c.rx))n.push('Outside what this radio can receive.');else if(c.rx>52000000)n.push('Above 520 MHz the radio receives only in its hidden wide mode.');
  if(air(c.rx)&&c.mode!=='AM')n.push('The air band is AM.');if(c.mode==='AM'&&t)n.push('This AM channel still has a transmit frequency: set Allow to Receive only.');
  if(t&&c.mode!=='AM'&&!sends(t))n.push('The radio names 136 to 180, 200 to 260 and 330 to 520 MHz as its bands. Whether it transmits here isn’t known.');
  if(t>46755000&&t<46772500&&t%2500===1250)n.push('GMRS 8 to 14 allows half a watt and narrow only. The maker’s firmware doesn’t see to that, and Low is about 1 W.');return n},
 fit(c){if(!['FM','AM'].includes(c.mode))return c.mode+', which this radio can’t do';if(!can(c.rx))return'outside this radio’s range';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,12).trimEnd()}},
 picker:()=>({el:null,say:'Names are cut to 12 characters.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>rd(i*BL),why:'Do this once, before you change anything. It holds the calibration, which is unique to your radio.',say:'This reads channels, settings, DTMF codes and the calibration. The firmware isn’t in it.'},
 noFw:'There is no MIKA firmware for this radio so far, and nothing here installs one. It keeps the firmware it came with. Its processor is a different kind from the one in the RT-900 without Bluetooth: never install firmware for that model.',
 help:[['Changing channels on an RT-900 BT','Switch the radio on normally, then Read radio, edit, Write radio. The whole memory is sent each time, so don’t touch the cable until it is finished.','This is for the model with Bluetooth and firmware V1.20P with 999 channels; menu 49 shows the version. The program asks the radio which bands it covers and leaves radios with other bands alone.','The RT-900 without Bluetooth, the RT-910 BT and the Radioddity GS-10B give the same answer, so the program can’t tell them from yours. Don’t use this page for them: their channels and side keys are laid out differently in places.','It works through the cable, not through Bluetooth.','The calibration is in the backup, but it is never written. The radio keeps its maker’s firmware, so the buttons and menus of MIKA and KITSUNE are not on it.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Radtel RT-900_BT.']],
});
})();
