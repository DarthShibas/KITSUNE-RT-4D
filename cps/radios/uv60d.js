// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// KSUN UV60D, the same radio as the Quansheng UV-K5: 200 channels in an 8 KB memory, in the order CHIRP's .img files have it.
// The cable commands are those of the radio's firmware (factory and the open ones that come from it).
(()=>{
'use strict';
const NCH=200,SIZE=0x2000,AT=0xd60,NM=0xf50,CAL=0x1e00,FMF=0xe40,FMN=0x1d00,FMF2=0x1cd0,FMN2=0x1c00,NFM=40,o=i=>16*i,nm=i=>NM+16*i;
const T=[670,693,719,744,770,797,825,854,885,915,948,974,1000,1035,1072,1109,1148,1188,1230,1273,1318,1365,1413,1462,1514,1567,1598,1622,1655,1679,1713,1738,1773,1799,1835,1862,1899,1928,1966,1995,2035,2065,2107,2181,2257,2291,2336,2418,2503,2541];
const D=['023','025','026','031','032','036','043','047','051','053','054','065','071','072','073','074','114','115','116','122','125','131','132','134','143','145','152','155','156','162','165','172','174','205','212','223','225','226','243','244','245','246','251','252','255','261','263','265','266','271','274','306','311','315','325','331','332','343','346','351','356','364','365','371','411','412','413','423','431','432','445','446','452','454','455','462','464','465','466','503','506','516','523','526','532','546','565','606','612','624','627','631','632','654','662','664','703','712','723','731','732','734','743','754'].map(x=>parseInt(x,8));
const MODES=['FM','AM','USB'],top=[10800000,13700000,17400000,35000000,40000000,47000000],band=f=>{const k=top.findIndex(t=>f<t);return k<0?6:k};
// KITSUNE on the radio leaves its mark behind the settings: then there is a third scan list, and everything outside the US amateur bands and GMRS
// only receives until bit 7 of the flags allows it. Older firmware ignores that bit
const kit=m=>[...'KITSUNE1'].every((c,k)=>m[0x1ff8+k]===c.charCodeAt(0)),NL=()=>kit(img)?3:2;
const free=f=>f>=14400000&&f<=14800000||f>=22200000&&f<=22500000||f>=42000000&&f<=45000000||f>=46255000&&f<=46272500||f>=46755000&&f<=46772500;
const hasCh=i=>(img[AT+i]&7)<7&&rd32(o(i))>=1800000&&rd32(o(i))<=130000000;
const tin=(k,v)=>k===1&&v<T.length?(T[v]/10).toFixed(1):(k===2||k===3)&&v<D.length?tdec((k===2?0x2000:0x3000)|D[v]):'';
const tout=s=>{const v=tenc(s||'');if(!v)return[0,0];const k=v>>12,x=v&4095,n=(k===1?T:D).indexOf(x);return n<0?null:[k,n]};
function getCh(i){const a=o(i),rx=rd32(a),off=rd32(a+4),dir=img[a+11]&15,p=img[a+12]>>2&3,no=dir===2&&off===rx,at=img[AT+i],lists=(at>>7&1)|(at>>5&2)|(kit(img)?at>>1&4:0),tx=no?0:dir===1?rx+off:dir===2?rx-off:rx;
 return{name:gname(nm(i),10),rx,tx,perm:no||kit(img)&&!free(tx)&&!(img[a+12]&128)?1:0,mode:MODES[img[a+11]>>4]||'FM',narrow:!!(img[a+12]&2),rxt:tin(img[a+10]&15,img[a+8]),txt:tin(img[a+10]>>4,img[a+9]),high:p===2,mid:p===1,lists,scan:lists>0}}
function setCh(i,c){const a=o(i),add=!hasCh(i);if(add){img.fill(0,a,a+16);img[a+14]=4;img[AT+i]=0;wr32(a,c.rx)}
 const was=getCh(i),tx=c.tx||c.rx,no=c.perm===1||!c.tx,d=tx-c.rx,m=MODES.indexOf(c.mode),r=tout(c.rxt)||[0,0],t=tout(c.txt)||[0,0];let l=c.lists===undefined?was.lists:c.lists;if(!c.scan)l=0;else if(!l)l=1;
 const keep=!add&&no&&was.perm===1&&was.rx===c.rx&&was.tx===c.tx;	// locked with its transmit frequency kept: it stays so
 wr32(a,c.rx);if(!keep){if(no||d)wr32(a+4,no?c.rx:Math.abs(d));else if((img[a+11]&15)===2&&rd32(a+4)===c.rx)wr32(a+4,0)}
 img[a+8]=r[1];img[a+9]=t[1];img[a+10]=t[0]<<4|r[0];img[a+11]=(m<0?img[a+11]>>4:m)<<4|(keep?img[a+11]&15:no?2:d>0?1:d<0?2:0);
 let f=img[a+12]&0xfd|(c.narrow?2:0);if(add||!!was.high!==!!c.high||!!was.mid!==!!c.mid)f=f&0x93|(c.high?8:c.mid?4:0);
 if(no)f&=0x7e;	// no reverse on a channel that must not transmit
 else if(add||was.perm===1||was.tx!==c.tx)f=f&0x7f|(free(tx)?0:128);
 img[a+12]=f;
 img[AT+i]=img[AT+i]&0x30|(NL()===3?0:img[AT+i]&8)|band(c.rx)|(l&1)<<7|(l&2)<<5|(NL()===3?(l&4)<<1:0);
 if(add||c.name!==gname(nm(i),10)){pname(nm(i),10,c.name||'',0);img.fill(0,nm(i)+10,nm(i)+16)}}
const delCh=i=>{wipe(o(i),16);wipe(nm(i),16);img[AT+i]=255};
const swp=(a,b,n)=>{const t=img.slice(a,a+n);img.copyWithin(a,b,b+n);img.set(t,b)};
const swapCh=(a,b)=>{swp(o(a),o(b),16);swp(nm(a),nm(b),16);swp(AT+a,AT+b,1)};
const dupCh=(i,j)=>{img.copyWithin(o(j),o(i),o(i)+16);img.copyWithin(nm(j),nm(i),nm(i)+16);img[AT+j]=img[AT+i]};
/* ---------- KITSUNE's settings ---------- */
// They are bits and bytes all over the memory, where the factory put them too, so a write changes these bits only: [address, lowest bit, bits].
// The buttons are KITSUNE v2's own, behind the last channel's name; 'K' at the end says that they are there, 'L' (v2.3) also that there is room for 40 FM stations
const KB=0x1be0,kit3=m=>kit(m)&&m[KB+15]===76,kit2=m=>kit(m)&&m[KB+15]===75||kit3(m);
const gbit=([a,l=0,n=8])=>img[a]>>l&(1<<n)-1,pbit=([a,l=0,n=8],v)=>{const k=(1<<n)-1<<l;img[a]=img[a]&~k|v<<l&k};
const each=(a,b,f)=>{const r=[];for(let i=a;i<=b;i++)r.push([i,f(i)]);return r},secs=t=>t<60?t+' s':t%60?`${Math.floor(t/60)} min ${t%60} s`:t/60+' min';
const LV=['Off','Sound','Screen','Both'],ZN=[[5,'All channels'],[1,'Zone 1'],[2,'Zone 2'],[3,'Zone 3'],[4,'Zones 1, 2 and 3'],[0,'Channels in no zone']];
const L=t=>t.map((x,i)=>[i,x]);
// heading, rows: name, number in the radio's menu, where, choices (0: on or off); or functions to read and set it
const EX=(l,n)=>[KB+14,l,n],EXB=l=>[()=>gbit(EX(l,1))?0:1,0,v=>pbit(EX(l,1),v?0:1)];	// v2.1's own three settings: 0 is the standard, so the two switches are kept the other way round
const SETS=()=>[['Receiving',[['Squelch',1,[0xe71],L(['0 (open)',1,2,3,4,5,6,7,8,9])],['Zone',15,()=>gbit([0xf18]),ZN,v=>{pbit([0xf18],v);pbit([0xe7f,4,3],v)}],
  ['Scan resumes',16,[0xe95],[[8,'After the signal'],[81,'After 5 seconds'],[0,'Never: stays on a signal']],0,i=>i<81?i/4+' s after the signal':'After '+secs((i-80)*5)],
  ['Dual watch',17,()=>(img[0xe7c]>0&&img[0xe7c]<3?1:0)|(img[0xe7a]>0&&img[0xe7a]<3?2:0),[[0,'Off'],[1,'On, answers where it was heard'],[3,'On, transmits on the main side'],[2,'Cross band: transmits on one side, receives on the other']],v=>{const t=(img[0xeab]===1?1:0)+1;img[0xe7c]=v&1?t:0;img[0xe7a]=v&2?t:0}],
  ['Weather alert',18,[0xe73],0],['Call channel',37,[0xe70],[...all(NCH,hasCh).map(i=>[i,`${i+1}  ${gname(nm(i),10)}`])]],['Receives 350 to 400 MHz','hidden',[0xf45],0]]],
 ['Transmitting',[['Time limit',21,[0xe72],[5,11,23,35,47,59].map(i=>[i,secs((i+1)*5)]),0,i=>secs((i+1)*5)],['VOX',22,()=>img[0xe75]===1?gbit([0xe76])+1:0,L(['Off',...[1,2,3,4,5,6,7,8,9,10].map(i=>i+' of 10')]),v=>{img[0xe75]=v?1:0;if(v)img[0xe76]=v-1}],['Microphone',23,[0xe77],L(['1 of 5','2 of 5','3 of 5','4 of 5','5 of 5'])],
  ['Quiet tail',20,[0xe7e,0,1],0],['Roger beep',24,[0xea9],L(['Off','Roger','MDC'])],['Automatic repeater shift (VFO, US bands)',10,...EXB(0)],['PTT',51,[0x1ff7,0,4],L(['Hold to talk','Press once to talk, once more to stop'])],['Time limit alert',49,[0x1ff6,4,4],L(LV)],['End of transmission alert',50,[0x1ff6,0,4],L(LV)],['Repeater tail','only here',[0xeaa],each(0,10,i=>i?i*100+' ms':'Off')],
  ['Transmits on','hidden',[0xf40],[[0,'US amateur bands and GMRS'],[1,'144 to 148 and 420 to 450 MHz'],[6,'Nothing: transmitter off']]]]],
 ['Screen and sound',[['Brightness',25,[0xe78,0,4],[2,4,6,8,10].map((v,i)=>[v,i+1+' of 5']),v=>{pbit([0xe78,0,4],v);if(gbit([0xe78,4,4])>=v)pbit([0xe78,4,4],v-1)},v=>v/2+' of 5'],['Light goes off after',26,[0xe7d],[[61,'Always on'],...[1,2,4,6,12,60].map(i=>[i,secs(i*5)]),[0,'Always off']],0,i=>secs(i*5)],['Standby screen',27,[0xe78,4,4],[[0,'Black'],[1,'Very dim'],[2,'Dim'],[4,'Less dim']],v=>{pbit([0xe78,4,4],v);if(gbit([0xe78,0,4])<=v)pbit([0xe78,0,4],+v+1)}],['Receive lamp',28,...EXB(4)],['Scan lamp: flashes while scanning',29,...EXB(5)],['Key beep',30,[0xe90,0,1],0],['Menu closes after',31,EX(1,3),[[3,'Never'],[4,'10 s'],[0,'20 s'],[1,'30 s'],[2,'1 min']]],['Battery saver',32,()=>img[0xe7b]>0&&img[0xe7b]<6?1:img[0xe7b]?255:0,0,v=>{img[0xe7b]=v?4:0}],['Channels show',33,[0xe79],L(['Frequency','Number','Name','Name and frequency'])],
  ['Contrast',40,[0x1ff5,0,4],each(1,15,String)],['Invert the screen',41,[0x1ff5,4,1],0],['Light comes on',42,[0xf47,6,2],[[0,'With the keys'],[1,'With the keys and on transmit'],[2,'With the keys and on receive'],[3,'With the keys, on transmit and receive']]],['Signal meter',43,[0x1ff5,6,1],L(['Small','Large'])],['Digits',44,[0x1ff5,7,1],L(['Small','Large'])],['Timer while receiving and transmitting',45,[0x1ff4,0,1],0],['Battery text',46,[0xf47,2,2],L(['None','Voltage','Percent'])],['Start picture',47,[0xe97],L(['Everything','Sound only','Text','Battery','Nothing'])],['Microphone level on the screen',48,[0xf47,4,1],0]]],
 ['Radio',[['Keys lock after',38,[0xe96],[[0,'Never'],...[1,2,4,20,40].map(i=>[i,secs(i*15)])],0,i=>secs(i*15)],['The lock covers',39,[0x1ff5,5,1],L(['The keys','The keys and PTT'])],['Switches itself off after',53,[0x1ff4,1,7],[[0,'Never'],[30,'30 min'],[60,'1 hour'],[120,'2 hours']],0,i=>i+' min'],['Narrow channels',54,[0xe7e,1,1],L(['Narrow','Narrower'])],['Battery','hidden',[0xeac],L(['1600 mAh','2200 mAh','3500 mAh'])],['DTMF heard while sending',52,[0xed0],0],['Delay before a DTMF code','only here',[0xed5],each(3,99,i=>i*10+' ms').filter(([i])=>i%10===0),0,i=>i*10+' ms']]]];
const TX=[[0xeb0,16],[0xec0,16]];
const BADR=[0xe91,0xe92,0xe93,0xe94,...each(0,14,i=>i).map(([i])=>KB+i)];
function mask(m){const M=new Map(),on=(a,l=0,n=8)=>M.set(a,(M.get(a)||0)|(1<<n)-1<<l);for(const[,L]of SETS())for(const r of L)if(Array.isArray(r[2]))on(...r[2]);
 for(const x of[[0xf18],[0xe7f,4,3],[0xe7a],[0xe7c],[0xe75],[0xe76],[0xe7b]])on(...x);for(const[a,n]of TX)for(let i=0;i<n;i++)on(a+i);if(m){on(0xe90,1,7);for(const a of BADR)on(a)}return M}
const page=(m,...k)=>{const t=$('.page')?.scrollTop||0;m.replaceChildren(el('div',{className:'page set'},el('div',{},...k)));$('.page').scrollTop=t};
const need=(m,t,v)=>page(m,el('h2',{textContent:t}),el('p',{textContent:`This page needs KITSUNE ${v} on the radio. Install it on the Firmware page, switch the radio on once, then choose Read radio.`}),el('p',{textContent:'The channels work with every firmware that keeps the factory’s memory layout.'}));
function ctl([,,w,O,set,name]){const fn=typeof w==='function',v=fn?w():gbit(w),to=x=>{set?set(+x):pbit(w,+x);touch();draw()};if(!O)return el('input',{type:'checkbox',checked:v===1||v===255&&w[0]!==0xe73,onchange(e){to(e.target.checked?1:0)}});
 return sl(v,O.some(([k])=>k===v)?O:[[v,name&&v!==255?name(v):v===255||v===3?'Standard':'as on the radio ('+v+')'],...O],to)}
const named=([t,n])=>typeof n==='number'?`${t}  (menu ${n})`:t;
const txt=(a,n,re,bad)=>inp(gname(a,n),v=>{v=re?v.toUpperCase().replace(/\s/g,''):plain(v);if(re&&re.test(v)){say(bad);return false}img.fill(0,a,a+n);pname(a,n,v,0);touch();draw()},{maxLength:n});
function settings(m){if(!kit(img))return need(m,'Settings','v2.1');
 page(m,...(kit2(img)?[]:[el('p',{className:'note',textContent:'The menu numbers are those of KITSUNE v2.4 and v2.5.'})]),...SETS().flatMap(([t,L])=>[el('h2',{textContent:t}),el('fieldset',{},...L.flatMap(r=>field(named(r),ctl(r))))]),
  el('h2',{textContent:'Text on the start picture'}),el('fieldset',{},...field('Line 1',txt(0xeb0,16)),...field('Line 2',txt(0xec0,16))),
  el('p',{className:'note',textContent:'What the buttons do is on the Buttons page. Power, bandwidth, tones, shift, mode and busy lock belong to a channel. From 36 on, the menu needs “More settings” (35) first. Settings without a number are not in the normal menu.'}),el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}))}
/* ---------- buttons ---------- */
const FNS=[[0,'Nothing'],[3,'Monitor'],[4,'Scan'],[14,'Spectrum'],[21,'Channel list'],[30,'Zones'],[28,'Put channel in zones'],[2,'Power'],[10,'Switch A/B'],[11,'Channels / VFO'],[27,'Band, or copy channel to VFO'],[22,'Copy frequency'],[23,'Find tone'],[24,'Weather'],[26,'Call channel'],[25,'Reverse'],[7,'FM broadcast'],[29,'DTMF code'],[5,'VOX'],[9,'Lock keys'],[1,'Flashlight'],[19,'Light always on'],[12,'Mode: FM, AM, USB'],[18,'Wide / narrow'],[15,'Dual watch'],[16,'One side only'],[17,'PTT: hold or press once']];
const MH=[0xe90,1,7],STD=[[[0xe91],2],[[0xe92],14],[[0xe93],24],[[0xe94],3],[MH,21],...[7,4,10,11,22,24,2,5,25,26,4,30,10,29].map((v,i)=>[[KB+i],v])];
const PRINT=['FM','Band','A/B','VFO/MR','FC','NOAA','H/M/L','VOX','R','Call'];
const BTNS=()=>[['Side key 1, upper',[0xe91],[0xe92]],['Side key 2, lower',[0xe93],[0xe94]],['M','Menu',MH],['EXIT',[KB+12],[KB+13]],['▲ ▼','Channel, frequency','Keeps going'],...[1,2,3,4,5,6,7,8,9,0].map(k=>[`${k}  ${PRINT[k]}`,'Digit',[KB+k]]),['*  Scan',[KB+10],[KB+11]],['F #','Channels / VFO','Lock keys']];
function buttons(m){if(!kit2(img))return need(m,'Buttons','v2.0');
 const pick=a=>typeof a==='string'?el('span',{className:'note',textContent:a}):sl(gbit(a),FNS,v=>{pbit(a,+v);touch()});
 const g=el('fieldset',{},...['Button','Short press','Hold down'].map(t=>el('b',{textContent:t})),...BTNS().flatMap(([n,p,h])=>[el('span',{textContent:n}),pick(p),pick(h)]));g.style.gridTemplateColumns='160px 1fr 1fr';
 const swap=(a,b)=>{const t=gbit(a);pbit(a,gbit(b));pbit(b,t)};
 page(m,el('h2',{textContent:'Buttons'}),g,el('p',{className:'note',textContent:STDKEYS+' EXIT and * only do this on the main screen: elsewhere EXIT goes back.'}),
  el('div',{className:'lnk'},btn('Swap side key 1 and 2',()=>{swap([0xe91],[0xe93]);swap([0xe92],[0xe94]);touch();draw()}),btn('Standard buttons',()=>{for(const[a,v]of STD)pbit(a,v);touch();draw()})),
  el('p',{className:'note',textContent:'Write radio sends this together with the channels and settings. On the radio it is in the menu under “More settings”, from 55 on.'}))}
/* ---------- zones ---------- */
const ranges=L=>{const r=[];for(const i of L){const l=r[r.length-1];l&&l[1]===i-1?l[1]=i:r.push([i,i])}return r.map(([a,b])=>a===b?a+1:`${a+1}-${b+1}`).join(', ')};
function zones(m){const n=NL(),k2=kit2(img);page(m,el('h2',{textContent:'Zones'}),
  el('p',{textContent:'A zone is a group of channels. Choose one on the radio, and ▲ ▼, the channel list and the scan stay inside it. Typing a channel number always works. A channel can be in several zones, or in none.'}),
  ...[0,1,2].slice(0,n).flatMap(z=>{const M=inList(z);return[el('h2',{textContent:`Zone ${z+1}  (${M.length})`}),el('fieldset',{},...field('Channels, such as 1-20, 35',inp(ranges(M),v=>{const S=new Set();for(const t of v.split(/[,;\s]+/).filter(Boolean)){const q=/^(\d+)(?:-(\d+))?$/.exec(t);if(!q||+q[1]<1||+(q[2]||q[1])>NCH){say('Write channel numbers like this: 1-20, 35');return false}for(let i=+q[1];i<=+(q[2]||q[1]);i++)S.add(i-1)}
    for(const i of all(NCH,hasCh)){const c=getCh(i),l=S.has(i)?c.lists|1<<z:c.lists&~(1<<z);if(l!==c.lists){c.lists=l;c.scan=l>0;setCh(i,c)}}touch();draw()})))]}),
  ...(k2?[el('h2',{textContent:'Chosen now'}),el('fieldset',{},...field('Zone  (menu 15)',ctl(SETS()[0][1][1])))]:[]),
  el('p',{className:'note',textContent:k2?'No channel needs a zone. On the radio, hold * for the list of zones: All channels is always there.':'Zones are the scan lists of this radio. With KITSUNE v2.0 they also keep ▲ ▼ and the channel list inside the zone.'}))}
const inList=l=>all(NCH,hasCh).filter(i=>getCh(i).lists>>l&1);
/* ---------- files ---------- */
const MAGIC=[0,255,...[...'chirp'].map(c=>c.charCodeAt(0)),0xee,...[...'img'].map(c=>c.charCodeAt(0)),0,1];
const looks=d=>{let ok=0,bad=0;for(let i=0;i<NCH;i++){const f=(d[16*i]|d[16*i+1]<<8|d[16*i+2]<<16|d[16*i+3]<<24)>>>0;if((d[AT+i]&7)>6||f===0xffffffff)continue;f>=1800000&&f<=130000000?ok++:bad++}return bad<=2};
function parse(d){if(d.length<SIZE||d.length>SIZE+4096)return null;const s=d.slice(0,SIZE);if(!looks(s))return null;let ex=null;
 for(let i=SIZE;i<=d.length-MAGIC.length;i++)if(MAGIC.every((m,k)=>d[i+k]===m)){try{ex=JSON.parse(atob(new TextDecoder().decode(d.slice(i+MAGIC.length))))}catch(e){}break}
 if(ex&&!/^UV-?K|UV60D/i.test(ex.model||''))return null;return{img:s,extra:ex}}
let ver='';
function build(m){const meta={mem_extra:{},...(ver?{uvk5_firmware:ver}:{}),rclass:/egz/i.test(ver)?'DynamicRadioAlias':'UVK5Radio',vendor:'Quansheng',model:'UV-K5',variant:/egz/i.test(ver)?'egzumer':'',chirp_version:'next-20261120',...(extra||{})};
 return[m,new Uint8Array(MAGIC),btoa(JSON.stringify(meta).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')))]}
/* ---------- cable ---------- */
const XO=[0x16,0x6c,0x14,0xe6,0x2e,0x91,0x0d,0x40,0x21,0x35,0xd5,0x40,0x13,0x03,0xe9,0x80],STAMP=[0x6a,0x39,0x57,0x64],le=v=>[v&255,v>>8&255];
const crc=b=>{let c=0;for(const x of b){c^=x<<8;for(let k=0;k<8;k++)c=(c&0x8000?c<<1^0x1021:c<<1)&65535}return c};
const pack=b=>{const p=[...b,...le(crc(b))].map((x,i)=>x^XO[i&15]);return[0xab,0xcd,...le(b.length),...p,0xdc,0xba]};
async function cmd(id,body,ms){const h=await xf(pack([...le(id),...le(body.length),...body]),4,ms,true);if(h.length<4||h[0]!==0xab||h[1]!==0xcd)return null;const n=h[2]|h[3]<<8;if(n>200)return null;const r=await xf([],n+4,ms);
 return r.length===n+4&&r[n+2]===0xdc&&r[n+3]===0xba?r.slice(0,n).map((x,i)=>x^XO[i&15]):null}
async function hello(p){await api('/open?baud=38400&port='+encodeURIComponent(p));for(let t=0;t<12;t++){if(stop)throw new Err('');const r=await cmd(0x514,STAMP,500);
  if(r&&r[0]===0x15&&r[1]===5){let v='';for(let i=4;i<20&&r[i];i++)v+=String.fromCharCode(r[i]);ver=v.replace(/[^ -~]/g,'');if(r[20])throw new Err('This radio’s memory is locked with a password, so it can’t be read. Nothing was changed.');return}}
 throw new Err('No answer from the radio. Switch it on normally, set the volume low and check that the plug is pushed all the way in: it needs a firm push.')}
const bye=async()=>{try{await xf(pack([0xdd,5,0,0]),0,1,true);await new Promise(f=>setTimeout(f,200))}catch(e){}try{await api('/close')}catch(e){}};
async function rd(a,n){for(let t=0;t<4;t++){const r=await cmd(0x51b,[...le(a),n,0,...STAMP],1500);if(r&&r.length===n+8&&r[0]===0x1c&&r[1]===5&&(r[4]|r[5]<<8)===a&&r[6]===n)return r.slice(8);await cmd(0x514,STAMP,500)}throw new Err('The radio stopped answering. Push the plug all the way in, switch the radio off and on and try again.')}
async function wr(a,d){if(a+d.length>CAL&&!(a===0x1ff0&&d.length===8)||d.length&7||a&7)throw new Err('That part of the memory is never written.');for(let t=0;t<4;t++){const r=await cmd(0x51d,[...le(a),d.length,1,...STAMP,...d],2500);if(r&&r[0]===0x1e&&r[1]===5&&(r[4]|r[5]<<8)===a)return;await cmd(0x514,STAMP,500)}throw new Err('The radio didn’t confirm a block. Choose Write radio again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=128){if(stop)throw new Err('');step(name,f0+(f1-f0)*a/SIZE);d.set(await rd(a,128),a)}if(!looks(d))throw new Err('What the radio sent doesn’t look like a UV60D’s memory, so it is left alone.');return d}
// Channels, zones, names and, with KITSUNE on both sides, its settings. The locks, the VFOs and the calibration stay as they are on the radio
const PARTS=[['Channels',0,16*NCH],['Zones',AT,NCH],['Names',NM,16*NCH],['FM stations',FMF,40],['FM station names',FMN,200],['FM stations 21 to 40',FMF2,40],['FM station names 21 to 40',FMN2,200]];
function plan(old){if(!kit(old)&&kit(img))for(let i=0;i<NCH;i++)if(hasCh(i))img[AT+i]&=0xf7;	// the third scan list is KITSUNE's
 return PARTS.filter(p=>p[1]===FMF2||p[1]===FMN2?kit3(old)&&kit3(img):p[1]!==FMN||kit(old)).map(([name,at,n])=>{const want=img.slice(at,at+n),L=[];for(let k=0;k<n;k+=8)if(want.subarray(k,k+8).some((x,i)=>x!==old[at+k+i])){const e=L[L.length-1];e&&e[1]===k&&k+8-e[0]<=64?e[1]=k+8:L.push([k,k+8])}
 return{name,size:n,L,write:async(a,b)=>{for(let k=0;k<L.length;k++){step('Writing…',a+(b-a)*k/L.length);await wr(at+L[k][0],want.subarray(L[k][0],L[k][1]))}},good:now=>want.every((x,i)=>x===now[at+i])}}).filter(t=>t.L.length).concat(setPlan(old))}
function setPlan(old){if(!kit(old)||!kit(img))return[];const M=mask(kit2(old)&&kit2(img)),want=old.slice(),same=m=>[...M].every(([a,k])=>!((m[a]^want[a])&k));for(const[a,k]of M)want[a]=old[a]&~k|img[a]&k;
 const B=[...new Set([...M.keys()].map(a=>a&~7))].sort((a,b)=>a-b).filter(b=>want.subarray(b,b+8).some((x,i)=>x!==old[b+i]));
 return B.length?[{name:'Settings and buttons',size:8*B.length,write:async(a,b)=>{for(let k=0;k<B.length;k++){step('Writing…',a+(b-a)*k/B.length);await wr(B[k],want.subarray(B[k],B[k]+8))}},good:same}]:[]}
const fmradio=m=>fmpage(m,{n:kit3(img)?NFM:20,fa:i=>i<20?FMF+2*i:FMF2+2*i-40,na:i=>i<20?FMN+10*i:FMN2+10*i-200,nl:10,pad:0,ok:()=>true,first(){},note:NORDS+(kit3(img)?'':' KITSUNE v2.3 has room for 40 stations.')});
/* ---------- firmware ---------- */
const KEYS='4722c0525d574894b16060db6fe34c7cd84ad68b30ec25e04cd9007fbfe35405e93a976bb06e0cfbb11ae2c9c15647e9baf142b6675f0f96f7c93c841b26e14e3b6f66e6a06ab0bfc6a5703aba189e271a535b71b1941e18f2d6810222fd5a2891dbba5d64c6fe86839c501c730311d6af30f42c77b27dbb3f29285722d6928b'.match(/../g).map(x=>parseInt(x,16));
// The files for this radio are scrambled, with the version at 0x2000 and a checksum. A plain image works as well
function body(d){const n=d.length;if(n>0x2012&&crc(d.subarray(0,n-2))===(d[n-2]|d[n-1]<<8)){const f=d.slice(0,n-2).map((x,i)=>x^KEYS[i&127]),r=new Uint8Array(n-18);r.set(f.subarray(0,0x2000));r.set(f.subarray(0x2010),0x2000);return r}return d}
function check(d){const f=body(d);if(f.length>0xf000)return`Firmware for the UV60D has 61,440 bytes at most; this file has ${f.length.toLocaleString()}.`;
 const s=word(f,0),r=word(f,4);return f.length<0x2000||s<0x20000000||s>0x20004000||r<0x80||r>=f.length||!(r&1)?'This isn’t firmware for the UV60D (Quansheng UV-K5), or the file is damaged. Firmware for the newer UV-K1 and UV-K5 V3 doesn’t fit this radio.':''}
let rest=[];
async function get(id,ms){for(const end=Date.now()+ms;Date.now()<end;){if(stop)throw new Err('');
  for(let i;(i=rest.indexOf(0xab))>=0;){rest=rest.slice(i);if(rest.length<4)break;const n=rest[2]|rest[3]<<8;if(rest[1]!==0xcd||n>200){rest=rest.slice(1);continue}if(rest.length<n+8)break;const p=rest.slice(4,n+4).map((x,k)=>x^XO[k&15]),ok=rest[n+6]===0xdc&&rest[n+7]===0xba;rest=rest.slice(ok?n+8:1);if(ok&&p[0]===id&&p[1]===5)return p}
  rest=rest.concat([...await xf([],12,60)])}return null}
async function write(d){const f=body(d),n=Math.ceil(f.length/256);step('Looking for the radio in its update mode…',0);rest=[];
 const h=await get(0x18,20000);if(!h)throw new Err('No radio in its update mode. Switch it off, hold PTT and switch it on: the lamp at the top lights and the screen stays dark. Check that the plug is pushed all the way in. Nothing was changed.');
 const v=String.fromCharCode(...h.slice(20,36)).split('\0')[0];if(!/^[2-5]\./.test(v))throw new Err(`This radio’s loader has version ${v||'unknown'}. That is a newer kind of radio with another processor, and this firmware doesn’t fit it. Nothing was changed.`);
 $('#db').replaceChildren();	// no way to stop from here on
 for(let k=0;k<3;k++){await xf(pack([0x30,5,16,0,...[...'*KITSUNE'].map(c=>c.charCodeAt(0)),0,0,0,0,0,0,0,0]),0,1);if(await get(0x18,700))break}
 for(let k=0;k<n;k++){const b=new Uint8Array(256);b.set(f.subarray(k*256,k*256+256));step(`Writing ${k+1} of ${n}…`,.03+.96*k/n);let ok=false;
  for(let t=0;t<5&&!ok;t++){await xf(pack([0x19,5,12,1,0x8a,0x8d,0x9f,0x1d,k,0,n,0,1,0,0,0,...b]),0,1);const r=await get(0x1a,2000);ok=!!r&&r[8]===k&&r[9]===0&&!r[10]}
  if(!ok)throw new Err('The radio didn’t confirm a block. It waits in its update mode, which is never overwritten: switch it off, hold PTT, switch it on and choose Install again.')}
 step('Finished',1)}
addRadio({id:'uv60d',name:'KSUN UV60D',short:'UV60D',nch:NCH,nameLen:10,ext:'.img',accept:'.img,.bin',setWord:'Zones',modes:MODES.map(m=>[m,m]),tabs:{Zones:zones,'FM memory':fmradio,Settings:settings,Buttons:buttons},
 startText:'The same radio as the Quansheng UV-K5. Opens the .img files CHIRP saves for it. Files saved here are CHIRP .img files.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A UV60D .img file starts at 8,192 bytes.',
 how:'Switch the radio on normally. No keys to hold. Push the plug in firmly.',after:'The radio restarts by itself.',
 blank(){return new Uint8Array(SIZE).fill(255)},parse,build,summary:()=>`${all(NCH,hasCh).length} channels${ver?', firmware '+ver:''}.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[0,1,2].slice(0,NL()).map(l=>({name:'Zone '+(l+1),m:inList(l)})).filter(z=>z.m.length),names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('div',{className:'ticks'},el('span',{textContent:'Zones'}),...[0,1,2].slice(0,NL()).map(l=>el('label',{},el('input',{type:'checkbox',checked:!!(c.lists>>l&1),onchange(e){c.lists=c.lists&~(1<<l)|(e.target.checked?1<<l:0);c.scan=c.lists>0;up()}}),'Zone '+(l+1))))]},
 notes(c){const n=[];if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio has the standard tones only.');if(c.mode!=='FM')n.push(c.mode+' is receive only.');else if(c.perm!==1&&c.tx>=10800000&&c.tx<13700000)n.push('The radio never transmits in the air band.');return n},
 fit(c){if(!MODES.includes(c.mode))return c.mode+', which this radio can’t do';if(c.rx<1800000||c.rx>130000000||c.rx>62000000&&c.rx<84000000)return'outside this radio’s range';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,10).trimEnd()}},
 picker(){const e=sl('',[['','No zone'],...[0,1,2].slice(0,NL()).map(l=>[l+'','Zone '+(l+1)])],()=>{});return{el:e,say:'Names are cut to 10 characters. Put them on:',done(put){for(const i of put){img[AT+i]=img[AT+i]&(NL()===3?0x37:0x3f)|(e.value===''?0:[128,64,8][+e.value])}}}},
 problems:()=>[],askWrite:async()=>'all',hello,bye,readAll,plan,
 memory:{size:SIZE,unit:128,read:i=>rd(i*128,128),say:'This reads the radio’s whole 8 KB memory: channels, settings and the calibration, which is unique to your radio. It takes a few seconds. The firmware isn’t in it: this radio can’t be asked for that.'},
 fw:{name:'KITSUNE v2.5',file:'KITSUNE_v2.5_UV60D.bin',baud:38400,check,write,enter:'Switch the radio off. Hold PTT and switch it on: the lamp at the top lights and the screen stays dark. That is the update mode, and PTT can be let go.',
  about:['New in v2.5: the start picture is the Shiba Inu of all MIKA and KITSUNE radios. Everything else is the same as in v2.4.','Since v2.4: the lamp flashes green while this program reads the radio, and red while it writes. It also flashes while the radio scans; menu 29 switches that off, and the numbers after it are one higher now.','Since v2.3: the buttons and settings of all MIKA and KITSUNE radios, the same on each. The first start sets them once, so buttons and settings you had changed go back to the standard; the squelch, your channels and stations stay. # changes between channels and VFO without a second key, EXIT switches between A and B, and there is room for 40 FM stations.','Since v2.2: the three powers of all MIKA and KITSUNE radios, and no others. Low is 1 W, Medium about half of High, High what the factory calibrated. Channels on User or one of the finer low powers are on Low now. GMRS channels 8 to 14 always transmit narrow with half a watt at most.','Since v2.1: the menu has the order, the names and the plain values of the other radios, 34 items instead of 83, with the rest behind “More settings”. RX and TX tones are one item each. Changes to a channel in the menu are kept. New: automatic repeater shift, receive lamp, menu time out. A frequency stays as it was typed. The compander, the DTMF up and down codes, PTT ID and the DTMF decoder are gone.','Since v2.0: it works like the other radios. Each key held down does what is printed on it, * scans, EXIT changes between channels and VFO, holding M opens the channel list, holding * the spectrum. A scan ends where it is. Zones keep the keys, the channel list and the scan inside a group of channels, with All channels always there.','Every button and every setting can be changed in this program. The first start sets the standard buttons and All channels; the other settings and your channels stay.','Since v1.3: FM radio with 20 named stations and the keys of all MIKA and KITSUNE radios, and a spectrum that stands still.','KITSUNE v2.2 for the UV60D is made from the open firmware of DualTachyon, OneOfEleven, egzumer and F4HWN. It uses the channels, the names, the settings and the calibration that are on the radio.','It has menus in plain words, a spectrum of whole bands where Up and Down go from signal to signal (hold *), a list of channels (hold M), weather stations (hold 5), FM radio (hold 0), three zones, three power levels, timers for receiving and transmitting.','Everything outside the US amateur bands and GMRS receives only until you allow it, with “TX lock” in the radio’s menu or in this program. The air band and the weather stations never transmit.'],
  warn:'Have you made the backup? Only its FM radio has been tried on a real radio so far.',done:'The radio starts KITSUNE by itself. If it doesn’t, switch it off and on. You see a Shiba Inu and your channels. Try receiving first, then a short transmission on low power.',
  back:'The radio can’t be asked for the firmware that is on it now, so the way back is a file: egzumer’s is on github.com/egzumer/uv-k5-firmware-custom under Releases. Choose “Install another .bin” and take it. An interrupted update can always be repeated, because the radio’s update mode is never overwritten.'},
 help:[['Changing channels on a UV60D','Switch the radio on normally, then Read radio, edit, Write radio. Only what changed is written: channels, names, zones, FM stations and, with KITSUNE on the radio, settings and buttons. The locks and the calibration are never written.','Works with KITSUNE, the factory firmware and open firmware that keeps the factory’s memory layout, such as egzumer’s.'],['Keys on KITSUNE v2.3','Held down: 0 FM broadcast, 1 scan, 2 switch A/B, 3 channels or VFO, 4 copies a frequency nearby, 5 weather, 6 power, 7 VOX, 8 swaps transmit and receive frequency, 9 call channel, F # locks the keys, * zones, EXIT DTMF code, M channel list.','Pressed: side key 1 power (held spectrum), side key 2 weather (held monitor), F # channels or VFO, * scans and ends the scan, EXIT goes back, and on the main screen between A and B. The Buttons page changes all of them.','While it scans: Up and Down go on in that direction, EXIT ends it on the station that is heard, or on the channel it is at. 0 to 3 choose the zone, 0 is All channels.','In the spectrum: Up and Down go to the next signal, 2 and 5 change the band, 6 and 9 set how strong a signal has to be, 3 changes between FM and AM, 7 goes on looking, MENU takes the frequency along, EXIT leaves.','In FM broadcast: * looks for the next station, # changes between the list and tuning, MENU saves the station or takes it out, EXIT or holding 0 leaves.'],['Update mode','Switch the radio off, hold PTT and switch it on. The lamp lights and the screen stays dark.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Quansheng UV-K5.']],
});
})();
