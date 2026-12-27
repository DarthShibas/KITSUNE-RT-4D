// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Baofeng UV-13 Pro V2 (its ID screen, held 8 while switching on, says UV13SNRF) with the firmware of its maker: 1000 channels of 32 bytes,
// then the two VFOs, the settings, DTMF codes and the start text, in the order CHIRP's .img files have them.
// Layout and cable commands as published for its relatives, the UV-17 Pro and 5RM. There is no KITSUNE firmware for this radio.
(()=>{
'use strict';
const NCH=1000,BL=64,SIZE=0x8380,SET=0x8040,TXT=0x8340,AREAS=[[0,0x8040],[0x9000,0x40],[0xa000,0x2c0],[0xd000,0x40]],o=i=>32*i;
const BLOCKS=AREAS.flatMap(([a,n])=>[...Array(n/BL).keys()].map(k=>a+k*BL));	// where each 64 bytes of the file are on the radio
const D=['023','025','026','031','032','036','043','047','051','053','054','065','071','072','073','074','114','115','116','122','125','131','132','134','143','145','152','155','156','162','165','172','174','205','212','223','225','226','243','244','245','246','251','252','255','261','263','265','266','271','274','306','311','315','325','331','332','343','346','351','356','364','365','371','411','412','413','423','431','432','445','446','452','454','455','462','464','465','466','503','506','516','523','526','532','546','565','606','612','624','627','631','632','645','654','662','664','703','712','723','731','732','734','743','754'].map(x=>parseInt(x,8));
const bcd=(d,a)=>{let v=0;for(let k=3;k>=0;k--){const x=d[a+k];if((x&15)>9||x>>4>9)return 0;v=v*100+(x>>4)*10+(x&15)}return v},wbcd=(a,v)=>{for(let k=0;k<4;k++){const x=v%100;img[a+k]=Math.floor(x/10)<<4|x%10;v=Math.floor(v/100)}};
const RX=[[10800000,13600000],[13600000,17400000],[20000000,26000000],[35000000,39000000],[40000000,52000000]],air=f=>f>=10800000&&f<13600000,can=f=>RX.some(([a,b])=>f>=a&&f<=b);
const tin=v=>v===0||v===65535?'':v>=600?(v/10).toFixed(1):v<=D.length?tdec(0x2000|D[v-1]):v<=2*D.length?tdec(0x3000|D[v-D.length-1]):'';
const tout=s=>{const v=tenc(s||'');if(!v)return 0;const k=v>>12,x=v&4095;if(k===1)return x;const n=D.indexOf(x);return n<0?null:n+1+(k===3?D.length:0)};
const hasCh=i=>img[o(i)]!==255&&bcd(img,o(i))>0;
// Byte 14, bits 0 and 1: 0 High, 1 Low, 2 Medium. Byte 15: 64 narrow, 8 busy lock, 4 scan
function getCh(i){const a=o(i),rx=bcd(img,a),tx=bcd(img,a+4),p=img[a+14]&3,f=img[a+15],am=air(rx);
 return{name:gname(a+20,12),rx,tx,perm:tx?0:1,mode:am?'AM':'FM',narrow:!!(f&64),rxt:tin(rd16(a+8)),txt:tin(rd16(a+10)),high:p===0||p===3,mid:p===2,scan:!!(f&4),busy:!!(f&8)}}
function setCh(i,c){const a=o(i),was=hasCh(i)?bcd(img,a+4):-1;if(was<0){img.fill(0,a,a+16);img.fill(255,a+16,a+32)}
 wbcd(a,c.rx);if(c.perm===1||!c.tx)img.fill(255,a+4,a+8);else if(c.tx!==was)air(c.tx)?img.fill(255,a+4,a+8):wbcd(a+4,c.tx);	// nothing new in the air band
 wr16(a+8,tout(c.rxt)||0);wr16(a+10,tout(c.txt)||0);img[a+14]=img[a+14]&0xfc|(c.high?0:c.mid?2:1);img[a+15]=img[a+15]&0xb3|(c.narrow?64:0)|(c.busy?8:0)|(c.scan?4:0);
 if(c.name!==gname(a+20,12))pname(a+20,12,c.name||'')}
const delCh=i=>wipe(o(i),32),dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+32)};
const swapCh=(a,b)=>{const t=img.slice(o(a),o(a)+32);img.copyWithin(o(a),o(b),o(b)+32);img.set(t,o(b))};
/* ---------- files ---------- */
const MAGIC=[0,255,...[...'chirp'].map(c=>c.charCodeAt(0)),0xee,...[...'img'].map(c=>c.charCodeAt(0)),0,1];
const looks=d=>{let bad=0;for(let i=0;i<NCH;i++)if(d[o(i)]!==255&&!can(bcd(d,o(i))))bad++;return bad<=2};
function parse(d){if(d.length<SIZE||d.length>SIZE+4096)return null;const s=d.slice(0,SIZE);if(!looks(s))return null;let ex=null;
 for(let i=SIZE;i<=d.length-MAGIC.length;i++)if(MAGIC.every((m,k)=>d[i+k]===m)){try{ex=JSON.parse(atob(new TextDecoder().decode(d.slice(i+MAGIC.length))))}catch(e){}break}
 if(d.length>SIZE&&!(ex&&/^(UV-17R-Plus|UV-17Pro|5RM)$/.test(ex.model||'')))return null;return{img:s,extra:ex}}
function build(m){const meta=extra||{mem_extra:{},rclass:'DynamicRadioAlias',vendor:'Baofeng',model:'UV-17R-Plus',variant:'',chirp_version:'next-20261120'};
 return[m,new Uint8Array(MAGIC),btoa(JSON.stringify(meta).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')))]}
/* ---------- settings ---------- */
// heading, rows: name, byte behind 0x8040, choices (0: on or off), then the lowest bit and the number of bits if it isn't the whole byte
const L=t=>t.map((x,i)=>[i,x]),each=(a,b,f)=>[...Array(b-a+1).keys()].map(k=>[k+a,f(k+a)]),SHOW=L(['Name','Frequency','Channel number']),MODE=L(['Frequency','Channel']);
const SETS=[['Receiving',[['Squelch',0,L(['0 (open)',1,2,3,4,5])],['Scan resumes',10,[[1,'After the signal'],[0,'After some seconds'],[2,'Never: stays on a signal']]],['Dual watch',4,0],['Side A shows',26,MODE,0,4],['Side B shows',26,MODE,4,4],['FM broadcast switched off',25,0]]],
 ['Transmitting',[['Time limit',5,[[0,'Off'],...each(1,12,i=>i*15<60?i*15+' s':Math.floor(i/4)+' min'+(i%4?` ${i%4*15} s`:''))]],['Time limit alert',40,[[0,'Off'],...each(1,10,i=>i+' s before')]],['VOX',2,[[0,'Off'],...each(1,9,i=>i+' of 9')]],['VOX ends after',32,each(0,15,i=>(i+5)*100+' ms')],['Quiet tail',20,0],['Roger beep',23,0],['Repeater tail',21,each(0,10,i=>i*100+' ms')],['Repeater tail, delay',22,each(0,10,i=>i*100+' ms')],['DTMF heard while sending',9,L(['Off','Keys','ID','Keys and ID'])]]],
 ['Sounds',[['Startup beep',null],['Key beep',6,L(['Off','Beep','Voice','Both'])],['Voice prompts',7,0],['Voice',8,L(['English','Chinese'])]]],
 ['Screen',[['Light goes off after',3,[[0,'Always on'],...each(1,4,i=>i*5+' s')]],['Channels on side A show',13,SHOW],['Channels on side B show',14,SHOW],['Menu closes after',33,[...each(0,9,i=>(i+1)*5+' s'),[10,'1 min']]],['Start picture',28,L(['Text','Battery'])]]],
 ['Radio',[['Keys lock by themselves',16,0],['Battery saver',1,'save'],['Alarm key',17,L(['Sounds here only','Sends a tone','Sends a code'])],['Alarm is heard here',18,0],['A tone that was found is saved for',43,L(['Both','Receiving','Transmitting'])],['The radio’s menu has Reset',55,0]]]];
const at=r=>[SET+r[1],r[3]||0,r[4]||8],gbit=([a,l,n],m=img)=>m[a]>>l&(1<<n)-1,pbit=([a,l,n],v)=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|v<<l&k};
const hasSet=()=>!blank(SET,BL);
function ctl(r){if(r[1]===null)return noSound('No switch: none is known in its maker’s firmware');const w=at(r),v=gbit(w),to=x=>{pbit(w,+x);touch();draw()};if(!r[2])return el('input',{type:'checkbox',checked:v===1,onchange(e){to(e.target.checked?1:0)}});
 // The relatives have one or three ways to save the battery: what the radio had is kept, on means the first one
 if(r[2]==='save')return el('input',{type:'checkbox',checked:v>0&&v<255,onchange(e){to(e.target.checked?1:0)}});
 return sl(v,r[2].some(([k])=>k===v)?r[2]:[[v,`as on the radio (${v})`],...r[2]],to)}
function settings(m){const t=$('.page')?.scrollTop||0,P=(...k)=>{m.replaceChildren(el('div',{className:'page set'},el('div',{},...k)));$('.page').scrollTop=t};
 if(!hasSet())return P(el('h2',{textContent:'Settings'}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
 const txt=a=>inp(gname(a,12),v=>{pname(a,12,plain(v).slice(0,12).padEnd(12));touch();draw()},{maxLength:12});
 P(...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('h2',{textContent:'Text on the start picture'}),el('fieldset',{},...field('Line 1',txt(TXT)),...field('Line 2',txt(TXT+32))),
  el('p',{className:'note',textContent:'Power, bandwidth, tones and busy lock belong to a channel. The buttons and the FM stations of this radio can’t be changed here: its maker’s firmware doesn’t say where it keeps them.'}),
  el('p',{className:'note',textContent:'Squelch goes up to 5 here. If the radio’s menu has more, a higher value set there is kept.'}),el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))}
/* ---------- cable ---------- */
const chars=s=>[...s].map(c=>c.charCodeAt(0)),HI=chars('PROGRAMBFNORMALU'),GO=[0x53,0x45,0x4e,0x44,0x21,5,13,1,1,1,4,17,8,5,13,13,1,17,15,9,18,9,16,4,0],XO=[0x43,0x4f,0x20,0x37];
// Blocks travel scrambled: the same step both ways
const mix=b=>b.map((x,i)=>{const k=XO[i&3];return k===32||x===0||x===255||x===k||x===(k^255)?x:x^k});
const wait=ms=>new Promise(f=>setTimeout(f,ms));
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on and wait until it shows its frequencies.';
// The first answer is the bands it covers (16 bytes, such as 01 36 01 74 for 136 to 174 MHz), the second its name: UV13S   +L00000
let id='';const text=b=>String.fromCharCode(...b).replace(/[^ -~]+/g,' ').trim(),hex=b=>[...b].map(x=>x.toString(16).padStart(2,'0')).join(' ');
async function knock(){id='';const r=await xf(HI,1,700,true);if(r[0]!==6)return false;const F=await xf([0x46],16,1000);if(F.length<16)return false;const M=await xf([0x4d],15,1000);if(M.length<15)return false;
 id=text(M);if(!/UV-?13/i.test(id))throw new Err(`This radio calls itself “${id||'?'}”, and not UV13S as the UV-13 Pro V2 does. Its memory may be laid out in another way, so it is left alone. Nothing was changed.\n\nIts answers: ${hex(F)} / ${hex(M)}`);
 return(await xf(GO,1,1000)).length===1}
// After a read the radio takes a while to leave its programming mode, so it is asked for some seconds
async function hello(p){await api('/open?port='+encodeURIComponent(p));for(let t=0;t<10;t++){if(stop)throw new Err('');if(await knock())return;await wait(400)}throw new Err(LOST)}
const bye=async()=>{try{await api('/close')}catch(e){}};
async function who(p){await api('/open?port='+encodeURIComponent(p));for(let t=0;t<3;t++){if(stop)throw new Err('');try{if(await knock()){await bye();return{fw:''}}}catch(e){if(id)return null;throw e}await wait(300)}return null}
async function rd(a){for(let t=0;t<6;t++){const r=await xf([0x52,a>>8,a&255,BL],BL+4,1200,true);if(r.length===BL+4)return mix(r.slice(4));await wait(700);await knock()}	// it may have started again after a write
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let k=0;k<BLOCKS.length;k++){if(stop)throw new Err('');if(!(k&7))step(name,f0+(f1-f0)*k/BLOCKS.length);d.set(await rd(BLOCKS[k]),k*BL)}if(!looks(d))throw new Err('What the radio sent doesn’t look like a UV-13 Pro’s memory, so it is left alone.');return d}
// Everything goes in one piece and in order, as CHIRP and the maker's program send it: whether the radio would take single blocks isn't known
async function put(d,f0,f1){for(let k=0;k<BLOCKS.length;k++){const a=BLOCKS[k];if(!(k&7))step('Writing…',f0+(f1-f0)*k/BLOCKS.length);const r=await xf([0x57,a>>8,a&255,BL,...mix(d.slice(k*BL,k*BL+BL))],1,4000,true);
  if(r[0]!==6)throw new Err('The radio didn’t confirm a block, so its memory is incomplete now. Switch it off and on and choose Write radio again. The backup made just before is in the backups folder.')}}
// Channels, settings, DTMF codes and start text come from the file; the VFOs, and what isn't known, stay as they are on the radio
function plan(old){const want=old.slice();want.set(img.subarray(0,32*NCH));if(hasSet()){for(const[,R]of SETS)for(const r of R){if(r[1]===null)continue;const[a,l,n]=at(r),k=(1<<n)-1<<l;want[a]=old[a]&~k|img[a]&k}
  if(!blank(0x8080,BL))want.set(img.subarray(0x8080,0x81e0),0x8080);for(const a of[TXT,TXT+32])if(!blank(a,12))want.set(img.subarray(a,a+12),a)}
 const eq=(a,b)=>a.every((x,i)=>x===b[i]||i>=0x8000&&i<0x8040);	// the VFOs may move while it is written
 return eq(want,old)?[]:[{name:'Channels and settings',size:SIZE,write:(a,b)=>put(want,a,b),good:now=>eq(want,now)}]}
addRadio({id:'uv13pro',name:'Baofeng UV-13 Pro V2',short:'UV-13 Pro',nch:NCH,nameLen:12,ext:'.img',accept:'.img,.bin',setWord:'',modes:[['FM','FM']],tabs:{Settings:settings},
 startText:'For the V2 with the firmware it came with. Opens the .img files CHIRP saves for it as UV-17R Plus, 5RM or UV-17Pro. Files saved here open in CHIRP too.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A UV-13 Pro .img file starts at 33,664 bytes.',
 how:'Switch the radio on normally, set the volume low and push the plug all the way in. No keys to hold.',after:'If the radio doesn’t start again by itself, switch it off and on.',
 blank(){return new Uint8Array(SIZE).fill(255)},parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Busy lock',el('input',{type:'checkbox',checked:!!c.busy,onchange(e){c.busy=e.target.checked;up()}})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx;if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio doesn’t have that DCS code.');if(!can(c.rx))n.push('Outside what this radio can receive.');if(c.mode==='AM')n.push('From 108 to 136 MHz the radio receives AM by itself.'+(t?' This channel still has a transmit frequency: set Allow to Receive only.':''));
  if(c.mid)n.push('Medium power is known from this radio’s relatives. Check with a meter whether yours has it.');if(t&&!air(t)&&!(t>=13600000&&t<=17400000||t>=40000000&&t<=52000000))n.push('The label rates this radio for 136 to 174 and 400 to 520 MHz. Whether it transmits here isn’t known.');
  if(t>46755000&&t<46772500&&t%2500===1250)n.push('GMRS 8 to 14 allows half a watt and narrow only. The maker’s firmware doesn’t see to that, and Low is about 1 W.');return n},
 fit(c){if(!['FM','AM'].includes(c.mode))return c.mode+', which this radio can’t do';if(!can(c.rx))return'outside this radio’s range';if(c.mode==='AM'&&!air(c.rx))return'AM outside the air band, which this radio can’t do';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,12).trimEnd()}},
 picker:()=>({el:null,say:'Names are cut to 12 characters.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>rd(BLOCKS[i]),why:'Do this once, before you change anything.',say:'This reads channels, settings, DTMF codes and the start text. The calibration and the firmware aren’t in it.'},
 noFw:'There is no KITSUNE firmware for this radio, and nothing here installs one. It keeps the firmware it came with. Don’t install firmware made for a UV-5RM or another UV-13: the chips inside may be different, and no copy of the maker’s firmware is known to go back to.',
 help:[['Changing channels on a UV-13 Pro','Switch the radio on normally, then Read radio, edit, Write radio. The whole memory is sent each time, so don’t touch the cable until it is finished.','This is for the V2: hold 8 while switching on, and the screen says UV13SNRF. The program asks the radio for its name first and leaves any other alone.','The radio keeps its maker’s firmware, so the buttons and menus of MIKA and KITSUNE are not on it, and its buttons and FM stations can’t be changed here.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Baofeng UV-17R Plus.']],
});
})();
