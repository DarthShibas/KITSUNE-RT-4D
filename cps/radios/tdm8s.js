// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// TIDRADIO TD-M8S with the firmware of its maker: 22 channels of 16 bytes from address 0, settings at 0x2b0 and 0x2c0, and from 0x370 on
// the calibration, which is never written. Seen in a real radio's memory and in what its maker's program (T20 FRS) reads and writes.
// CHIRP opens it as a BF-888, whose channels begin at 0x10 and whose second group of settings is at 0x3c0: the calibration here.
(()=>{
'use strict';
const NCH=22,BL=8,SIZE=0x3e0,CEND=0x160,SET=0x2b0,o=i=>16*i;
const bcd=(d,a)=>{let v=0;for(let k=3;k>=0;k--){const x=d[a+k];if((x&15)>9||x>>4>9)return 0;v=v*100+(x>>4)*10+(x&15)}return v},wbcd=(a,v)=>{for(let k=0;k<4;k++){const x=v%100;img[a+k]=Math.floor(x/10)<<4|x%10;v=Math.floor(v/100)}};
const can=f=>f>=40000000&&f<=48000000;
// A tone is decimal digits, 1413 for 141.3 Hz; with 0x8000 a DCS code, with 0x4000 as well an inverted one
const dig=(v,n)=>{let r=0;for(let k=n-1;k>=0;k--){const x=v>>4*k&15;if(x>9)return-1;r=r*10+x}return r},und=v=>{let r=0;for(let k=0;k<4;k++){r|=v%10<<4*k;v=Math.floor(v/10)}return r};
const tin=v=>{if(v===65535||v===0)return'';if(v&0x8000){const x=v&0xfff;return/^[0-7]{3}$/.test(x.toString(16).padStart(3,'0'))?'D'+x.toString(16).padStart(3,'0')+(v&0x4000?'I':'N'):''}const x=dig(v,4);return x<0?'':(x/10).toFixed(1)};
const tout=s=>{const v=tenc(s||'');if(!v)return 65535;const k=v>>12,x=v&4095;return k===1?und(x):(k===3?0xc000:0x8000)|parseInt(x.toString(8),16)};
// The radio has no names. In the list a channel is called what it is on FRS, or by its frequency
function called(rx,tx){const d=rx-46255000,e=rx-46756250;if(d>=0&&d<=17500&&d%1250===0){const n=d/1250,c=n%2?(n+1)/2:15+n/2;return tx===rx+500000&&c>14?`GMRS ${c}R`:'FRS '+c}return e>=0&&e<=15000&&e%2500===0?'FRS '+(8+e/2500):mhz(rx)}
const hasCh=i=>bcd(img,o(i))>0;
// Byte 12: 16 left out of the scan, 8 High, 4 narrow, 1 no busy lock
function getCh(i){const a=o(i),rx=bcd(img,a),tx=bcd(img,a+4),f=img[a+12];
 return{name:called(rx,tx),rx,tx,perm:tx?0:1,mode:'FM',narrow:!!(f&4),rxt:tin(rd16(a+8)),txt:tin(rd16(a+10)),high:!!(f&8),mid:false,scan:!(f&16),busy:!(f&1)}}
function setCh(i,c){const a=o(i);if(!hasCh(i)){img.fill(255,a,a+16);img[a+12]=0}
 wbcd(a,c.rx);if(c.perm===1||!c.tx)img.fill(255,a+4,a+8);else wbcd(a+4,c.tx);
 for(const[at,t]of[[a+8,c.rxt],[a+10,c.txt]])if(tin(rd16(at))!==(t||''))wr16(at,tout(t));
 img[a+12]=img[a+12]&0xe2|(c.scan?0:16)|(c.high||c.mid?8:0)|(c.narrow?4:0)|(c.busy?0:1)}
const delCh=i=>wipe(o(i),16),dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+16)};
const swapCh=(a,b)=>{const t=img.slice(o(a),o(a)+16);img.copyWithin(o(a),o(b),o(b)+16);img.set(t,o(b))};
/* ---------- files ---------- */
const none=(d,a,n)=>d.subarray(a,a+n).every(x=>x===255);
// The settings where this radio has them. A BF-888 has nothing at 0x2c0, and answers the cable with the same name
const layout=d=>d[SET]<2&&d[SET+1]<2&&d[SET+2]<2&&d[SET+3]<2&&d[SET+4]<6&&d[0x2c0]<4&&d[0x2c1]<10&&d[0x2c2]<4&&d[0x2c3]<11;
const chans=d=>{let has=0,bad=0;for(let i=0;i<NCH;i++){if(none(d,o(i),4)||!(d[o(i)]|d[o(i)+1]|d[o(i)+2]|d[o(i)+3]))continue;can(bcd(d,o(i)))?has++:bad++}return bad?-1:has};
function parse(d){const ex=chirpNotes(d,SIZE);if(d.length!==SIZE&&!ex||d.length<SIZE)return null;const s=d.slice(0,SIZE);
 return chans(s)>0&&(layout(s)||none(s,CEND,SIZE-CEND))?{img:s,extra:ex}:null}
const build=m=>chirpFile(m,extra||{mem_extra:{},rclass:'H777Radio',vendor:'Baofeng',model:'BF-888',variant:'',chirp_version:'next-20261120'});
/* ---------- settings ---------- */
// heading, rows: name, address, choices (0: on or off), then the bit if it isn't the whole byte
const L=t=>t.map((x,i)=>[i,x]);
const SETS=[['Receiving',[['Squelch',0x2c1,L(['0 (open)',1,2,3,4,5,6,7,8,9])],['Scan',0x2b2,0]]],
 ['Transmitting',[['Time limit',0x2c3,L(['Off','30 s','1 min','1 min 30 s','2 min','2 min 30 s','3 min','3 min 30 s','4 min','4 min 30 s','5 min'])],['VOX',0x2b3,0],['VOX level',0x2b4,L([0,1,2,3,4,5])],['No VOX while receiving',0x2b5,0],['Doesn’t transmit when the battery is low',0x2b7,0],['Doesn’t transmit when the voltage is too high',0x2b6,0]]],
 ['Sounds',[['Startup beep',null],['Key beep',0x2c0,0,0],['Voice prompts',0x2b0,0],['Language',0x2b1,L(['English','Chinese'])]]],
 ['Radio',[['Battery saver',0x2c0,0,1],['Sounds an alarm it receives',0x2b8,0]]]];
const SIDE=0x2c2,KEYS=L(['Nothing','Monitor','Power: High or Low','Alarm']);
const at=r=>[r[1],r[3]??0,r[3]===undefined?8:1],gbit=([a,l,n],m=img)=>m[a]>>l&(1<<n)-1,pbit=([a,l,n],v)=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|v<<l&k};
const hasSet=()=>layout(img),missing=(m,h)=>page(m,el('h2',{textContent:h}),el('p',{textContent:'This file has no radio settings in it. Read the radio first.'}));
const pickOf=(v,c,to)=>sl(v,c.some(([k])=>k===v)?c:[[v,`as on the radio (${v})`],...c],to);
function ctl(r){if(r[1]===null)return noSound('No switch: its maker’s firmware has none. The voice says the channel when you switch it on');const w=at(r),v=gbit(w),to=x=>{pbit(w,+x);touch();draw()};
 return r[2]?pickOf(v,r[2],to):el('input',{type:'checkbox',checked:v===1,onchange(e){to(e.target.checked?1:0)}})}
function settings(m){if(!hasSet())return missing(m,'Settings');
 page(m,...SETS.flatMap(([h,R])=>[el('h2',{textContent:h}),el('fieldset',{},...R.flatMap(r=>field(r[0],ctl(r))))]),
  el('p',{className:'note',textContent:'These are all the settings its maker’s program has. Power, width, tones and busy lock belong to a channel.'}),
  el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))}
function buttons(m){if(!hasSet())return missing(m,'Buttons');
 page(m,el('h2',{textContent:'Buttons'}),keygrid([['Side key',SIDE,'Not known']],b=>pickOf(img[b],KEYS,v=>{img[b]=+v;touch();draw()})),
  el('p',{className:'note',textContent:'The radio keeps its maker’s firmware, so this is the only button that can be changed, and only to what is in the list. As on MIKA and KITSUNE radios it would be Power. The channel buttons + and − are fixed.'}))}
/* ---------- cable ---------- */
const HELLO=[...'PROGRAM'].map(c=>c.charCodeAt(0)),ACK=[6];
const LOST='No answer from the radio. Switch it off, push the plug all the way in, switch it on, wait until it has said its channel, and try again.';
let other='';const text=b=>String.fromCharCode(...b).replace(/[^ -~]+/g,' ').trim(),hex=b=>[...b].map(x=>x.toString(16).padStart(2,'0')).join(' ');
async function knock(){other='';await xf([2],0,1,true);await nap(100);if((await xf(HELLO,1,700,true))[0]!==6)return false;
 const id=await xf([2],8,1500,true);if(id.length<5)return false;if(!/P3107/.test(text(id))){other=`This radio calls itself “${text(id)||'?'}”, and not P3107 as the TD-M8S does. Its answer: ${hex(id)}`;return false}
 return(await xf(ACK,1,700))[0]===6}
const enter=async n=>{for(let t=0;t<n;t++){if(stop)throw new Err('');if(await knock())return true;if(other)throw new Err(other+'\n\nIt is left alone. Nothing was changed.');try{await xf([0x45],0,1)}catch(e){}await nap(500)}return false};
const open=p=>api('/open?baud=9600&port='+encodeURIComponent(p));
const bye=async()=>{try{await xf([0x45],0,1)}catch(e){}try{await api('/close')}catch(e){}};
async function rd(a){const h=[0x57,a>>8,a&255,BL];for(let t=0;t<4;t++){const r=await xf([0x52,a>>8,a&255,BL],BL+4,700,true);if(r.length===BL+4&&h.every((x,i)=>x===r[i])){if((await xf(ACK,1,500))[0]===6)return r.slice(4)}await nap(300);await enter(2)}
 throw new Err('The radio stopped answering. Switch it off and on, push the plug all the way in and try again.')}
// The BF-888 and others say P3107 too: whether the settings are where this radio has them tells them apart
async function mine(){const d=new Uint8Array(SIZE).fill(255);for(const a of[0x2b0,0x2c0])d.set(await rd(a),a);return layout(d)}
async function hello(p){await open(p);if(!await enter(8))throw new Err(LOST);if(!await mine())throw new Err('This radio answers like a TD-M8S, but its memory is laid out in another way. The Baofeng BF-888 and its relatives do that. It is left alone. Nothing was changed.')}
async function who(p){await open(p);try{if(!await enter(3))return null;const m=await mine();await bye();return m?{fw:''}:null}catch(e){if(other){await bye();return null}throw e}}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=BL){if(stop)throw new Err('');if(!(a&31))step(name,f0+(f1-f0)*a/SIZE);d.set(await rd(a),a)}
 if(!layout(d))throw new Err('What the radio sent doesn’t look like a TD-M8S’s memory, so it is left alone.');return d}
// The channels and the settings, block by block in order, as its maker's program does it. Nothing else: not the password, and never the calibration
const OUT=[...Array(CEND/BL).keys()].map(k=>k*BL).concat(0x2b0,0x2b8,0x2c0);
async function put(d,f0,f1){for(let k=0;k<OUT.length;k++){const a=OUT[k];if(!(k&3))step('Writing… Don’t touch the cable.',f0+(f1-f0)*k/OUT.length);const r=await xf([0x57,a>>8,a&255,BL,...d.slice(a,a+BL)],1,3000,true);
  if(r[0]!==6)throw new Err('The radio didn’t confirm a block, so only some of the channels are changed now. Switch it off and on and choose Write radio again. Backups… at the top has the copy from just before.')}
 step('Asking the radio again…',f1);await xf([0x45],0,1);await nap(1500);if(!await enter(10))throw new Err('Everything was sent, but the radio didn’t answer afterwards, so it couldn’t be checked. Switch it off and on, then choose Write radio once more: if all is well, it says that there is nothing to write.')}
// Channels and known settings come from the file; everything else stays as it is on the radio, and is compared as well afterwards
const KNOWN=[...SETS.flatMap(([,R])=>R).filter(r=>r[1]!==null).map(at),[SIDE,0,8]];
function plan(old){const want=old.slice();want.set(img.subarray(0,CEND));if(hasSet())for(const[a,l,n]of KNOWN){const k=(1<<n)-1<<l;want[a]=want[a]&~k|img[a]&k}
 const eq=b=>want.every((x,i)=>x===b[i]);return eq(old)?[]:[{name:'Channels and settings',size:OUT.length*BL,write:(a,b)=>put(want,a,b),good:eq}]}
addRadio({id:'tdm8s',name:'TIDRADIO TD-M8S',short:'TD-M8S',nch:NCH,nameLen:0,noMid:true,fresh:{rx:46256250,tx:46256250,narrow:true,high:true},ext:'.img',accept:'.img,.bin',setWord:'',modes:[['FM','FM']],tabs:{Settings:settings,Buttons:buttons},
 startText:'For the 22-channel TD-M8S with the firmware it came with. Opens the .img files CHIRP saves for it as Baofeng BF-888, and shows all 22 channels; CHIRP shows 16.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A TD-M8S .img file starts at 992 bytes. Files of a real BF-888 can’t be opened: its memory is laid out in another way.',
 how:'Switch the radio on normally, set the volume low and push the plug all the way in. No keys to hold.',after:'If the radio doesn’t say its channel again, switch it off and on.',
 blank(){return new Uint8Array(SIZE).fill(255)},parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[],names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Busy lock',el('input',{type:'checkbox',checked:!!c.busy,onchange(e){c.busy=e.target.checked;up()}})))]},
 notes(c){const n=[],t=c.perm===1?0:c.tx,f=/^FRS (\d+)$/.exec(called(c.rx,c.tx));if(!can(c.rx)||t&&!can(t))n.push('Its maker’s program allows 400 to 480 MHz only.');
  else if(!gmrs(c.rx)||t&&!gmrs(t))n.push('The radio is made and approved for FRS. How well it works on other frequencies isn’t known.');
  if(t&&t!==c.rx&&gmrs(t))n.push('Repeaters are GMRS: they need a GMRS license and a radio approved for GMRS, which this one isn’t.');
  if(f&&+f[1]>7&&+f[1]<15&&t&&c.high)n.push('FRS 8 to 14 allows half a watt only: set the power to Low.');if(f&&t&&!c.narrow)n.push('FRS is narrow: set the width to 12.5 kHz.');return n},
 fit(c){if(c.mode!=='FM')return c.mode+', which this radio can’t do';if(!can(c.rx)||c.perm!==1&&c.tx&&!can(c.tx))return'outside 400 to 480 MHz';return{...c,high:c.high||c.mid,mid:false}},
 picker:()=>({el:null,say:'This radio has no names, and High and Low only: Medium becomes High, 2 W.',done(){}}),
 problems:()=>[],askWrite:async()=>'all',who,hello,bye,readAll,plan,
 memory:{size:SIZE,unit:BL,read:i=>rd(i*BL),why:'Do this once, before you change anything. It holds the calibration, which is unique to your radio.',say:'This reads channels, settings and the calibration. The firmware isn’t in it.'},
 noFw:'There is no KITSUNE firmware for this radio, and nothing here installs one. No update mode is known: its maker’s program only reads and writes channels, settings and calibration. It keeps the firmware it came with.',
 help:[['Changing channels on a TD-M8S','Switch the radio on normally, then Read radio, edit, Write radio.','The radio has no screen and no names. The list calls a channel by its FRS number, or by its frequency.','It has two powers. High is up to 2 W. FRS 8 to 14 has to stay on Low, which keeps it within half a watt there, by the radio’s FCC approval.','The calibration is in the backup, but it is never written.'],
  ['At the radio','VOX: go to channel 5 and switch the radio off. Hold PTT and channel − while switching it on, until the voice says on or off.','Scan: the same on channel 16. These are the steps its maker gives; the switches on the Settings page do the same.'],
  ['CHIRP and this radio','Don’t change this radio’s settings in CHIRP. It has no entry of its own there, and as a BF-888 it is read wrongly: CHIRP’s channel 1 is channel 2 on the radio, channels 1 and 18 to 22 are missing, and beep, battery saver, squelch, side key and time limit are not settings but the radio’s calibration.','Its cable answers like a BF-888. The program looks at the memory to tell them apart. A Baofeng radio that uses the program “T20 FRS” is probably the same inside.'],['Files','.img files are CHIRP’s: open them here. Files saved here open in CHIRP as Baofeng BF-888, with the faults above.']],
});
})();
