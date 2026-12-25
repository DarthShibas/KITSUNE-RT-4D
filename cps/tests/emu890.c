#define _GNU_SOURCE
#include <fcntl.h>
#include <unistd.h>
#include <termios.h>
#include <stdlib.h>
#include <time.h>
// Minimal AT32F421 (Cortex-M4, no FPU) + RT-890 board emulator, for testing firmware images.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint32_t u32; typedef uint16_t u16; typedef uint8_t u8; typedef int32_t s32; typedef uint64_t u64; typedef int64_t s64;
static u32 BASE=0x08001400u; static int ptyfd=-1; static u64 ptyact; static bool ldr; static u32 fctrl=0x80,fadr; static long fprog,ferase; static u32 vt=0x08001400u;static int fkey;
static u8 fl[65536], ram[0x4000], sf[4<<20];
static u32 R[16]; static bool N,Z,C,V; static u8 itst; static int ipsr; static bool primask;
static u64 cyc; static u32 periph[0x20000/4]; static u32 nvic; static bool pendT,pendU,pend14,t14on,idm; static u64 t14n,litc,lit0,litt;
static u32 flsize; static int faults; static u32 minsp=0x20004000; static bool trace;
static u32 curpc; static long ninst;
/* ---- board ---- */
typedef struct{u32 odt;}Port; static Port P[6]; // A B C . . F
static u16 lcd[256][256]; static int lx,ly,lcmd,lcnt,lbits; static u32 lsh; static u32 lpix;
static u16 bk[128]; static int bkn; static u32 bksh; static u8 bkaddr; static u16 bkout; static bool bksda; static bool bklog;
static int sfn; static u8 sfcmd,sfsh,sfout; static u32 sfaddr; static bool sfwel,sfso; static u8 sfpg[256]; static int sfpn; static long sferase,sfprog;
static u16 keys; static bool ptt,s1,s2; static int adc=1303;
typedef struct{u32 f; int rssi; int tone; int bw;}Sig; static Sig sig[64]; static int nsig; static int noise=95,jit; static u32 irqstat;
static u8 rxq[1<<16]; static int rxh,rxt; static u64 nextrx; static FILE*txf; static long txn; static u8 txbuf[1<<20];
 
static void fault(const char*m,u32 a){ if(faults++<25) printf("FAULT %s addr=%08x pc=%08x lr=%08x t=%.1fms\n",m,a,curpc,R[14],cyc/72000.0); }
static u32 tuned(void){return (u32)bk[0x38]|((u32)bk[0x39]<<16);}
static Sig* cur(void){u32 f=tuned();Sig*b=0;for(int i=0;i<nsig;i++){int d=abs((int)(f-sig[i].f));if(d<=sig[i].bw&&(!b||sig[i].rssi>b->rssi))b=&sig[i];}return b;}
static int micv;
static u16 bkread(int r){
  if(r==0x67){Sig*s=cur();int v=noise+(int)((cyc/7919+tuned())%7); if(s)v=s->rssi; if(jit){int g=0;for(int q=0;q<6;q++)g+=rand()%(jit*2+1)-jit; v+=g/3; if(!s&&rand()%50==0)v+=28;} return v&0x1ff;}
  if(r==0x64){static u32 x;x=x*1103515245+12345;return micv+(micv?(x>>16)%(micv/8+1):0);}
  if(r==0x0C){Sig*s=cur();u16 v=0;if(s)v|=2;if(s&&s->tone)v|=s->tone;return v|irqstat;}
  return bk[r];}
static bool airq;static void air(void);
static void bkedge(int sda){ // rising SCL with CS low
  bkn++;
  if(bkn<=8){bksh=bksh<<1|sda;if(bkn==8){bkaddr=bksh;if(bkaddr&0x80)bkout=bkread(bkaddr&0x7f);bksh=0;}}
  else if(bkaddr&0x80){int k=bkn-9;if(k<16)bksda=(bkout>>(15-k))&1;}
  else{bksh=bksh<<1|sda;if(bkn==24){bk[bkaddr&0x7f]=bksh;air();if(bklog)printf("BK %02x=%04x t=%.1f pc=%08x\n",bkaddr,bksh&0xffff,cyc/72000.0,curpc);}}
}
static void sfedge(int b){ int bit=sfn&7;int byte=sfn>>3;
  if(byte>0){ if(bit==0){ sfout=0xff; if(sfcmd==5)sfout=sfwel?2:0; else if(sfcmd==3&&byte>=4)sfout=sf[(sfaddr+byte-4)&0x3fffff]; } sfso=(sfout>>(7-bit))&1; }
  sfsh=sfsh<<1|b; sfn++;
  if(!(sfn&7)){byte=(sfn>>3)-1; if(byte==0){sfcmd=sfsh;sfaddr=0;sfpn=0;if(sfcmd==6)sfwel=1;} else if(byte<=3)sfaddr=sfaddr<<8|sfsh; else if(sfcmd==2&&sfpn<256)sfpg[sfpn++]=sfsh;}
}
static void sfend(void){ if(sfcmd==0x20&&sfn>=32){if(!sfwel)fault("erase without WEL",sfaddr);memset(sf+(sfaddr&0x3ff000),0xff,4096);sferase++;if(getenv("SFLOG"))printf("ERASE %06x t=%.1f ipsr=%d pc=%08x lr=%08x\n",sfaddr,cyc/72000.0,ipsr,curpc,R[14]);if(getenv("SFLOG")&&!ipsr){for(u32 q=R[13];q<0x20004000&&q<R[13]+400;q+=4){u32 z;memcpy(&z,ram+(q-0x20000000),4);if((z&1)&&z>0x08001400&&z<0x08010000)printf(" %08x",z);}puts("");}sfwel=0;}
  if(sfcmd==2&&sfpn){u32 pg=sfaddr&0x3fff00;for(int i=0;i<sfpn;i++)sf[pg|((sfaddr+i)&0xff)]&=sfpg[i];sfprog++;sfwel=0;} sfn=0;sfcmd=0;}
static void lcdbyte(u8 b,int dc){ if(!dc){lcmd=b;if(lcmd==0x39)idm=1;if(lcmd==0x38)idm=0;lcnt=0;return;}
  lsh=lsh<<8|b;lcnt++;
  if(lcnt==2&&lcmd==0x2a)ly=lsh&0xffff; if(lcnt==2&&lcmd==0x2b)lx=lsh&0xffff;
  if(lcmd==0x2c&&!(lcnt&1)){lcd[ly&255][lx&255]=lsh;ly++;lpix++;}
}
static u16 fm[64]; static int fmb,fmst,fmreg,fmrd; static u32 fmsh; static u8 fmout; static bool fmsda=0,fmack; static u64 fmlast,fmstc; static double fmmin=1e9; static int fmchan=-1,fmlatched; static bool fmlog; static int fmdead;
static double fmbase(void){int b=fm[5]>>6&3;return b==0?87.5:b==3?64.0:76.0;}
static void fmtick(void){if(fmstc&&cyc>=fmstc){fmstc=0;fmchan=fm[3]&0x3ff;fmlatched=1;printf("FM tuned %.1f vol=%d en=%d t=%.1f\n",fmbase()+fmchan*.1,fm[5]&15,!(P[2].odt>>13&1),cyc/72000.0);}}
static u16 fmread(int r){fmtick();if(r==10)return (fmlatched?0x4000:0)|0x100|45;if(r==11)return fmchan<0?0:fmchan;if(r==7)return 5;return fm[r];}
static void fmwrite(int r,u16 v){u16 o=fm[r];fm[r]=v;if(fmlog)printf("FM %02x=%04x t=%.1f\n",r,v,cyc/72000.0);if(r==3){if(!(v>>15))fmlatched=0;else if(!(o>>15)&&!fmdead)fmstc=cyc+72000*45;}if(r==5)fmtick();}
static void fmpins(int p,u32 o,u32 nv){static u32 scl=0,sda=0,la,li;u32 ns=p==2?nv>>14&1:scl,nd=p==1?nv>>4&1:sda;
  if(scl&&ns&&sda&&!nd){fmst=1;fmb=0;fmsh=0;} else if(scl&&ns&&!sda&&nd){fmst=0;}
  if(ns!=scl&&fmst){double w=(cyc-fmlast)/72.0;if(w<fmmin&&fmlast)fmmin=w;fmlast=cyc;}
  if(ns&&!scl&&fmst){fmb++; if(fmst==3&&fmrd){if(fmb<=8)fmsda=fmout>>(8-fmb)&1; else {fmb=0;li++;if(!(li&1)){fmreg++;}{u16 v=fmread(fmreg&63);fmout=li&1?v:v>>8;}}}
    else {if(fmb<=8)fmsh=fmsh<<1|nd; if(fmb==9){fmb=0;u8 b=fmsh;fmsh=0;if(fmst==1){fmst=b==0x80?2:9;}else if(fmst==2){fmreg=b>>1;fmrd=b&1;fmst=3;li=0;u16 v=fmread(fmreg&63);fmout=v>>8;}else if(fmst==3){if(!(li++&1))la=b;else{fmwrite(fmreg++&63,la<<8|b);}}}}}
  scl=ns;sda=nd;}
static void gpio(int p,u32 nv){ if(p==1||p==2)fmpins(p,P[p].odt,nv); u32 o=P[p].odt,r=nv&~o,f=o&~nv; P[p].odt=nv;
  if(p==0){ if((r&1)&&!(P[2].odt>>15&1)){static u8 sh;sh=sh<<1|((nv>>4)&1);if(++lbits==8){lbits=0;lcdbyte(sh,P[5].odt>>1&1);}} }
  if(p==2){ if(f>>15&1)lbits=0; }
  if(p==1){
    if(f&1){sfn=0;sfcmd=0;} if(r&1)sfend(); if((r>>4&1)&&!(nv&1))sfedge(nv>>3&1);
    if(f>>8&1){bkn=0;bksh=0;} if((r>>9&1)&&!(nv>>8&1))bkedge(nv>>5&1);
  }
}
static void air(void){bool t=(bk[0x30]&2)&&(P[1].odt>>0,1)&&(bk[0x30]&8);if(t!=airq){airq=t;printf("AIR %s f=%u t=%.1f\n",t?"ON":"off",tuned(),cyc/72000.0);}}
static u32 gpioin(int p){ u32 v=0; static const int col[4]={3,0,1,2}; bool rows[4]={0,0,0,0};
  bool low[4]={!(P[1].odt>>15&1),!(P[1].odt>>14&1),!(P[1].odt>>13&1),!(P[0].odt>>8&1)};
  for(int b=0;b<4;b++)if(low[col[b]])for(int r=0;r<4;r++)if(keys>>(b*4+r)&1)rows[r]=1;
  if(p==0){v=P[0].odt&~0x8680;if(!rows[0])v|=1<<10;if(!rows[3])v|=1<<9;if(!s2)v|=1<<15;if(sfso)v|=1<<7;}
  if(p==1){v=P[1].odt&~0xA6;if(!rows[1])v|=2;if(!rows[2])v|=4;if(!ptt)v|=1<<7;if(bksda)v|=1<<5;if(fmst==3&&fmrd){v&=~0x10u;if(fmsda)v|=0x10;}}
  if(p==2)v=P[2].odt; if(p==5){v=P[5].odt&~0x80;if(!s1)v|=0x80;} return v;}
static bool stk_en,stk_flag; static u32 stk_load; static u64 stk_t0;
static bool tmr1on; static u64 tnext;
static u32 pr(u32 a){
  if(a>=0x48000000&&a<0x48001800){int p=(a>>10)&7;u32 o=a&0x3ff;if(o==0x10)return gpioin(p);if(o==0x14)return P[p].odt;return periph[(0x10000+(a&0x1fff))/4];}
  if(a>=0x40000000&&a<0x40030000){
    u32 v=periph[((a-0x40000000)&0x3ffff)>=0x20000?(0x18000+(a&0x7fff))/4-0:( (a-0x40000000)/4 )];
    if(a==0x40021000)v|=(v&1)<<1|(v>>24&1)<<25; if(a==0x40021004)v=(v&~0xc)|((v&3)<<2);
    if(a==0x40012408)v&=~0xc; if(a==0x40013800)v=0xC0|(rxh!=rxt&&cyc>=nextrx?0x20:0);
    if(a==0x40013804){u8 b=0;if(rxh!=rxt){b=rxq[rxh++];nextrx=cyc+72000/11;}return b;}
    if(a==0x4002200C)v=0x20;if(a==0x40022010)v=fctrl;
    return v;}
  if(a==0xE000E010){ if(stk_en&&cyc-stk_t0>=stk_load){stk_flag=1;stk_t0+=stk_load+1;} u32 v=(stk_en?1:0)|4|(stk_flag?0x10000:0);stk_flag=0;return v;}
  if(a>=0xE0000000)return a==0xE000E100?nvic:0;
  fault("read",a);return 0;}
static void pw(u32 a,u32 v){
  if(a>=0x48000000&&a<0x48001800){int p=(a>>10)&7;u32 o=a&0x3ff;
    if(o==0x14)gpio(p,v&0xffff);else if(o==0x18)gpio(p,(P[p].odt&~(v>>16))|(v&0xffff));else if(o==0x28)gpio(p,P[p].odt&~v);else periph[(0x10000+(a&0x1fff))/4]=v;return;}
  if(a>=0x40000000&&a<0x40030000){
    periph[((a-0x40000000)&0x3ffff)>=0x20000?(0x18000+(a&0x7fff))/4:((a-0x40000000)/4)]=v;
    if(a==0x40022004){if(v==0x45670123)fkey=1;else if(v==0xCDEF89AB&&fkey==1){fctrl&=~0x80;fkey=0;}else fkey=0;}if(a==0x40022014)fadr=v;
    if(a==0x40022010){if(v&0x80)fctrl=0x80;else if(!(fctrl&0x80)){fctrl=v&0x3f;if((v&0x42)==0x42){u32 q=(fadr-0x08000000)&0xfc00;if(q<0x1400)fault("ERASE OF LOADER",fadr);else memset(fl+q,0xff,1024);ferase++;}}else fault("flash ctrl locked",v);}
    if(a==0x40012408){u32 m=periph[(0x18000+0x14)/4];if(m>=0x20000000&&m<0x20004000){ram[m-0x20000000]=adc;ram[m-0x20000000+1]=adc>>8;}}
    if(a==0x40002000){if((v&1)&&!t14on)t14n=cyc+periph[0x202C/4]+1;t14on=v&1;}
    if(a==0x40012C00){bool on=v&1;if(on&&!tmr1on)tnext=cyc+(tnext?tnext:72000);else if(!on&&tmr1on)tnext=tnext>cyc?tnext-cyc:1;tmr1on=on;}
    if(a==0x40013804){if(ptyfd>=0){u8 c=v;if(write(ptyfd,&c,1)){}ptyact=cyc;}else if(txn<(1<<20))txbuf[txn++]=v;}
    return;}
  if(a==0xE000E010){bool e=v&1;if(e&&!stk_en){stk_t0=cyc;stk_flag=0;}stk_en=e;return;}
  if(a==0xE000E014){stk_load=v&0xffffff;return;}
  if(a==0xE000ED08){vt=v;return;} if(a==0xE000E100){nvic|=v;return;} if(a==0xE000E180){nvic&=~v;return;}
  if(a==0xE000ED0C&&(v&4)){printf("REBOOT requested pc=%08x t=%.1fms\n",curpc,cyc/72000.0);extern void reset(void);reset();return;}
  if(a>=0xE0000000)return; fault("write",a);}
static inline u32 rd(u32 a,int n){u8*p; if(a-0x20000000<0x4000)p=ram+(a-0x20000000);else if(a-0x08000000<0x10000){if(a<BASE||a>=BASE+flsize)fault("flash read outside image",a);p=fl+(a-0x08000000);}
  else{u32 v=pr(a&~3);v>>=8*(a&3);return n==1?v&0xff:n==2?v&0xffff:v;}
  return n==1?p[0]:n==2?p[0]|p[1]<<8:(u32)p[0]|p[1]<<8|p[2]<<16|(u32)p[3]<<24;}
static u32 watch; 
static inline void wr(u32 a,u32 v,int n){ if(watch&&a<=watch&&a+n>watch)printf("WATCH %08x=%x pc=%08x t=%.1f\n",a,v,curpc,cyc/72000.0);
  if(a-0x20000000<0x4000){u8*p=ram+(a-0x20000000);p[0]=v;if(n>1)p[1]=v>>8;if(n>2){p[2]=v>>16;p[3]=v>>24;}return;}
  if(ldr&&a-0x08000000<0x10000){if(a<0x08001400||n!=2||(fctrl&0x81)!=1)fault("bad flash program",a);else{u8*p=fl+(a-0x08000000);if((p[0]&p[1])!=0xff)fault("program over data",a);p[0]&=v;p[1]&=v>>8;fprog++;}return;}
  if(a<0x10000000){fault("write to flash/null",a);return;}
  if(n<4){u32 o=(a>=0x40000000&&a<0xE0000000&&(a&0xfff)==0x804)?0:pr(a&~3);u32 m=(n==1?0xffu:0xffffu)<<(8*(a&3));v=(o&~m)|((v<<(8*(a&3)))&m);} pw(a&~3,v);}
/* ---- cpu ---- */
static inline void nz(u32 v){N=v>>31;Z=!v;}
static inline u32 addc(u32 a,u32 b,int c,bool s){u64 r=(u64)a+b+c;u32 v=r;if(s){nz(v);C=r>>32;V=(~(a^b)&(a^v))>>31;}return v;}
static bool sc;
static u32 shift(u32 v,int t,int n,bool reg){ sc=C; if(t==3&&!reg&&n==0){sc=v&1;return (C?0x80000000u:0)|v>>1;}
  if(!reg&&n==0&&t)n=32; if(!n)return v;
  switch(t){case 0:if(n>32){sc=0;return 0;}if(n==32){sc=v&1;return 0;}sc=v>>(32-n)&1;return v<<n;
  case 1:if(n>32){sc=0;return 0;}if(n==32){sc=v>>31;return 0;}sc=v>>(n-1)&1;return v>>n;
  case 2:if(n>=32){sc=v>>31;return (s32)v>>31;}sc=v>>(n-1)&1;return (s32)v>>n;
  default:n&=31;if(!n){sc=v>>31;return v;}sc=v>>(n-1)&1;return v>>n|v<<(32-n);}}
static bool cond(int c){bool r;switch(c>>1){case 0:r=Z;break;case 1:r=C;break;case 2:r=N;break;case 3:r=V;break;case 4:r=C&&!Z;break;case 5:r=N==V;break;case 6:r=!Z&&N==V;break;default:return 1;}return c&1?!r:r;}
static void undef(u32 op){printf("UNDEF %08x pc=%08x lr=%08x\n",op,curpc,R[14]);faults++;exit(3);}
static void excret(u32 v){u32 sp=R[13];(void)v;R[0]=rd(sp,4);R[1]=rd(sp+4,4);R[2]=rd(sp+8,4);R[3]=rd(sp+12,4);R[12]=rd(sp+16,4);R[14]=rd(sp+20,4);u32 pc=rd(sp+24,4),x=rd(sp+28,4);R[13]=sp+32+((x>>9&1)?4:0);N=x>>31;Z=x>>30&1;C=x>>29&1;V=x>>28&1;itst=(x>>25&3)|((x>>10&0x3f)<<2);R[15]=pc;ipsr=x&0x1ff;}
static void bx(u32 v){if((v&0xfffffff0)==0xfffffff0){excret(v);return;}if(!(v&1))fault("bx to ARM",v);R[15]=v&~1u;}
static void enter(int e){u32 x=(u32)N<<31|(u32)Z<<30|(u32)C<<29|(u32)V<<28|(itst&3)<<25|(itst>>2)<<10|ipsr;if(R[13]&4){x|=1<<9;R[13]-=4;}
  R[13]-=32;u32 s=R[13];wr(s,R[0],4);wr(s+4,R[1],4);wr(s+8,R[2],4);wr(s+12,R[3],4);wr(s+16,R[12],4);wr(s+20,R[14],4);wr(s+24,R[15],4);wr(s+28,x,4);R[14]=0xfffffff9;ipsr=e;itst=0;R[15]=rd(vt+e*4,4)&~1u;}
void reset(void){memset(ram,0xA5,sizeof ram);memset(periph,0,sizeof periph);memset(P,0,sizeof P);P[1].odt=0;nvic=0;vt=BASE;fctrl=0x80;primask=0;ipsr=0;itst=0;tmr1on=0;tnext=0;stk_en=0;R[13]=rd(BASE,4);R[15]=rd(BASE+4,4)&~1u;memset(bk,0,sizeof bk);periph[(0x18000+0x1004)/4]=0x20040002;}
static u32 timm(u32 h,u32 l,bool*co){u32 i=(h>>10&1)<<11|(l>>12&7)<<8|(l&0xff),b=i&0xff;*co=C;if(!(i>>10)){switch(i>>8&3){case 0:return b;case 1:return b|b<<16;case 2:return b<<8|b<<24;default:return b*0x01010101u;}}b=0x80|(i&0x7f);int r=i>>7;b=b>>r|b<<(32-r);*co=b>>31;return b;}
static void dp(int op,int rn,int rd_,bool S,u32 b,bool co){u32 a=R[rn],v;bool lg=1;
  switch(op){case 0:v=a&b;break;case 1:v=a&~b;break;case 2:v=rn==15?b:a|b;break;case 3:v=rn==15?~b:a|~b;break;case 4:v=a^b;break;
  case 8:v=addc(a,b,0,S);lg=0;break;case 10:v=addc(a,b,C,S);lg=0;break;case 11:v=addc(a,~b,C,S);lg=0;break;case 13:v=addc(a,~b,1,S);lg=0;break;case 14:v=addc(b,~a,1,S);lg=0;break;default:undef(op);return;}
  if(lg&&S){nz(v);C=co;} if(rd_==15){if(!S)undef(op);return;}R[rd_]=v;}
static void ldrw(int rt,u32 v){if(rt==15)bx(v);else R[rt]=v;}
static void t32(u32 h,u32 l){u32 op=h<<16|l;int rn=h&15,rt=l>>12,rdd=l>>8&15,rm=l&15;bool co;
  switch(h>>11&3){
  case 1:
    if((h&0x0640)==0){ // ldm/stm
      bool L=h>>4&1,W=h>>5&1;int m=h>>7&3;u32 a=R[rn];int n=__builtin_popcount(l);if(m==2)a-=4*n;u32 wb=m==2?a:a+4*n; if(a&3)fault("unaligned multi",a);
      if(m!=1&&m!=2)undef(op);
      if(L){u32 pcv=0;if(W)R[rn]=wb;for(int i=0;i<16;i++)if(l>>i&1){u32 v=rd(a,4);a+=4;if(i==15)pcv=v;else R[i]=v;}if(l>>15)bx(pcv);}
      else{for(int i=0;i<15;i++)if(l>>i&1){wr(a,R[i],4);a+=4;}if(W)R[rn]=wb;} cyc+=n;return;}
    if((h&0x0640)==0x40){ // dual / excl / tbb
      if((h&0x0120)==0){ if((h&0xfff0)==0xE8D0&&(l&0xffe0)==0xf000){u32 b=rn==15?R[15]:R[rn];u32 o=l&0x10?rd(b+R[rm]*2,2):rd(b+R[rm],1);R[15]+=2*o;return;} undef(op);}
      bool Pp=h>>8&1,U=h>>7&1,W=h>>5&1,L=h>>4&1;u32 im=(l&0xff)*4;u32 b=rn==15?R[15]&~3u:R[rn];u32 ad=U?b+im:b-im;u32 a=Pp?ad:b; if(a&3)fault("unaligned multi",a);
      if(L){u32 x=rd(a,4),y=rd(a+4,4);if(W)R[rn]=ad;R[rt]=x;R[rdd]=y;}else{wr(a,R[rt],4);wr(a+4,R[rdd],4);if(W)R[rn]=ad;}return;}
    if((h&0x0600)==0x0200){int n=(l>>12&7)<<2|(l>>6&3);u32 v;int o=h>>5&15; if(o==6){v=(R[rn]&0xffff)|(R[rm]<<n);if(l&0x20)v=(R[rn]&0xffff0000)|(((n?(s32)R[rm]>>n:(s32)R[rm]>>31))&0xffff);R[rdd]=v;return;}
      v=shift(R[rm],l>>4&3,n,0);dp(o,rn,rdd,h>>4&1,v,sc);return;}
    undef(op);return;
  case 2:
    if(l&0x8000){ // branches/misc
      if((l&0xD000)==0xD000||(l&0xD000)==0x9000){u32 S=h>>10&1,j1=l>>13&1,j2=l>>11&1;u32 i1=!(j1^S),i2=!(j2^S);u32 o=(S?0xff000000:0)|i1<<23|i2<<22|(h&0x3ff)<<12|(l&0x7ff)<<1;if(l&0x4000)R[14]=R[15]|1;R[15]+=o;return;}
      if((l&0xD000)==0x8000&&(h>>7&7)!=7){u32 S=h>>10&1;u32 o=(S?0xfff00000:0)|(l>>11&1)<<19|(l>>13&1)<<18|(h&0x3f)<<12|(l&0x7ff)<<1;if(cond(h>>6&15))R[15]+=o;return;}
      if((h&0xfff0)==0xF3B0)return; if((h&0xfff0)==0xF3A0)return; if(h==0xF3EF){R[rdd]=(l&255)==16?primask:(l&255)==5?ipsr:0;return;} if((h&0xffe0)==0xF380){if((l&255)==16)primask=R[h&15]&1; else if((l&255)==8)R[13]=R[h&15]&~3u;return;} undef(op);return;}
    if(!(h>>9&1)){u32 b=timm(h,l,&co);dp(h>>5&15,rn,rdd,h>>4&1,b,co);return;}
    {u32 i12=(h>>10&1)<<11|(l>>12&7)<<8|(l&0xff),i16=(h&15)<<12|i12;int o=h>>4&31;int lsb=(l>>12&7)<<2|(l>>6&3),w=l&31;
     switch(o){case 0:R[rdd]=(rn==15?R[15]&~3u:R[rn])+i12;return;case 10:R[rdd]=(rn==15?R[15]&~3u:R[rn])-i12;return;case 4:R[rdd]=i16;return;case 12:R[rdd]=(R[rdd]&0xffff)|i16<<16;return;
     case 20:R[rdd]=(u32)((s32)(R[rn]<<(31-lsb-w))>>(31-w));return;case 28:R[rdd]=(R[rn]>>lsb)&(w==31?~0u:(1u<<(w+1))-1);return;
     case 22:{u32 m=(w-lsb==31?~0u:((1u<<(w-lsb+1))-1))<<lsb;R[rdd]=(R[rdd]&~m)|((rn==15?0:R[rn]<<lsb)&m);return;}
     case 24:case 26:{s64 v=(s32)shift(R[rn],o==26?2:0,lsb,0);s64 mx=(1ll<<w)-1;R[rdd]=v<0?0:v>mx?mx:v;return;}
     case 16:case 18:{s64 v=(s32)shift(R[rn],o==18?2:0,lsb,0);s64 mx=(1ll<<w)-1,mn=-(1ll<<w);R[rdd]=v<mn?mn:v>mx?mx:v;return;}
     default:undef(op);}return;}
  case 3:
    if((h&0x0700)==0x0000){ if(h&0x80 && 0)undef(op); }
    if((h&0x0600)==0){ // load/store single
      int sz=h>>5&3;bool L=h>>4&1,sg=h>>8&1;u32 a;bool wb=0;u32 wv=0;
      if(rn==15&&L){a=(R[15]&~3u);a=h>>7&1?a+(l&0xfff):a-(l&0xfff);}
      else if(h>>7&1)a=R[rn]+(l&0xfff);
      else if(l>>11&1){u32 o=l&0xff;bool Pp=l>>10&1,U=l>>9&1,W=l>>8&1;u32 x=U?R[rn]+o:R[rn]-o;a=Pp?x:R[rn];wb=W;wv=x;}
      else a=R[rn]+(R[rm]<<(l>>4&3));
      if(sz==3)undef(op);
      if(L){ if(rt==15&&sz!=2)return; u32 v=rd(a,1<<sz);if(sg)v=sz==0?(u32)(s32)(int8_t)v:(u32)(s32)(int16_t)v;if(wb)R[rn]=wv;ldrw(rt,v);}else{wr(a,R[rt],1<<sz);if(wb)R[rn]=wv;} return;}
    if((h&0x0700)==0x0200){
      if((l&0xf0f0)==0xf000){u32 v=shift(R[rm&15==0?0:rm],h>>5&3,R[rm]&0xff,1);v=shift(R[rn],h>>5&3,R[rm]&0xff,1);R[rdd]=v;if(h&0x10){nz(v);C=sc;}return;}
      if((l&0xf080)==0xf080&&!(h&0x80)){int r=(l>>4&3)*8;u32 v=R[rm];if(r)v=v>>r|v<<(32-r);u32 b=rn==15?0:R[rn];switch(h>>4&7){case 0:v=(s32)(int16_t)v;break;case 1:v&=0xffff;break;case 4:v=(s32)(int8_t)v;break;case 5:v&=0xff;break;default:undef(op);}R[rdd]=b+v;return;}
      if((h&0xffa0)==0xFA80&&(l&0xf0f0)==0xF050){
        int sub=(h>>6)&1, half=(h>>4)&1; u32 a=R[h&15],b=R[l&15],o=0;
        int w=half?16:8; u32 m=(1u<<w)-1;
        for(int k=0;k<32;k+=w){long x=(a>>k)&m,y=(b>>k)&m;long z=sub?x-y:x+y;if(z<0)z=0;if(z>(long)m)z=m;o|=(u32)z<<k;}
        R[(l>>8)&15]=o;return;}
      if((h&0xfff0)==0xFAB0){R[rdd]=R[rm]?__builtin_clz(R[rm]):32;return;}
      if((h&0xfff0)==0xFA90){u32 v=R[rm];switch(l>>4&3){case 0:v=__builtin_bswap32(v);break;case 1:v=(v>>8&0xff00ff)|(v<<8&0xff00ff00);break;case 2:{u32 x=0;for(int i=0;i<32;i++)x|=(v>>i&1)<<(31-i);v=x;break;}default:v=(s32)(int16_t)__builtin_bswap16(v);}R[rdd]=v;return;}
      undef(op);return;}
    if((h&0x0780)==0x0300){int o=h>>4&7,o2=l>>4&3;
      if(o==0){u32 p=R[rn]*R[rm];if(l&0x10)R[rdd]=R[rt]-p;else R[rdd]=(rt==15?0:R[rt])+p;return;}
      if(o==1){s32 a=l&0x20?(int16_t)(R[rn]>>16):(int16_t)R[rn],b=l&0x10?(int16_t)(R[rm]>>16):(int16_t)R[rm];R[rdd]=(rt==15?0:R[rt])+(u32)(a*b);return;}
      if(o==3){s32 b=o2&1?(int16_t)(R[rm]>>16):(int16_t)R[rm];R[rdd]=(rt==15?0:R[rt])+(u32)(((s64)(s32)R[rn]*b)>>16);return;}
      if(o==5){R[rdd]=(rt==15?0:R[rt])+(u32)(((s64)(s32)R[rn]*(s32)R[rm]+(o2&1?0x80000000ll:0))>>32);return;} undef(op);return;}
    if((h&0x0780)==0x0380){int o=h>>4&7;u64 v;cyc+=o==1||o==3?6:0;
      switch(o){case 0:v=(s64)(s32)R[rn]*(s32)R[rm];break;case 2:v=(u64)R[rn]*R[rm];break;case 4:v=(s64)(s32)R[rn]*(s32)R[rm]+((u64)R[rdd]<<32|R[rt]);break;
      case 6:if(l&0x60){v=(u64)R[rn]*R[rm]+R[rdd]+R[rt];}else v=(u64)R[rn]*R[rm]+((u64)R[rdd]<<32|R[rt]);break;
      case 1:if(!R[rm]){static int dz;if(dz++<5)printf("NOTE sdiv by zero pc=%08x\n",curpc);R[rdd]=0;}else R[rdd]=(R[rn]==0x80000000&&R[rm]==~0u)?0x80000000:(u32)((s32)R[rn]/(s32)R[rm]);return;
      case 3:if(!R[rm]){static int dz;if(dz++<5)printf("NOTE udiv by zero pc=%08x\n",curpc);R[rdd]=0;}else R[rdd]=R[rn]/R[rm];return;default:undef(op);return;}
      R[rt]=v;R[rdd]=v>>32;return;}
    undef(op);}
}
static void t16(u32 h){bool S=!itst; int a=h&7,b=h>>3&7,c=h>>6&7;
  /* note: itst has already been advanced; S computed by caller through global */
  extern bool inIT; S=!inIT;
  switch(h>>12){
  case 0:case 1:{int o=h>>11&3;if(o==3){u32 y=h>>10&1?(u32)c:R[c];R[a]=h>>9&1?addc(R[b],~y,1,S):addc(R[b],y,0,S);}else{u32 v=shift(R[b],o,h>>6&31,0);R[a]=v;if(S){nz(v);C=sc;}}return;}
  case 2:case 3:{int d=h>>8&7;u32 i=h&0xff;switch(h>>11&3){case 0:R[d]=i;if(S)nz(i);break;case 1:addc(R[d],~i,1,1);break;case 2:R[d]=addc(R[d],i,0,S);break;default:R[d]=addc(R[d],~i,1,S);}return;}
  case 4: if(h>>11&1){R[h>>8&7]=rd((R[15]+2&~3u)+(h&0xff)*4,4);return;}
    if(h>>10&1){int d=(h&7)|(h>>4&8),m=h>>3&15;u32 mv=m==15?R[15]+2:R[m];switch(h>>8&3){case 0:if(d==15){R[15]=(R[15]+2+mv)&~1u;}else R[d]+=mv;break;case 1:addc(R[d],~mv,1,1);break;case 2:if(d==15)R[15]=mv&~1u;else R[d]=mv;break;default:{u32 t=mv;if(h&0x80)R[14]=R[15]|1;bx(t);}}return;}
    {u32 x=R[a],y=R[b],v=0;bool w=1;switch(h>>6&15){case 0:v=x&y;break;case 1:v=x^y;break;case 2:v=shift(x,0,y&255,1);if(S)C=sc;break;case 3:v=shift(x,1,y&255,1);if(S)C=sc;break;case 4:v=shift(x,2,y&255,1);if(S)C=sc;break;
     case 5:R[a]=addc(x,y,C,S);return;case 6:R[a]=addc(x,~y,C,S);return;case 7:v=shift(x,3,y&255,1);if(S)C=sc;break;case 8:nz(x&y);return;case 9:R[a]=addc(0,~y,1,S);return;case 10:addc(x,~y,1,1);return;case 11:addc(x,y,0,1);return;case 12:v=x|y;break;case 13:v=x*y;break;case 14:v=x&~y;break;default:v=~y;}if(w)R[a]=v;if(S)nz(v);return;}
  case 5:{u32 ad=R[b]+R[c];switch(h>>9&7){case 0:wr(ad,R[a],4);break;case 1:wr(ad,R[a],2);break;case 2:wr(ad,R[a],1);break;case 3:R[a]=(s32)(int8_t)rd(ad,1);break;case 4:R[a]=rd(ad,4);break;case 5:R[a]=rd(ad,2);break;case 6:R[a]=rd(ad,1);break;default:R[a]=(s32)(int16_t)rd(ad,2);}return;}
  case 6:{u32 ad=R[b]+(h>>6&31)*4;if(h>>11&1)R[a]=rd(ad,4);else wr(ad,R[a],4);return;}
  case 7:{u32 ad=R[b]+(h>>6&31);if(h>>11&1)R[a]=rd(ad,1);else wr(ad,R[a],1);return;}
  case 8:{u32 ad=R[b]+(h>>6&31)*2;if(h>>11&1)R[a]=rd(ad,2);else wr(ad,R[a],2);return;}
  case 9:{u32 ad=R[13]+(h&0xff)*4;int d=h>>8&7;if(h>>11&1)R[d]=rd(ad,4);else wr(ad,R[d],4);return;}
  case 10:R[h>>8&7]=(h>>11&1?R[13]:(R[15]+2&~3u))+(h&0xff)*4;return;
  case 11:
    if((h&0xff00)==0xB000){u32 i=(h&0x7f)*4;R[13]=h&0x80?R[13]-i:R[13]+i;return;}
    if((h&0xf500)==0xB100){bool nzb=h>>11&1;if((R[a]==0)!=nzb)R[15]+=2+((h>>9&1)<<6|(h>>3&31)<<1);return;}
    if((h&0xff00)==0xB200){u32 v=R[b];switch(h>>6&3){case 0:v=(s32)(int16_t)v;break;case 1:v=(s32)(int8_t)v;break;case 2:v&=0xffff;break;default:v&=0xff;}R[a]=v;return;}
    if((h&0xfe00)==0xB400){int n=__builtin_popcount(h&0x1ff);u32 s=R[13]-4*n;R[13]=s;for(int i=0;i<8;i++)if(h>>i&1){wr(s,R[i],4);s+=4;}if(h>>8&1)wr(s,R[14],4);cyc+=n;return;}
    if((h&0xfe00)==0xBC00){u32 s=R[13];for(int i=0;i<8;i++)if(h>>i&1){R[i]=rd(s,4);s+=4;}if(h>>8&1){u32 v=rd(s,4);R[13]=s+4;bx(v);}else R[13]=s;return;}
    if((h&0xff00)==0xBA00){u32 v=R[b];switch(h>>6&3){case 0:v=__builtin_bswap32(v);break;case 1:v=(v>>8&0xff00ff)|(v<<8&0xff00ff00);break;case 3:v=(s32)(int16_t)__builtin_bswap16(v);break;}R[a]=v;return;}
    if((h&0xffe0)==0xB660){primask=h>>4&1;return;}
    if((h&0xff00)==0xBF00){if(h&15)itst=h&0xff;return;} undef(h);return;
  case 12:{int n=h>>8&7;u32 ad=R[n];if(ad&3)fault("unaligned multi",ad);bool L=h>>11&1;for(int i=0;i<8;i++)if(h>>i&1){if(L)R[i]=rd(ad,4);else wr(ad,R[i],4);ad+=4;}if(!L||!(h>>n&1))R[n]=ad;return;}
  case 13:{int cc=h>>8&15;if(cc>=14)undef(h);if(cond(cc))R[15]+=2+(s32)(int8_t)(h&0xff)*2;return;}
  case 14:{s32 o=(s32)((h&0x7ff)<<21)>>20;R[15]+=2+o;return;}
  } undef(h);}
bool inIT;
static u32 bps[16];static int nbp;
static void step(void){
  if(tmr1on&&cyc>=tnext){tnext+=72000;pendT=1;}
  if(t14on&&cyc>=t14n){t14n+=periph[0x202C/4]+1;if(periph[0x200C/4]&1)pend14=1;}
  if(rxh!=rxt&&cyc>=nextrx)pendU=1;
  if(!ipsr&&!primask){if(pendT&&nvic>>13&1){pendT=0;enter(29);}else if(pendU&&nvic>>27&1){pendU=0;enter(43);}else if(pend14&&nvic>>19&1){pend14=0;enter(35);}}
  if(P[0].odt>>5&1)litc++;
  u32 pc=R[15];curpc=pc;
  if(pc<BASE||pc>=BASE+flsize){printf("PC out of image %08x lr=%08x\n",pc,R[14]);faults++;exit(4);}
  for(int i=0;i<nbp;i++)if(pc==bps[i])printf("BP %08x r0=%x r1=%x r2=%x r3=%x r4=%x r5=%x lr=%08x t=%.1f\n",pc,R[0],R[1],R[2],R[3],R[4],R[5],R[14],cyc/72000.0);
  u32 h=fl[pc-0x08000000]|fl[pc-0x08000000+1]<<8;bool ex=1;inIT=0;
  if(itst){inIT=1;ex=cond(itst>>4);if((itst&7)==0)itst=0;else itst=(itst&0xe0)|((itst<<1)&0x1f);}
  cyc++;ninst++;
  if((h>>11)>=0x1d){u32 l=fl[pc-0x08000000+2]|fl[pc-0x08000000+3]<<8;R[15]=pc+4;if(ex)t32(h,l);}
  else{R[15]=pc+2;if(ex)t16(h);}
  if(R[13]<minsp)minsp=R[13];
}
static double wall(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000.+t.tv_nsec/1e6;}
static int idle=8; static long cutat;
static void ptyrun(void){ptyact=cyc+72000000ull*20;u64 nx=0,c0=cyc;double w0=wall();while((s64)(cyc-ptyact)<(s64)72000000*idle){if(cutat&&fprog+sfprog>=cutat){puts("CUT");return;}if(cyc>=nx){nx=cyc+36000;u8 t[256];int k=read(ptyfd,t,256);if(k>0){if(rxh==rxt){rxh=rxt=0;nextrx=cyc;}for(int i=0;i<k;i++)rxq[rxt++]=t[i];ptyact=cyc;}else if(rxh==rxt){double d=(cyc-c0)/72000.-(wall()-w0);if(d>1)usleep(500);else if(d<-50){c0=cyc;w0=wall();}}}step();}}
static void run(double ms){u64 e=cyc+(u64)(ms*72000);while(cyc<e)step();}
static void shot(const char*f){FILE*o=fopen(f,"wb");int Sx=4;fprintf(o,"P6\n%d %d\n255\n",160*Sx,97*Sx);for(int y=96;y>=0;y--)for(int k=0;k<Sx;k++)for(int x=0;x<160;x++){u16 v=lcd[y][x];if(idm)v=(v&0x8000?0xf800:0)|(v&0x400?0x7e0:0)|(v&0x10?0x1f:0);u8 r=(v&31)<<3,g=(v>>5&63)<<2,b=(v>>11)<<3;if(getenv("RGB")){u8 t=r;r=b;b=t;}for(int s=0;s<Sx;s++){fputc(r,o);fputc(g,o);fputc(b,o);}}fclose(o);}
static int kidx(const char*k){static const char*n[]={"MENU","1","4","7","UP","2","5","8","DOWN","3","6","9","EXIT","*","0","#"};for(int i=0;i<16;i++)if(!strcmp(n[i],k))return i;return -1;}
int main(int c,char**v){ // emu fw.bin spi.bin  < script
  FILE*f=fopen(v[1],"rb");flsize=fread(fl+0x1400,1,59*1024,f);fclose(f);f=fopen(v[2],"rb");if(fread(sf,1,sizeof sf,f)<sizeof sf)puts("short spi");fclose(f);if(getenv("LDR")){ldr=1;BASE=0x08000000;f=fopen(getenv("LDR"),"rb");if(fread(fl,1,5120,f)!=5120)return 9;fclose(f);flsize=65536;}
  setvbuf(stdout,0,_IOLBF,0);reset();char ln[512];
  while(fgets(ln,sizeof ln,stdin)){char a[8][64];int n=sscanf(ln,"%63s %63s %63s %63s %63s %63s",a[0],a[1],a[2],a[3],a[4],a[5]);if(n<1||a[0][0]=='/')continue;
    if(!strcmp(a[0],"run"))run(atof(a[1]));
    else if(!strcmp(a[0],"key")){double m=n>2?atof(a[2]):60;if(!strcmp(a[1],"S1")){s1=1;run(m);s1=0;}else if(!strcmp(a[1],"S2")){s2=1;run(m);s2=0;}else if(!strcmp(a[1],"PTT")){ptt=1;run(m);ptt=0;}else{int k=kidx(a[1]);if(k<0){puts("badkey");continue;}keys|=1<<k;run(m);keys=0;}run(n>3?atof(a[3]):250);}
    else if(!strcmp(a[0],"shot"))shot(a[1]);
    else if(!strcmp(a[0],"sig")){sig[nsig++]=(Sig){atoi(a[1]),atoi(a[2]),n>3?(int)strtoul(a[3],0,0):0,n>4?atoi(a[4]):400};}
    else if(!strcmp(a[0],"nosig"))nsig=0; else if(!strcmp(a[0],"noise"))noise=atoi(a[1]); else if(!strcmp(a[0],"jit"))jit=atoi(a[1]); else if(!strcmp(a[0],"adc"))adc=atoi(a[1]);
    else if(!strcmp(a[0],"bklog"))bklog=atoi(a[1]); else if(!strcmp(a[0],"bp"))bps[nbp++]=strtoul(a[1],0,16);else if(!strcmp(a[0],"nobp"))nbp=0;
    else if(!strcmp(a[0],"watch"))watch=strtoul(a[1],0,16);
    else if(!strcmp(a[0],"setreg"))bk[strtoul(a[1],0,16)]=strtoul(a[2],0,16);
    else if(!strcmp(a[0],"reg")){int r=strtoul(a[1],0,16);printf("bk[%02x]=%04x\n",r,bk[r]);}
    else if(!strcmp(a[0],"poke")){u32 p=strtoul(a[1],0,16);ram[p-0x20000000]=strtoul(a[2],0,16);}
    else if(!strcmp(a[0],"peek")){u32 p=strtoul(a[1],0,16);int k=atoi(a[2]);printf("%08x:",p);for(int i=0;i<k;i++)printf(" %02x",p>=0x20000000?ram[p-0x20000000+i]:fl[p-0x08000000+i]);puts("");}
    else if(!strcmp(a[0],"speek")){u32 p=strtoul(a[1],0,16);int k=atoi(a[2]);printf("sf %06x:",p);for(int i=0;i<k;i++)printf(" %02x",sf[p+i]);puts("");}
    else if(!strcmp(a[0],"spoke")){u32 p=strtoul(a[1],0,16);sf[p]=strtoul(a[2],0,16);}
    else if(!strcmp(a[0],"tuned"))printf("tuned=%u mod_af=%04x t=%.1fms leds=%x pa=%04x tx30=%04x spk=%d\n",tuned(),bk[0x47],cyc/72000.0,(P[0].odt>>13)&3,bk[0x36],bk[0x30],P[0].odt>>1&1);
    else if(!strcmp(a[0],"reset")){reset();}
    else if(!strcmp(a[0],"tx")){FILE*t=fopen(a[1],"rb");int k;while((k=fgetc(t))!=EOF)rxq[rxt++]=k;fclose(t);}
    else if(!strcmp(a[0],"rxsave")){FILE*t=fopen(a[1],"wb");fwrite(txbuf,1,txn,t);fclose(t);printf("uart out %ld bytes\n",txn);txn=0;}
    else if(!strcmp(a[0],"savesf")){FILE*t=fopen(a[1],"wb");fwrite(sf,1,sizeof sf,t);fclose(t);}
    else if(!strcmp(a[0],"lit")){printf("lit %.2f%% idle-colors %d\n",100.0*(litc-lit0)/(cyc-litt),idm);lit0=litc;litt=cyc;}
    else if(!strcmp(a[0],"stat"))printf("t=%.1fms inst=%ld faults=%d minsp=%08x erase=%ld prog=%ld pix=%u pc=%08x lit=%d\n",cyc/72000.0,ninst,faults,minsp,sferase,sfprog,lpix,R[15],P[0].odt>>5&1);
    else if(!strcmp(a[0],"pty")){ptyfd=posix_openpt(O_RDWR|O_NOCTTY|O_NONBLOCK);grantpt(ptyfd);unlockpt(ptyfd);int q=open(ptsname(ptyfd),O_RDWR|O_NOCTTY);struct termios t;tcgetattr(q,&t);cfmakeraw(&t);tcsetattr(q,TCSANOW,&t);FILE*z=fopen("pty.name","w");fputs(ptsname(ptyfd),z);fclose(z);ptyrun();close(ptyfd);ptyfd=-1;}
    else if(!strcmp(a[0],"pttd"))ptt=atoi(a[1]);else if(!strcmp(a[0],"idle"))idle=atoi(a[1]);else if(!strcmp(a[0],"cutat"))cutat=atol(a[1]);else if(!strcmp(a[0],"side")){s1=s2=atoi(a[1]);}
    else if(!strcmp(a[0],"savefl")){FILE*t=fopen(a[1],"wb");fwrite(fl,1,sizeof fl,t);fclose(t);printf("flash prog %ld erase %ld\n",fprog,ferase);}
    else if(!strcmp(a[0],"mic"))micv=atoi(a[1]); else if(!strcmp(a[0],"fmlog"))fmlog=atoi(a[1]); else if(!strcmp(a[0],"fmdead"))fmdead=atoi(a[1]); else if(!strcmp(a[0],"fmmin")){printf("FM shortest clock phase %.2f us\n",fmmin);}
    else if(!strcmp(a[0],"echo"))printf("%s",ln+5); else printf("?? %s",ln);
  } return faults?2:0;}
