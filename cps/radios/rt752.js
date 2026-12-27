// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The KITSUNE Project
// Radtel RT-752: one list of 999 channels. In a file, 1 to 500 are where CHIRP's .img files have the factory's two lists of 250, then
// comes the factory's settings block; the rest is in the note CHIRP keeps at the end. On the radio, MIKA has its own list since v0.6.
// Before that, and with Radtel's firmware, there are the two lists and 12 more channels in the free room behind them.
// The cable commands are those of the radio's own loader. It answers whatever firmware is on the radio.
(()=>{
'use strict';
const NCH=999,OLD=500,WAS=512,SET=OLD*32,BASE=SET+1024,SIZE=BASE+(NCH-OLD)*32,OSIZE=BASE+384,
 ZN=SIZE,ZLEN=128,NZ=10,LIST=0x3e0000,LZ=0x3e8000,ZMARK=[...'MIKA999'].map(c=>c.charCodeAt(0)),CAL=0x42200,o=i=>i<OLD?32*i:BASE+32*(i-OLD);
const RND=Uint8Array.from([74,197,46,33,235,180,136,68,242,176,65,123,230,191,249,246,60,6,0,25,106,66,177,214,141,57,97,92,121,122,69,152,229,24,190,204,139,232,168,216,87,49,3,58,20,226,47,81,170,48,244,174,96,79,107,112,219,59,193,224,201,252,73,223,240,50,76,169,7,253,86,160,212,245,39,215,140,185,210,89,255,211,238,239,195,99,218,42,162,108,243,254,158,119,217,13,126,213,70,64,93,144,45,28,115,179,171,11,132,34,157,198,189,30,250,222,35,178,113,206,175,128,109,67,147,84,150,116,146,129,88,26,29,135,165,145,16,104,225,61,110,208,54,102,125,94,103,205,183,71,237,127,40,18,44,251,143,14,220,120,130,91,105,36,164,228,137,149,247,200,78,31,156,19,155,10,77,63,118,227,142,98,43,184,100,38,209,32,75,172,196,231,95,236,173,117,2,138,241,23,90,234,56,148,233,5,55,188,154,186,167,37,192,52,62,203,187,80,207,133,114,194,17,131,166,161,134,221,15,22,159,248,182,153,82,163,111,9,27,8,181,12,21,199,41,202,124,51,53,151,4,101,72,1,83,85]),CODE=Uint8Array.from([201,33,244,0,175,145,218,31,254,38,247,11,161,238,195,172,187,25,43,188,2,28,144,57,226,208,139,196,67,245,118,155,86,96,98,237,189,62,164,49,235,147,82,242,253,79,138,248,250,255,246,74,22,16,41,215,122,80,225,150,100,71,113,107,136,83,167,159,202,40,210,148,185,227,177,146,63,19,124,72,36,46,94,102,51,209,130,112,92,123,99,157,73,13,132,228,6,212,87,216,45,64,90,23,233,121,240,169,125,197,55,149,192,120,252,104,85,224,231,56,115,126,58,171,184,30,219,135,229,134,52,29,15,84,78,220,108,61,47,44,205,178,129,27,50,165,217,204,199,59,101,116,183,223,213,211,8,179,81,203,7,97,133,156,142,221,42,4,14,251,174,158,32,109,75,162,193,68,106,140,110,243,181,190,198,93,153,131,34,60,141,151,170,236,152,103,143,105,168,137,173,95,3,5,206,222,91,24,35,37,26,154,166,77,182,65,114,241,20,191,17,54,48,88,89,207,12,111,186,239,180,128,18,200,119,39,9,70,214,249,21,69,127,163,160,176,117,53,66,76,232,1,194,230,10,234]),SEQ=Uint8Array.from([3,251,20,202,167,203,96,160,156,236,254,11,226,93,168,132,53,220,232,77,218,240,52,103,207,17,210,143,21,131,125,7,172,1,188,208,80,209,9,235,69,54,166,18,139,100,81,138,222,39,144,84,130,247,221,110,119,23,122,149,189,137,37,76,101,215,248,28,177,241,237,61,79,92,51,174,249,213,134,45,57,158,42,65,133,116,32,98,223,224,102,206,88,185,82,201,33,161,34,90,60,150,83,195,115,197,178,63,136,173,180,227,87,62,216,120,151,246,30,234,113,105,56,89,78,108,121,242,231,142,86,187,94,162,129,127,64,199,46,26,179,190,164,196,22,5,75,41,71,111,59,191,194,186,211,31,163,91,171,67,244,12,175,243,38,145,212,66,198,107,192,123,15,200,170,4,245,74,141,157,230,182,214,152,124,72,228,16,19,36,183,219,112,176,252,14,27,109,184,148,233,0,68,159,147,140,204,225,25,85,70,155,97,154,238,55,99,146,6,126,135,165,205,153,117,58,24,73,95,128,253,118,250,104,255,40,193,35,13,229,106,217,43,181,2,29,50,10,47,239,48,169,114,44,8,49]);
const bcd=a=>{let v=0;for(let i=3;i>=0;i--){const b=img[a+i];if(b>(i===3?0xd9:0x99)||(b&15)>9)return 0;v=v*100+(b>>4)*10+(b&15)}return v};
const wbcd=(a,v)=>{for(let i=0;i<4;i++){const d=i<3?v%100:v;v=Math.floor(v/100);img[a+i]=Math.floor(d/10)<<4|d%10}};
const mine=a=>(img[a+19]&0xf0)===0xa0;
const hasCh=i=>img[o(i)]!==255&&(i<OLD||mine(o(i)))&&bcd(o(i))>=1800000;
const tin=v=>v===0xffff||!v?'':v<=2541?(v/10).toFixed(1):'D'+(v&511).toString(8).padStart(3,'0')+(v&0x8000?'I':'N');
const tout=s=>{const v=tenc(s);if(!v)return 0xffff;const k=v>>12,x=v&4095;return k===1?x:(k===2?0x2800:0xa800)|x&511};
const wx=f=>f>=16237500&&f<=16257500,can=f=>(f>=13600000&&f<17400000||f>=22200000&&f<=22500000||f>=40000000&&f<48000000)&&!wx(f),tunes=f=>f>=1800000&&f<=66000000||f>=84000000&&f<=130000000;
const air=f=>f>=10800000&&f<13700000;
function getCh(i){const a=o(i),x=img[a+19],own=(x&0xf0)===0xa0,tx=bcd(a+4),rx=bcd(a),am=own?x>>1&3:0,p=img[a+13]&0x60;
 return{name:gname(a+20,12),rx,tx,perm:own&&x&1||!can(tx)?1:0,mode:am===2||!am&&air(rx)?'AM':'FM',narrow:!(img[a+13]&16),rxt:tin(rd16(a+8)),txt:tin(rd16(a+10)),high:!!(p&0x20),mid:p===0x40,scan:!!(img[a+14]&8),zone:own&&img[a+17]<=NZ?img[a+17]:0}}
function setCh(i,c){const a=o(i);if(!hasCh(i)){img.fill(0,a,a+20);img[a+12]=0x80}
 wbcd(a,c.rx);wbcd(a+4,c.tx||c.rx);wr16(a+8,tout(c.rxt));wr16(a+10,tout(c.txt));
 img[a+13]=img[a+13]&0x8f|(c.high?0x20:c.mid?0x40:0)|(c.narrow?0:16);img[a+14]=img[a+14]&0xf7|(c.scan?8:0);
 const auto=air(c.rx)?'AM':'FM';img[a+17]=c.zone>0&&c.zone<=NZ?c.zone:0;img[a+19]=0xa0|(c.perm===1||!c.tx?1:0)|(c.mode===auto?0:c.mode==='AM'?4:2);pname(a+20,12,c.name||'',32)}
const delCh=i=>img.fill(255,o(i),o(i)+32);
const own=i=>{const a=o(i);if(i>=OLD&&img[a]!==255&&!mine(a))img[a+19]=0xa0};	// up there a channel needs MIKA's mark
const swapCh=(a,b)=>{const t=img.slice(o(a),o(a)+32);img.copyWithin(o(a),o(b),o(b)+32);img.set(t,o(b));own(a);own(b)};
const strange=d=>{for(let i=0;i<12;i++){const e=d.subarray(BASE+32*i,BASE+32*i+32);if((e[19]&0xf0)!==0xa0&&!e.every(x=>x===255)&&!e.every(x=>x===0))return true}return false};	// something of the factory's is there
/* ---------- zones ---------- */
const isNew=d=>ZMARK.every((x,i)=>d[ZN+i]===x)&&d[ZN+7]===0,mark9=d=>{if(!isNew(d)){d.fill(0,ZN,ZN+ZLEN);d.set(ZMARK,ZN)}return d};
const zname=z=>gname(ZN+8+12*(z-1),12)||'Zone '+z,inZ=z=>all(NCH,i=>hasCh(i)&&getCh(i).zone===z);
const ranges=L=>{const r=[];for(const i of L){const l=r[r.length-1];l&&l[1]===i-1?l[1]=i:r.push([i,i])}return r.map(([a,b])=>a===b?a+1:`${a+1}-${b+1}`).join(', ')};
function zones(m){const top=$('.page')?.scrollTop||0;mark9(img);
 m.replaceChildren(el('div',{className:'page set'},el('div',{},el('h2',{textContent:'Zones'}),
  el('p',{textContent:'A zone is a group of channels, such as Local, Travel or Air. Choose a zone on the radio, and the round pad, the knob, the channel list and the scan stay inside it. Typing a channel number always works. A channel can be in one zone.'}),
  ...[...Array(NZ).keys()].map(k=>k+1).flatMap(z=>{const L=inZ(z);return[el('h2',{textContent:`${z}  ${zname(z)}  (${L.length})`}),el('fieldset',{},...field('Name',inp(gname(ZN+8+12*(z-1),12),v=>{pname(ZN+8+12*(z-1),12,v,0);touch();draw()},{maxLength:12,placeholder:'Zone '+z})),
   ...field('Channels, such as 1-20, 35',inp(ranges(L),v=>{const S=new Set();for(const t of v.split(/[,;\s]+/).filter(Boolean)){const q=/^(\d+)(?:-(\d+))?$/.exec(t);if(!q||+q[1]<1||+(q[2]||q[1])>NCH){say('Write channel numbers like this: 1-20, 35');return false}for(let i=+q[1];i<=+(q[2]||q[1]);i++)S.add(i-1)}
    for(const i of all(NCH,hasCh)){const c=getCh(i);if(S.has(i)!==(c.zone===z)&&(S.has(i)||c.zone===z)){c.zone=S.has(i)?z:0;setCh(i,c)}}touch();draw()})))]}),
  el('p',{className:'note',textContent:'No channel needs a zone. On the radio, hold the right yellow key for the list of zones: All channels is always at the top.'}))));$('.page').scrollTop=top}
/* ---------- MIKA's settings ---------- */
// Kept in two copies that MIKA writes in turn, with a checksum. In the image: the newer one, behind the channels.
// v0.2 and v0.3 have 104 bytes; since v0.4 what the buttons do comes before the checksum, since v0.5 also the FM broadcast presets
const MS=SIZE+ZLEN,REV=41,MLEN=152,FMA=MS+MLEN,NFM=40,FLEN=12*NFM,IMG=FMA+FLEN,MADR=0x3f0000,MAG3=0x4d4b3736,MAG4=0x4d4b3738,MAG=0x4d4b3739,DT=84,BT=102,NB=20,FMP=128;
const send=d=>word(d,0)===MAG?148:word(d,0)===MAG4?120:word(d,0)===MAG3?102:0;	// where the checksum is
const msum=d=>{let c=0x5aa5;for(let i=0,n=send(d);i<n;i++)c=((c<<1|c>>15)&0xffff)+d[i]&0xffff;return c},seal=d=>{const c=msum(d),n=send(d);d[n]=c&255;d[n+1]=c>>8};
const mok=d=>d.length===MLEN&&send(d)>0&&msum(d)===(d[send(d)]|d[send(d)+1]<<8),mseq=d=>d[4]|d[5]<<8;
const newest=(a,b)=>mok(a)&&mok(b)?((mseq(b)-mseq(a)&0xffff)-1<0x7fff&&mseq(a)!==mseq(b)?b:a):mok(a)?a:mok(b)?b:new Uint8Array(MLEN).fill(255);
const hasSet=()=>img.length===IMG&&send(ms(img))>0,hasBtn=()=>hasSet()&&rd32(MS)===MAG,has6=()=>hasBtn()&&img[MS+REV]>0,has8=()=>hasBtn()&&img[MS+REV]>1,has14=()=>hasBtn()&&img[MS+REV]>2,has15=()=>hasBtn()&&img[MS+REV]>3,has19=()=>hasBtn()&&img[MS+REV]>4,has20=()=>hasBtn()&&img[MS+REV]>5,has22=()=>hasBtn()&&img[MS+REV]>6;
const ms=d=>d.slice(MS,FMA);
const EX=BT+NB-6,LIMEX=[5,4,1,3];	// v1.4 keeps three of these behind the buttons, v2.0 the fourth: 1, the lamp stays dark while scanning; 2, since v2.2, no startup beep
const LIMITS=[9,9,1,11,6,1,6,1,18,18,1,1,4,1,1,4,3,1,1,4,1,1,10,2,1,1];	// as in the firmware
const KEYS=['Nothing','Monitor','Scan','Spectrum','PTT on side B','Power','Switch A/B','Next theme','Night Red','Channel list','Copy frequency','Last heard','Weather','Reverse: listen on input','DTMF code','Lock keys','Channels / VFO','Key list','Squelch','Zones','FM broadcast','Recordings','VOX','Record on/off'];
const five=[1,2,3,4,5].map(k=>k+' of 5'),V=(n,i,o,m)=>[n,i,o,m];
// heading, rows: name, place in the settings, choices (0: on or off), number in the radio's menu
const SETS=()=>[['Receiving',[V('Squelch',0,['0 (open)',1,2,3,4,5,6,7,8,9].map(String),1),V('Frequency step',1,['2.5','5','6.25','8.33','10','12.5','25','50','100','1000'].map(x=>x+' kHz'),2),...(has6()?[V('Zone',22,['All channels',...[...Array(NZ).keys()].map(z=>zname(z+1))],15),V('Scan resumes',23,['After the signal','After 5 seconds','Never: stays on a signal'],16)]:[]),V('Dual watch',2,0,17),V('Weather alert',18,0,18),...(has14()?[V('Record the calls received',EX+2,0,40)]:[])]],
 ['Transmitting',[V('Time limit',6,['Off','30 s','1 min','2 min','3 min','4 min','5 min'],21),...(has14()?[V('VOX',EX,['Off','1 (loud voice)','2','3','4','5 (quiet voice)'],38),V('VOX ends after',EX+1,['1 s','0.5 s','1.5 s','2 s','3 s'],39)]:[]),V('Microphone',12,five,22),V('Busy lock',7,0,19),V('Quiet tail',11,0,20),V('Roger beep',13,0,23),...(has6()?[V('Automatic repeater shift (VFO, US bands)',25,0,9)]:[])]],
 ['Sounds',[has22()?['Startup beep',EX+3,0,29.5,1,2]:['Startup beep','Goes with the key beep. MIKA v2.2 has a switch of its own for it'],V('Key beep',5,0,29),['Voice prompts','Always off: MIKA has none on this radio']]],
 ['Screen',[V('Color theme',3,THEMES,24),V('Brightness',15,five,25),V('Light goes off after',4,['Always on','5 s','10 s','20 s','30 s','60 s','Always off'],26),V('Standby screen',16,['Black','Very dim','Dim','Less dim'],27),V('Receive lamp',17,0,28),...(has20()?[['Scan lamp: flashes while scanning',EX+3,0,28.5,1,1]]:[]),...(has6()?[V('Vibrate when a signal comes',24,0,30)]:[]),V('Menu closes after',19,['Never','10 s','20 s','30 s','60 s'],31),V('Battery saver',14,0,32),V('Channels show',10,['Name','Number only'],33)]]];
function settings(m){const P=(...k)=>m.replaceChildren(el('div',{className:'page set'},el('div',{},...k)));
 if(!hasSet())return P(el('h2',{textContent:'Settings'}),el('p',{textContent:'There are no MIKA settings in what is open. They are there after MIKA v0.3 has been installed and has started once: then choose Read radio.'}),el('p',{textContent:'The settings of Radtel’s own firmware can’t be edited here. The channels work with both.'}));
 const top=$('.page')?.scrollTop||0,at=i=>MS+6+i;
 const mnu=n=>n===28.5?29:n===29.5?31:n+(n>28&&has20())+(n>29&&has22());	// v2.0 and v2.2 have one more line each in their menu
 const ctl=([,i,O,,no,bit])=>typeof i==='string'?noSound(i):bit?el('input',{type:'checkbox',checked:!(img[at(i)]&bit),onchange(e){img[at(i)]=e.target.checked?img[at(i)]&~bit:img[at(i)]|bit;touch()}}):O?sl(img[at(i)],O.map((t,k)=>[k,t]),v=>{img[at(i)]=+v;touch()}):el('input',{type:'checkbox',checked:!img[at(i)]===!!no,onchange(e){img[at(i)]=e.target.checked===!no?1:0;touch()}});
 P(el('p',{className:'note',textContent:'What the buttons do is on the Buttons page.'}),...SETS().flatMap(([t,L])=>[el('h2',{textContent:t}),el('fieldset',{},...L.flatMap(x=>field(x[3]?`${x[0]}  (menu ${mnu(x[3])})`:x[0],ctl(x))))]),
  el('h2',{textContent:'DTMF'}),el('fieldset',{},...field('Code  (hold EXIT to send)',inp(gname(MS+DT,16),v=>{v=v.toUpperCase().replace(/\s/g,'');if(/[^0-9A-D*#]/.test(v)){say('DTMF has 0 to 9, A to D, * and #.');return false}pname(MS+DT,16,v,0);img[MS+DT+16]=0;touch();draw()},{maxLength:16}))),
  ...(has8()&&!has15()?[el('h2',{textContent:'FM broadcast presets'}),el('fieldset',{},...Array.from({length:10},(_,i)=>field('Preset '+(i+1)+'  (MHz)',inp(rd16(MS+FMP+2*i)?(rd16(MS+FMP+2*i)/10).toFixed(1):'',v=>{const f=Math.round(parseFloat(v.replace(',','.'))*10);if(v.trim()&&!(f>=875&&f<=1080)){say('FM broadcast is 87.5 to 108 MHz.');return false}wr16(MS+FMP+2*i,v.trim()?f:0);touch();draw()},{maxLength:6}))).flat())]:[]),
  el('p',{className:'note',textContent:'Power, bandwidth, tones, shift, mode and “in scan” belong to a channel: they are on the Channels page.'}),
  el('p',{className:'note',textContent:'Write radio sends the settings together with the channels.'}));$('.page').scrollTop=top}
const KDEF=[20,2,6,16,10,12,5,22,13,11,3,1,13,19,14,20,2,6,16,9],SK=MS+14,B=i=>MS+BT+i;
const can1=k=>(k<19||has6())&&(k<20||has8())&&(k<21||has14());	// this firmware has it
// button, where its press and its hold are kept; text: fixed. From the top of the radio down
const BTNS=()=>[['Side key 1, upper',SK,B(10)],['Side key 2, lower',SK+1,B(11)],['MENU  (top left —)','Menu','Key list'],['EXIT  (top right – –)','Back, switch A/B',B(14)],['Yellow left  ⊏',B(19),B(15)],['Yellow right  ⊐',B(17),B(13)],...[1,2,3,4,5,6,7,8,9,0].map(k=>[String(k),'Digit',B(k)]),['*',B(16),'Lock keys'],['#',B(18),B(12)]];
function buttons(m){const P=(...k)=>m.replaceChildren(el('div',{className:'page set'},el('div',{},...k)));
 if(!hasBtn())return P(el('h2',{textContent:'Buttons'}),el('p',{textContent:hasSet()?'Changing the buttons needs MIKA v0.5 on the radio. Install it on the Firmware page, let the radio start once, then choose Read radio.':'There are no MIKA settings in what is open. They are there after MIKA has been installed and has started once: then choose Read radio.'}));
 const top=$('.page')?.scrollTop||0,ch=()=>{touch();draw()},swap=(a,b)=>{const t=img[a];img[a]=img[b];img[b]=t};
 const pick=a=>typeof a==='string'?el('span',{className:'note',textContent:a}):sl(img[a],KEYS.map((t,k)=>[k,t]).filter(([k])=>can1(k)&&(k!==4||a===SK||a===SK+1)),v=>{img[a]=+v;touch()});
 const g=el('fieldset',{},...['Button','Short press','Hold down'].map(t=>el('b',{textContent:t})),...BTNS().flatMap(([n,p,h])=>[el('span',{textContent:n}),pick(p),pick(h)]));g.style.gridTemplateColumns='160px 1fr 1fr';
 const dir=(t,i,O)=>field(t,sl(img[MS+6+i],O.map((x,k)=>[k,x]),v=>{img[MS+6+i]=+v;touch()}));
 P(el('h2',{textContent:'Buttons'}),g,el('p',{className:'note',textContent:STDKEYS}),el('p',{className:'note',textContent:'“PTT on side B” works on a short press only: that side key then transmits while you hold it, and its “Hold down” is not used.'}),
  el('h2',{textContent:'If something is the wrong way round'}),el('div',{className:'lnk'},btn('Swap side key 1 and 2',()=>{swap(SK,SK+1);swap(B(10),B(11));ch()}),btn('Swap press and hold on the side keys',()=>{if([SK,SK+1].some(a=>img[a]===4))return say('PTT on side B can’t be on “Hold down”. Choose something else for it first.');swap(SK,B(10));swap(SK+1,B(11));ch()}),btn('Standard buttons',()=>{img[SK]=5;img[SK+1]=12;KDEF.forEach((v,i)=>img[B(i)]=can1(v)?v:0);img[MS+26]=img[MS+27]=0;ch()})),
  el('h2',{textContent:'Direction'}),el('fieldset',{},...dir('Round pad',20,['Normal','Swapped']),...dir('Knob',21,['Normal','Reversed'])),
  el('p',{className:'note',textContent:'Write radio sends this together with the channels and settings. On the radio itself it is in the menu, from '+(34+has20()+has22())+' on.'}));$('.page').scrollTop=top}
/* ---------- files ---------- */
const MAGIC=[0,255,...[...'chirp'].map(c=>c.charCodeAt(0)),0xee,...[...'img'].map(c=>c.charCodeAt(0)),0,1];
const looks=d=>{let ok=0,bad=0;for(let i=0;i<OLD;i++){const a=32*i;if(d[a]===255)continue;let g=true;for(let k=0;k<8;k++)if(d[a+k]>0x99||(d[a+k]&15)>9)g=false;g?ok++:bad++}return bad<=2};
const parts=(d,b)=>{const n=new Uint8Array(IMG).fill(255),nw=ZMARK.every((x,i)=>d[b+LZ+i]===x);n.set(d.subarray(b+0x4000,b+0x4400),SET);
 if(nw){n.set(d.subarray(b+LIST,b+LIST+16000));n.set(d.subarray(b+LIST+16000,b+LIST+32*NCH),BASE);n.set(d.subarray(b+LZ,b+LZ+ZLEN),ZN);n.set(d.subarray(b+LZ+ZLEN,b+LZ+ZLEN+FLEN),FMA)}
 else{n.set(d.subarray(b+0x8000,b+0x9f40));n.set(d.subarray(b+0xa000,b+0xbf40),8000);n.set(d.subarray(b+0x9f40,b+0xa000),BASE);n.set(d.subarray(b+0xbf40,b+0xc000),BASE+192)}
 if(d.length>b+MADR+0x1000)n.set(newest(d.subarray(b+MADR,b+MADR+MLEN),d.subarray(b+MADR+0x1000,b+MADR+0x1000+MLEN)),MS);return n};
const b64=a=>{let t='';for(const x of a)t+=String.fromCharCode(x);return btoa(t)},un64=t=>Uint8Array.from(atob(t||''),c=>c.charCodeAt(0));
function parse(d){if(d.length===0x440000){const s=parts(d,0x40000);return looks(s)?{img:mark9(s)}:null}
 if(d.length<BASE||d.length>BASE+65536)return null;const s=new Uint8Array(IMG).fill(255);s.set(d.subarray(0,BASE));if(!looks(s))return null;let ex=null;
 for(let i=BASE;i<=d.length-MAGIC.length;i++)if(MAGIC.every((m,k)=>d[i+k]===m)){try{ex=JSON.parse(atob(new TextDecoder().decode(d.slice(i+MAGIC.length))))}catch(e){}break}
 if(ex&&ex.model&&!/752|M10/.test(ex.model)||!ex&&d.length===0x8380)return null;	// another radio's file, such as the UV-13 Pro's
 if(ex&&ex.model==='RT-752'){try{const x=un64(ex.mika_501_999||ex.mika_501_512);if(x.length<=SIZE-BASE&&x.length%32===0)s.set(x,BASE);
   const y=un64(ex.mika_settings),f=new Uint8Array(MLEN).fill(255);if(y.length&&y.length<=MLEN){f.set(y);if(mok(f))s.set(f,MS)}
   const z=un64(ex.mika_zones);if(z.length===ZLEN)s.set(z,ZN);const q=un64(ex.mika_fm);if(q.length===FLEN||q.length===360)s.set(q,FMA)}catch(e){}for(const k of['mika_501_999','mika_501_512','mika_settings','mika_zones','mika_fm'])delete ex[k]}else ex=null;
 mark9(s);
 return{img:s,extra:ex}}
function build(m){const meta={mem_extra:{},...(extra||{}),rclass:'rt752',vendor:'RADTEL',model:'RT-752',variant:'',chirp_version:'next-20250221'};
 let e=NCH-OLD;while(e&&m.subarray(BASE+32*e-32,BASE+32*e).every(v=>v===255))e--;if(e)meta.mika_501_999=b64(m.subarray(BASE,BASE+32*e));
 const y=ms(m);if(y.length===MLEN&&send(y)){seal(y);meta.mika_settings=b64(y)}
 if(isNew(m)&&m.subarray(ZN+8,ZN+ZLEN).some(v=>v))meta.mika_zones=b64(m.subarray(ZN,ZN+ZLEN));
 if(m.subarray(FMA,IMG).some(v=>v!==255))meta.mika_fm=b64(m.subarray(FMA,IMG));
 return[m.slice(0,BASE),new Uint8Array(MAGIC),btoa(JSON.stringify(meta).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')))]}
/* ---------- cable ---------- */
const hex=s=>s.match(/../g).map(x=>parseInt(x,16)),be=(v,n)=>[...Array(n)].map((_,i)=>v>>>8*(n-1-i)&255),nap=t=>new Promise(f=>setTimeout(f,t));
const chk=b=>be(b.reduce((s,x)=>s+x,0x5aa5),4);
async function pkt(b,n,ms){let r=1+Math.floor(Math.random()*254);const c=[r];for(const x of b){c.push(RND[r]+x&255);r=r+1&255}
 const a=await xf(c,n+1,ms,true);if(a.length<2)return[];r=a[0];const q=[];for(let i=1;i<a.length;i++){q.push(a[i]-RND[r]&255);r=r+1&255}return q}
const is=(a,h)=>hex(h).every((x,i)=>a[i]===x),HELLO=hex('5a335796acbb');
const NO='No answer from the radio. Switch it on normally and check that the plug is pushed all the way in. If that doesn’t help: switch it off, hold PTT and both side keys, and switch it on.';
async function link(){for(let t=0;t<40;t++){if(stop)throw new Err('');const a=await pkt(HELLO,6,250);if(is(a,'5a337569cabb')){await nap(700);/* it restarts into its loader now */for(let k=0;k<40;k++){const b=await pkt(HELLO,6,250);if(is(b,'5a337569cabb')){for(let z=0;z<3;z++)await pkt(HELLO,6,150);return}}}}throw new Err(NO)}
async function hello(p){await api('/open?port='+encodeURIComponent(p));await link()}
const bye=async()=>{try{await pkt(hex('5a1322432557'),6,300)}catch(e){}try{await api('/close')}catch(e){}};
async function rd(a,n){const h=[...be(a,4),...be(n,2)];for(let t=0;t<5;t++){const r=await pkt([...hex('5a46998a6ba7'),...h,...chk(h)],n+17,1500);
  if(r.length===n+17&&is(r,'5a6499a8b67a')&&h.every((x,i)=>r[6+i]===x)&&chk(r.slice(6,n+13)).every((x,i)=>r[n+13+i]===x)){const k=CODE[r[12+n]];return Uint8Array.from(r.slice(12,12+n),(x,i)=>CODE[x-RND[i&255]+k&255])}
  await pkt(HELLO,6,200)}throw new Err('The radio stopped answering. Switch it off and on and try again.')}
async function wr(a,d){if(a>=CAL&&a<CAL+0x200||a+d.length>CAL&&a<CAL)throw new Err('The calibration is never written.');const n=d.length,k=1+Math.floor(Math.random()*254),h=[...be(a,4),...be(n,2)],b=[...h,...Array.from(d,(x,i)=>SEQ[x]+RND[i&255]-CODE[k]&255),k],c=chk(b);
 for(let t=0;t<5;t++){const r=await pkt([...hex('5a4588795296'),...b,...c],10,2500);if(is(r,'5a5488972569'))return;await pkt(HELLO,6,200)}throw new Err('The radio didn’t confirm a block. Leave the cable in and choose the same thing again.')}
async function readAll(name,f0,f1){const d=new Uint8Array(LZ+ZLEN+FLEN),z=await rd(0x40000+LZ,ZLEN+FLEN),nw=ZMARK.every((x,i)=>z[i]===x),L=[[0x4000,1024]];d.set(z,LZ);
 if(nw)for(let a=0;a<32*NCH;a+=1024)L.push([LIST+a,Math.min(1024,32*NCH-a)]);
 else{for(const b of[0x8000,0xa000])for(let a=0;a<0x1f40;a+=1024)L.push([b+a,Math.min(1024,0x1f40-a)]);L.push([0x9f40,192],[0xbf40,192])}
 let k=0;for(const[a,n]of L){if(stop)throw new Err('');step(name,f0+(f1-f0)*k++/L.length);d.set(await rd(0x40000+a,n),a)}const s=parts(d,0);if(!looks(s))throw new Err('What the radio sent doesn’t look like an RT-752’s memory, so it is left alone.');
 s.set(newest(await rd(0x40000+MADR,MLEN),await rd(0x41000+MADR,MLEN)),MS);return s}
const eq=(a,b)=>a.every((x,i)=>x===b[i]);
// Which radio is it, and does it run the firmware of this page? The last KB of the program has its checksum
async function who(p){await api('/open?port='+encodeURIComponent(p));let u=false;for(let t=0;t<6&&!u;t++)u=is(await pkt(HELLO,6,250),'5a337569cabb');if(!u)return null;await link();let fw='';
 try{const d=new Uint8Array(await(await api('/firmware?f='+encodeURIComponent(R752().fw.file))).arrayBuffer());if(eq(d.subarray(FW-1024),await rd(0x1fc00,1024)))fw=R752().fw.name}catch(e){}await bye();return{fw}}
const R752=()=>RADIOS.find(r=>r.id==='rt752');
// Always a whole list with the room behind it, from the start: the loader may erase in blocks of 4 KB
// Only the menu, the zone, the buttons and the DTMF code: which channel the radio is on, and its VFOs, stay as they are on the radio
function setPlan(old){const o=ms(old);if(!hasSet()||!mok(o))return[];const w=o.slice(),mine=ms(img),full=send(o)===148,L=[[DT,DT+18]];
 const six=o[REV]>0,rev=o[REV]<200?o[REV]:0,top=rev>2?23:18+rev;
 if(full&&hasBtn()){L.push([6,28],[BT,BT+NB]);if(six&&has6())L.push([28,32]);if(o[REV]>1&&has8())L.push([FMP,FMP+20]);if(rev>2&&has14())L.push([BT+NB,BT+NB+(rev>5&&has20()?4:3)])}else L.push([6,26]);	// older ones have other buttons and fewer choices for the side keys
 for(const[a,b]of L)for(let i=a;i<b;i++){let v=mine[i];if(i===BT+NB+3&&(rev<7||!has22()))v=v&1|o[i]&2;const max=i<32?(i===14||i===15)?full?top:14:LIMITS[i-6]:i>=BT&&i<BT+NB?top:i>=BT+NB&&i<BT+NB+4?LIMEX[i-BT-NB]:255;if(v<=max)w[i]=v}
 const same=d=>L.every(([a,b])=>eq(w.subarray(a,b),d.subarray(a,b)));if(same(o))return[];
 let q=mseq(o);return[{name:'Settings and buttons',size:1024,write:async()=>{q=q+1&0xffff;w[4]=q&255;w[5]=q>>8;seal(w);const b=new Uint8Array(1024).fill(255);b.set(w.subarray(0,send(w)+2));await wr(0x40000+MADR+(q&1)*0x1000,b)},good:now=>same(ms(now))}]}
const sector=(m,q)=>{const w=new Uint8Array(4096).fill(255);for(let i=0;i<128&&q*128+i<NCH;i++){const a=o(q*128+i);w.set(m.subarray(a,a+32),32*i)}return w};
const put=(at,w,a,b)=>(async()=>{for(let i=0;i<w.length;i+=1024){step('Writing…',a+(b-a)*i/w.length);await wr(0x40000+at+i,w.subarray(i,i+1024))}})();
function plan(old){if(isNew(old)){const zn=new Uint8Array(1024).fill(255);zn.set((isNew(img)?img:old).subarray(ZN,ZN+ZLEN));zn.set((has15()?img:old).subarray(FMA,IMG),ZLEN);const zw=m=>eq(zn.subarray(0,ZLEN),m.subarray(ZN,ZN+ZLEN))&&eq(zn.subarray(ZLEN,ZLEN+FLEN),m.subarray(FMA,IMG));
  return[...[...[...Array(8).keys()].map(q=>{const w=sector(img,q);return{name:`Channels ${q*128+1} to ${Math.min(NCH,q*128+128)}`,size:4096,same:eq(w,sector(old,q)),write:(a,b)=>put(LIST+q*4096,w,a,b),good:now=>eq(w,sector(now,q))}}),
   {name:'Zone names and FM stations',size:1024,same:zw(old),write:(a,b)=>put(LZ,zn,a,b),good:zw}].filter(t=>!t.same),...setPlan(old)]}
 if(all(NCH,hasCh).some(i=>i>=WAS))throw new Err('The firmware on this radio has 512 channels. Install MIKA v0.6 first (Firmware page), then there is room for 999. Nothing was changed.');
 const want=img.slice();want.set(old.subarray(SET,BASE),SET);
 if(strange(old)){if(all(NCH,hasCh).some(i=>i>=OLD))throw new Err('This radio keeps something of its own behind the channel list, so it has 500 channels, not 512. Move the channels from 501 on to lower slots and write again. Nothing was changed.');want.set(old.subarray(BASE,OSIZE),BASE)}
 const half=(m,s)=>{const w=new Uint8Array(8192);w.set(m.subarray(8000*s,8000*s+8000));w.set(m.subarray(BASE+192*s,BASE+192*s+192),8000);return w};
 return[...[0,1].map(s=>{const w=half(want,s);return{name:s?'Channels 251 to 500 and 507 to 512':'Channels 1 to 250 and 501 to 506',size:8192,same:eq(w,half(old,s)),
  write:async(a,b)=>{for(let i=0;i<8192;i+=1024){step('Writing…',a+(b-a)*i/8192);await wr(0x48000+0x2000*s+i,w.subarray(i,i+1024))}},good:now=>eq(w,half(now,s))}}).filter(t=>!t.same),...setPlan(old)]}
/* ---------- broadcast FM: 40 stations behind the zone names, 30 up to v1.8, ten presets up to v1.4 ---------- */
function fmradio(m){if(!has15())return m.replaceChildren(el('div',{className:'page set'},el('div',{},el('h2',{textContent:'FM memory'}),el('p',{textContent:'The list of FM stations with names needs MIKA v1.7 on the radio. Install it, let the radio start once, then choose Read radio. The ten presets of older versions are taken over.'}))));
 fmpage(m,{n:has19()?NFM:30,fa:i=>FMA+12*i,na:i=>FMA+12*i+2,nl:10,pad:32,ok:()=>true,first(){mark9(img)},note:'A station saved on the radio gets its call letters by itself when it sends RDS.'})}
/* ---------- firmware ---------- */
const FW=0x1e000,body=d=>d.length===0x440000?d.subarray(0x2000,0x20000):d;
function check(d){const f=body(d);if(f.length!==FW)return`RT-752 firmware has exactly ${FW.toLocaleString()} bytes, a full backup of this program 4,456,448; this file has ${d.length.toLocaleString()}.`;
 const s=word(f,0),r=word(f,4);let c=0x5aa5+0xc00*255;for(let i=0;i<FW-2;i++)c+=f[i];return s>>>16!==0x2000||r<0x08002000||r>=0x08020000||!(r&1)||f[FW-4]!==0xe2||(c&0xffff)!==(f[FW-2]|f[FW-1]<<8)?'This isn’t RT-752 firmware, or the file is damaged.':''}
async function write(d){const f=body(d);step('Looking for the radio…',0);await link();$('#db').replaceChildren();
 // the block with the mark and the checksum goes last: until then the loader doesn't start an incomplete program
 await wr(0x1fc00,new Uint8Array(1024).fill(255));
 for(let a=0;a<FW-1024;a+=1024){step(`Writing ${a/1024+1} of 120 KB…`,.02+.6*a/FW);await wr(0x2000+a,f.subarray(a,a+1024))}
 for(let a=0;a<FW-1024;a+=1024){step(`Checking ${a/1024+1} of 120 KB…`,.62+.36*a/FW);if(!eq(f.subarray(a,a+1024),await rd(0x2000+a,1024))){await wr(0x2000+a,f.subarray(a,a+1024));if(!eq(f.subarray(a,a+1024),await rd(0x2000+a,1024)))throw new Err('A block reads back wrong. The radio waits in its update mode: choose Install again.')}}
 await wr(0x1fc00,f.subarray(FW-1024));await pkt(hex('5a1322432557'),6,300)}
addRadio({id:'rt752',name:'Radtel RT-752',short:'RT-752',nch:NCH,nameLen:12,ext:'.img',accept:'.img,.bin',setWord:'Zones',modes:[['FM','FM'],['AM','AM']],tabs:{Zones:zones,'FM memory':fmradio,Settings:settings,Buttons:buttons},
 startText:'For radios with MIKA or Radtel’s own firmware. Opens the .img files CHIRP saves and full memory backups. Files saved here are CHIRP .img files.',
 startNote:'Switch the radio on normally and plug in the cable. No keys to hold.',fileHint:'An RT-752 .img file starts at 17,024 bytes, a full memory backup has 4,456,448.',
 how:'Switch the radio on normally. No keys to hold. Its screen says PC LINK and the lamp flashes while the computer talks to it (MIKA v1.9 and older: the screen goes dark).',after:'The radio restarts by itself.',
 blank(){return mark9(new Uint8Array(IMG).fill(255))},parse,build,summary:()=>`${all(NCH,hasCh).length} channels.`,
 hasCh,getCh,setCh,delCh,swapCh,dupCh(i,j){img.copyWithin(o(j),o(i),o(i)+32);own(j)},
 sets:()=>[...Array(NZ).keys()].map(z=>({name:zname(z+1),m:inZ(z+1)})).filter(z=>z.m.length),names:()=>['',''],byName(){},dmrRows:()=>[],
 side(c,up){return[el('fieldset',{},...field('Zone',sl(c.zone||0,[[0,'None'],...[...Array(NZ).keys()].map(z=>[z+1,`${z+1}  ${zname(z+1)}`])],v=>{c.zone=+v;up()})))]},
 notes(c){const n=[];if(!tunes(c.rx))n.push('This radio receives 18 to 660 and 840 to 1300 MHz.');if(c.tx&&!can(c.tx))n.push(wx(c.tx)?'Weather channels are receive only.':'MIKA transmits on 136 to 174, 222 to 225 and 400 to 480 MHz only, so this one is receive only.');if(c.mode==='AM')n.push('AM is receive only.');if(c.perm===1&&can(c.tx||0))n.push('“Receive only” is kept in a byte that MIKA reads. Radtel’s own firmware ignores it and would transmit.');return n},
 fit(c){if(!['FM','AM'].includes(c.mode))return c.mode+', which this radio can’t do';if(!tunes(c.rx))return'outside this radio’s range';return{...c,name:plain(c.name).slice(0,12).trimEnd()}},
 picker(){let z=0;return{el:el('fieldset',{},...field('Zone',sl(0,[[0,'None'],...[...Array(NZ).keys()].map(k=>[k+1,`${k+1}  ${zname(k+1)}`])],v=>{z=+v}))),say:'Choose a zone for them if you like.',done(L){if(z)for(const i of L){const c=getCh(i);c.zone=z;setCh(i,c)}}}},problems:()=>[],askWrite:async()=>'channels',hello,bye,readAll,plan,
 memory:{size:0x440000,unit:1024,/* nothing is between the program memory and the flash chip */read:async i=>i>=128&&i<256?new Uint8Array(1024).fill(255):rd(i*1024,1024),say:'This reads everything: the firmware that is on the radio now, calibration, settings, channels, pictures and voice. It takes about 10 minutes. The same file brings the old firmware back.'},
 who,
 fw:{name:'MIKA v2.3',file:'MIKA_v2.3_RT-752.bin',check,write,enter:'Switch the radio off, hold PTT and switch it on, as on all MIKA and KITSUNE radios. The screen says FIRMWARE UPDATE (v2.2 and older: UPDATE MODE). Then let go and install; the screen goes dark once the update begins. With MIKA v1.9 or older, or Radtel’s firmware, just switch it on normally. Only if the radio doesn’t start or doesn’t answer: hold PTT and both side keys while switching on. The screen stays dark.',
  about:['New in v2.3: the FM radio looks the same on all radios: # goes to the station list and back, the station’s number is at the top right and its name under the frequency.','Since v2.2: the startup beep has its own switch, “Start: tone”, menu 31 and under Settings here. If the key beep was off, the radio stays silent when it starts.','Since v2.0: the update mode with PTT, as on all MIKA and KITSUNE radios. Reading and writing are done by MIKA itself now: the screen says PC LINK, and the lamp flashes green while this program reads, red while it writes. It also flashes while the radio scans; menu 29 switches that off, and the numbers after it are one higher now.','Since v1.9: the buttons and settings of all MIKA and KITSUNE radios, the same on each. The first start sets them once, so buttons and settings you had changed go back to the standard; the squelch, the theme, the zone, your channels and stations stay. There is room for 40 FM stations. The top right key is EXIT: back, and on the main screen between A and B.','Since v1.8: the three powers of all MIKA and KITSUNE radios. Low is 1 W, Medium 4.5 W on 2 m and about 4 W on 70 cm, High all the radio has.','Since v1.7: the right power on the GMRS channels for half a watt and for 5 watts.','Since v1.5: FM stations with names instead of ten presets, and the FM keys of all MIKA and KITSUNE radios: * looks for the next station, # shows the list, MENU saves or removes. The spectrum has an FM RADIO band.','Since v1.4: VOX, and a recorder for the calls you receive. Menu 38 to 41 on the radio.','Since v1.3: RDS shows nothing random any more when a station has no RDS or is weak.','Since v1.2: themes and other settings are saved at once, so they are still there after switching off right away.','Since v1.1: when the scan stops on a station, the knob or UP and DOWN go on in that direction, and EXIT ends the scan there. RDS names change as a whole.','Since v1.0: a repaired spectrum that waits for the signal meter, 70 cm from 420 to 480 MHz, transmitting on 1.25 m, and receiving on 33 cm and 23 cm.','Since v0.9: RDS. The FM page shows the station’s name, call letters, kind of program and text. Zones are chosen from a list with All channels at the top, and a full battery shows 100 %.','Since v0.8: real FM broadcast. The radio has a separate FM chip, which Radtel’s firmware has a hidden menu for. Hold 0. The radio goes on listening to its channels: a call stops the music, and it comes back afterwards.','MIKA v2.1 is a new firmware for the RT-752, written from scratch. It doesn’t change Radtel’s channel lists, settings or the calibration.','It has one list of 999 channels for both sides, a channel list on the screen, spectrum by band with Up and Down going from signal to signal, weather radio with alert, frequency copy, last heard, DTMF codes, roger beep, channel names on the radio, S meter, brightness, a dim standby screen, a menu time out and a battery saver.','Hold MENU on the radio to see what each key does when it is held.','Not in this version: voice prompts.'],
  warn:'Have you made the full backup? It is the way back to the old firmware. The latest changes have run in an emulator only.',done:'The radio starts MIKA by itself. You see a Shiba Inu and your channels. Try receiving first, then a short transmission on low power.',
  back:'Choose “Install another .bin” and take the full backup you made: only the firmware in it is put back. An interrupted update can always be repeated, because the radio’s update mode is never overwritten.'},
 help:[['Channels on an RT-752','One list of 999 channels with MIKA v0.6. Side A and side B can each be on any of them. MIKA keeps this list apart from Radtel’s, so Radtel’s own firmware still has the channels it had before. On a radio with Radtel’s firmware, 1 to 250 are side A and 251 to 500 side B.','“Save to channel” in the radio’s menu puts a VFO into the first free channel.'],['Keys held down on MIKA','0 FM broadcast, 1 scan, 2 switch A/B, 3 channels or VFO, 4 copy frequency, 5 weather, 6 power, 7 VOX, 8 reverse (listen on the repeater’s input), 9 last heard, * lock, # reverse too, EXIT (top right) DTMF code, MENU (top left) this list, yellow left FM broadcast, yellow right zones. Side key 1 spectrum, side key 2 monitor. The Buttons page changes most of them.'],['Keys pressed on MIKA','Side key 1 power, side key 2 weather, top left MENU, top right EXIT (back, and on the main screen between A and B), yellow left channel list, yellow right also switches A/B, * scan, # channels or VFO.'],['Settings','The Settings page needs MIKA v0.3 or newer on the radio, the Buttons page v0.5. Choose Read radio first, change what you like, then Write radio: settings and channels go together. The number behind each one is its place in the radio’s own menu.'],['Update mode','Hold PTT while switching on, since MIKA v2.0; EXIT leaves it. PTT and both side keys: the update mode of the maker, which no firmware replaces. It works with every firmware, and also after an update that broke off.'],['Files','.img files are CHIRP’s: open them here, and open files saved here in CHIRP with its RT-752 driver.']],
});
})();
