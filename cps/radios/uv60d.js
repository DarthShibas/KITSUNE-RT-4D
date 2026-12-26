// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// KSUN UV60D, the same radio as the Quansheng UV-K5: 200 channels in an 8 KB memory, in the order CHIRP's .img files have it.
// The cable commands are those of the radio's firmware (factory and the open ones that come from it).
(()=>{
'use strict';
const NCH=200,SIZE=0x2000,AT=0xd60,NM=0xf50,CAL=0x1e00,FMF=0xe40,FMN=0x1d00,NFM=20,o=i=>16*i,nm=i=>NM+16*i;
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
async function wr(a,d){if(a+d.length>CAL||d.length&7||a&7)throw new Err('That part of the memory is never written.');for(let t=0;t<4;t++){const r=await cmd(0x51d,[...le(a),d.length,1,...STAMP,...d],2500);if(r&&r[0]===0x1e&&r[1]===5&&(r[4]|r[5]<<8)===a)return;await cmd(0x514,STAMP,500)}throw new Err('The radio didn’t confirm a block. Choose Write radio again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(SIZE);for(let a=0;a<SIZE;a+=128){if(stop)throw new Err('');step(name,f0+(f1-f0)*a/SIZE);d.set(await rd(a,128),a)}if(!looks(d))throw new Err('What the radio sent doesn’t look like a UV60D’s memory, so it is left alone.');return d}
// Only the channels, their scan lists and their names. Settings, locks and the calibration stay as they are on the radio
const PARTS=[['Channels',0,16*NCH],['Scan lists',AT,NCH],['Names',NM,16*NCH],['FM stations',FMF,2*NFM],['FM station names',FMN,10*NFM]];
function plan(old){if(!kit(old)&&kit(img))for(let i=0;i<NCH;i++)if(hasCh(i))img[AT+i]&=0xf7;	// the third scan list is KITSUNE's
 return PARTS.filter(p=>p[1]!==FMN||kit(old)).map(([name,at,n])=>{const want=img.slice(at,at+n),L=[];for(let k=0;k<n;k+=8)if(want.subarray(k,k+8).some((x,i)=>x!==old[at+k+i])){const e=L[L.length-1];e&&e[1]===k&&k+8-e[0]<=64?e[1]=k+8:L.push([k,k+8])}
 return{name,size:n,L,write:async(a,b)=>{for(let k=0;k<L.length;k++){step('Writing…',a+(b-a)*k/L.length);await wr(at+L[k][0],want.subarray(L[k][0],L[k][1]))}},good:now=>want.every((x,i)=>x===now[at+i])}}).filter(t=>t.L.length)}
const fmradio=m=>fmpage(m,{n:NFM,fa:i=>FMF+2*i,na:i=>FMN+10*i,nl:10,pad:0,ok:()=>true,first(){},open:'F (the # key), then 0 for FM.',note:'EXIT switches FM off. The names need KITSUNE v1.3.'});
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
addRadio({id:'uv60d',name:'KSUN UV60D',short:'UV60D',nch:NCH,nameLen:10,ext:'.img',accept:'.img,.bin',setWord:'Scan lists',power3:true,modes:MODES.map(m=>[m,m]),tabs:{'FM memory':fmradio},
 startText:'The same radio as the Quansheng UV-K5. Opens the .img files CHIRP saves for it. Files saved here are CHIRP .img files.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'A UV60D .img file starts at 8,192 bytes.',
 how:'Switch the radio on normally. No keys to hold. Push the plug in firmly.',after:'The radio restarts by itself.',
 blank(){return new Uint8Array(SIZE).fill(255)},parse,build,summary:()=>`${all(NCH,hasCh).length} channels${ver?', firmware '+ver:''}.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh,sets:()=>[0,1,2].slice(0,NL()).map(l=>({name:'Scan list '+(l+1),m:inList(l)})).filter(z=>z.m.length),names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Power',sl(c.high?2:c.mid?1:0,[[2,'High'],[1,'Mid'],[0,'Low']],v=>{c.high=+v===2;c.mid=+v===1;up()}))),el('div',{className:'ticks'},el('span',{textContent:'Scan lists'}),...[0,1,2].slice(0,NL()).map(l=>el('label',{},el('input',{type:'checkbox',checked:!!(c.lists>>l&1),onchange(e){c.lists=c.lists&~(1<<l)|(e.target.checked?1<<l:0);c.scan=c.lists>0;up()}}),'List '+(l+1))))]},
 notes(c){const n=[];if(tout(c.rxt)===null||tout(c.txt)===null)n.push('This radio has the standard tones only.');if(c.mode!=='FM')n.push(c.mode+' is receive only.');else if(c.perm!==1&&c.tx>=10800000&&c.tx<13700000)n.push('The radio never transmits in the air band.');return n},
 fit(c){if(!MODES.includes(c.mode))return c.mode+', which this radio can’t do';if(c.rx<1800000||c.rx>130000000||c.rx>62000000&&c.rx<84000000)return'outside this radio’s range';if(tout(c.rxt)===null||tout(c.txt)===null)return'a tone this radio doesn’t have';return{...c,name:plain(c.name).slice(0,10).trimEnd()}},
 picker(){const e=sl('',[['','No scan list'],...[0,1,2].slice(0,NL()).map(l=>[l+'','Scan list '+(l+1)])],()=>{});return{el:e,say:'Names are cut to 10 characters. Put them on:',done(put){for(const i of put){img[AT+i]=img[AT+i]&(NL()===3?0x37:0x3f)|(e.value===''?0:[128,64,8][+e.value])}}}},
 problems:()=>[],askWrite:async()=>'all',hello,bye,readAll,plan,
 memory:{size:SIZE,unit:128,read:i=>rd(i*128,128),say:'This reads the radio’s whole 8 KB memory: channels, settings and the calibration, which is unique to your radio. It takes a few seconds. The firmware isn’t in it: this radio can’t be asked for that.'},
 fw:{name:'KITSUNE v1.3',file:'KITSUNE_v1.3_UV60D.bin',baud:38400,check,write,enter:'Switch the radio off. Hold PTT and switch it on: the lamp at the top lights and the screen stays dark. That is the update mode, and PTT can be let go.',
  about:['New in v1.3: FM radio has 20 stations with names and the keys of all MIKA and KITSUNE radios: * looks for the next station, # shows the list, MENU saves or removes. The spectrum waits for the signal meter, so bars and line stand still. EXIT ends a scan on the station you hear, or on the channel it is at.','Since v1.2: the 70 cm band of the spectrum is 420 to 480 MHz.','Since v1.1: the 30 GMRS channels transmit from the VFO too.','KITSUNE v1.3 for the UV60D is made from the open firmware of DualTachyon, OneOfEleven, egzumer and F4HWN. It uses the channels, the names, the settings and the calibration that are on the radio.','New: menus in plain words, a spectrum of whole bands where Up and Down go from signal to signal (F then 5), a list of all channels (hold 0), weather stations (F then 7), FM radio (F then 0), three scan lists, five low power steps, a menu time-out, timers for receiving and transmitting.','Everything outside the US amateur bands and GMRS receives only until you allow it, with “TX lock” in the radio’s menu or in this program. The air band and the weather stations never transmit.'],
  warn:'Have you made the backup? This version has run in an emulator only, not on a real radio yet.',done:'The radio starts KITSUNE by itself. If it doesn’t, switch it off and on. You see a fox and your channels. Try receiving first, then a short transmission on low power.',
  back:'The radio can’t be asked for the firmware that is on it now, so the way back is a file: egzumer’s is on github.com/egzumer/uv-k5-firmware-custom under Releases. Choose “Install another .bin” and take it. An interrupted update can always be repeated, because the radio’s update mode is never overwritten.'},
 help:[['Changing channels on a UV60D','Switch the radio on normally, then Read radio, edit, Write radio. Only what changed is written: channels with their names and scan lists, and FM stations. The settings, the locks and the calibration are never written.','Works with KITSUNE, the factory firmware and open firmware that keeps the factory’s memory layout, such as egzumer’s.'],['Keys on KITSUNE','F is the # key. F 0 FM radio, F 1 copies a channel to the VFO, F 2 other side, F 3 VFO or channel, F 4 finds a frequency nearby, F 5 spectrum, F 6 power, F 7 weather, F 8 light always on, F 9 light back to normal. F and * finds a tone. F and Up or Down changes the squelch. Hold * to scan; EXIT stops on the station you hear, or on the channel it is at.','Held down without F: 0 is the channel list, where a digit jumps ahead (1 to channel 20, 5 to 100), 5 puts the channel into scan lists, 7 is VOX, 8 swaps transmit and receive frequency, 9 is the call channel.','In the spectrum: Up and Down go to the next signal, 2 and 5 change the band, 6 and 9 set how strong a signal has to be, 3 changes between FM and AM, 7 goes on looking, MENU takes the frequency along, EXIT leaves.'],['Update mode','Switch the radio off, hold PTT and switch it on. The lamp lights and the screen stays dark.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP as Quansheng UV-K5.']],
});
})();
