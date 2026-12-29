#define _GNU_SOURCE
#include <fcntl.h>
#include <unistd.h>
#include <termios.h>
#include <stdlib.h>
// AT32F423 (Cortex-M4F) + RT-4D board emulator for testing KITSUNE builds.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
typedef uint32_t u32; typedef uint16_t u16; typedef uint8_t u8; typedef int32_t s32; typedef uint64_t u64; typedef int64_t s64;
#define BASE 0x08002800u
#ifndef HZ
#define HZ 24000000ull
#endif
#define RAMSZ 0xC000u
static u8 fl[0x40000], ram[RAMSZ], *sf; static u32 R[16]; static bool N,Z,C,V; static u8 itst; static int ipsr; static bool primask; static u32 basepri,control,psp,msp;
static u32 S[32],fpscr; static u64 cyc; static u32 flsize; static int faults; static u32 curpc; static long ninst; static int resets;
static u32 per[0x40000/4]; static u32 iser[4],ipend[4]; static u8 ipr[128]; static u32 shpr[3]; static bool pendsv,pendst; static u32 vtor;
static bool stk_en,stk_int,stk_flag; static u32 stk_load; static int stk_div=1; static u64 stk_t0; static u64 dwt0; static u64 wdt_at; static bool wdt_on; static bool sleeping;
typedef struct{u32 odt;}Port; static Port P[8]; static bool verbose;
static double ms(void){return cyc*1000.0/HZ;}
static void fault(const char*m,u32 a){ if(faults++<25) printf("FAULT %s addr=%08x pc=%08x lr=%08x ipsr=%d t=%.1fms\n",m,a,curpc,R[14],ipsr,ms()); }
void reset(const char*why);
static int bbslow;static bool bbown;static long busbad;static u64 bbboot;static int bbauto=1,bbrssi=60; static bool bblog;
/* LCD ST7567 */
static u8 lcd[8][132]; static int lpg,lcol,lb; static u8 lsh; static bool lon,linv; static long ldat;
static void lcdbyte(u8 b,int dc){ if(dc){if(lcol<132)lcd[lpg&7][lcol]=b;lcol++;ldat++;return;} if((b&0xf0)==0xb0)lpg=b&15;else if((b&0xf0)==0x10)lcol=(lcol&15)|(b&15)<<4;else if((b&0xf0)==0)lcol=(lcol&0xf0)|(b&15);else if((b&0xfe)==0xae)lon=b&1;else if((b&0xfe)==0xa6)linv=b&1;}
/* BK4819 */
static u16 bk[128]; static int bkn; static u32 bksh; static u8 bkaddr; static u16 bkout; static bool bksda,bklog; static long bkw;
typedef struct{u32 f;int rssi,bw;}Sig; static Sig sig[32]; static int nsig; static int noise=60,n65=90,n63=120;
static u32 tuned(void){return (u32)bk[0x38]|((u32)bk[0x39]<<16);}
static Sig*cur(void){u32 f=tuned();for(int i=0;i<nsig;i++)if(abs((int)(f-sig[i].f))<=sig[i].bw)return &sig[i];return 0;}
static int tonebits;
/* "settle MS": the meter comes to rest after tuning, from above. "spikes N": every Nth reading of the noise is a crackle */
static double settau,tunoff; static u64 tunat; static int spikes;
static u16 bkread(int r){Sig*x=cur(); if(r==0x67){double v=x?x->rssi:noise+(cyc>>17)%5; if(!x&&spikes&&rand()%spikes==0)v+=60; if(settau>0)v+=tunoff*exp(-((double)(cyc-tunat)*1000/HZ)/settau); return v>511?511:v;} int en=x?10:n65,eg=x?5:n63; if(r==0x65)return en; if(r==0x63)return eg; if(r==0x0c){static bool op;int es=x?x->rssi:noise; if(!op)op=es>=(bk[0x78]>>8)&&en<=(bk[0x4f]&127)&&eg<=(bk[0x4e]&255); else op=!(es<(bk[0x78]&255)||en>(bk[0x4f]>>8&127)||eg>(bk[0x4d]&255)); return op?2|(tonebits):0;} if(r==0)return bk[0]; return bk[r];}
static long airon;static bool airq;
static void air(void){bool t=(bk[0x30]&0x0002)&&(bk[0x30]&8);if(t!=airq){airq=t;airon++;printf("AIR %s f=%u r30=%04x t=%.1f\n",t?"ON":"off",tuned(),bk[0x30],ms());}}
static void bkset(int r,u16 v){bk[r]=v;if(r==0x30&&v>>15){tunat=cyc;tunoff=60+rand()%40;}if(r==0&&(v>>15))memset(bk+1,0,sizeof bk-2);air();}
static void bkedge(int sda){bkn++; if(bkn<=8){bksh=bksh<<1|sda;if(bkn==8){bkaddr=bksh;if(bkaddr&0x80)bkout=bkread(bkaddr&0x7f);bksh=0;}} else if(bkaddr&0x80){int k=bkn-9;if(k<16)bksda=(bkout>>(15-k))&1;} else{bksh=bksh<<1|sda;if(bkn==24){bkset(bkaddr&0x7f,bksh);bkw++;if(bklog)printf("BK %02x=%04x t=%.1f\n",bkaddr,bksh&0xffff,ms());}}}
/* SPI NOR, 16 MB */
static int sfn,sfpn; static u8 sfcmd,sfsh,sfout; static u32 sfaddr; static bool sfwel,sfso; static u8 sfpg[256]; static long sferase,sfprog; static u32 wlo=~0u,whi; static bool sflog;
static void sftouch(u32 a,u32 n){if(a<wlo)wlo=a;if(a+n>whi)whi=a+n;}
static void sfedge(int b){int bit=sfn&7,byte=sfn>>3; if(byte>0){if(bit==0){sfout=0xff;if(sfcmd==5)sfout=sfwel?2:0;else if(sfcmd==3&&byte>=4)sfout=sf[(sfaddr+byte-4)&0xffffff];else if(sfcmd==0x9f){static const u8 id[3]={0x85,0x20,0x18};sfout=byte<=3?id[byte-1]:0;}}sfso=(sfout>>(7-bit))&1;} sfsh=sfsh<<1|b;sfn++; if(!(sfn&7)){byte=(sfn>>3)-1;if(byte==0){sfcmd=sfsh;sfaddr=0;sfpn=0;if(sfcmd==6)sfwel=1;}else if(byte<=3)sfaddr=sfaddr<<8|sfsh;else if(sfcmd==2&&sfpn<256)sfpg[sfpn++]=sfsh;}}
static void sfend(void){if(sfcmd==0x20&&sfn>=32){if(!sfwel)fault("erase without WEL",sfaddr);if(sflog)printf("SF erase %06x\n",sfaddr);memset(sf+(sfaddr&0xfff000),0xff,4096);sftouch(sfaddr&0xfff000,4096);sferase++;sfwel=0;} else if(sfn>=8&&(sfcmd==0xd8||sfcmd==0xc7||sfcmd==0x60||sfcmd==0x52||sfcmd==0x01||sfcmd==0x31))fault("dangerous flash command",sfcmd);
 if(sfcmd==2&&sfpn){u32 pg=sfaddr&0xffff00;for(int i=0;i<sfpn;i++)sf[pg|((sfaddr+i)&0xff)]&=sfpg[i];sftouch(sfaddr,sfpn);sfprog++;sfwel=0;}sfn=0;sfcmd=0;}
static u32 modc(void);
/* BK1080: SCL PC13, SDA PC14. Stations by 100 kHz channel from 87.5; "fmst CH" adds one, "fmclk N" the clock word it needs */
static u16 fmr[64]; static int fmst[16],fmstn,fmneed=0x3197; static bool fmlog; static int ib=-1,iby; static u8 ish; static bool isda=1,ird; static u8 ireg; static u16 iout,iin; static bool iack;
static u16 fmrd(int r){int ch=fmr[3]&0x3ff; bool st=0; if(fmr[0x10]==fmneed)for(int i=0;i<fmstn;i++)st|=fmst[i]==ch; if(r==0x0a)return 0x4000|(st?0x100|45:0x1000|6); if(r==7)return st?(3<<4|9):(0x700<<4); if(r==1)return 0x1080; return fmr[r&63];}
static double fmoff=0; static u32 podt2(void); static bool fmsda(void){return isda||(podt2()>>15&1);}
static void fmbus(u32 n,bool sdaout){static bool so=1; bool sn=n>>13&1; static bool ld=1; bool d=sdaout?(n>>14&1):1; if(so&&sn&&ld&&!d){ib=0;iby=0;isda=1;ird=0;} else if(so&&sn&&!ld&&d){ib=-1;isda=1;} ld=d; bool po=so; so=sn; if(ib<0)return;
 if(!po&&sn){ if(ib<8){ish=ish<<1|(d&&isda);ib++;} else {ib=9; if(ird&&iby>=2&&d)ib=-1;} }
 else if(po&&!sn){ if(ib==8){ if(iby==0)iack=ish==0x80; else if(iby==1){ireg=ish>>1;ird=ish&1;iout=fmrd(ireg);} else if(!ird){iin=iin<<8|ish; if(iby>=3&&(iby&1)){int ireg_=ireg+(iby-3)/2;fmr[ireg_&63]=iin; if(fmlog)printf("FM %02x=%04x t=%.1f\n",ireg_,iin,ms()); if(ireg_==3&&fmlog&&(iin>>15))printf("FM tune %.1f\n",87.5+(iin&0x3ff)/10.0);}} isda=!(iack&&(!ird||iby<2)); }
  else if(ib==9){ib=0;iby++;isda=1;} if(ird&&iby>=2&&ib<8)isda=iout>>(15-((iby-2)*8+ib))&1; }}
static u32 keys; static bool ptt; static int adc=1400;
static void gpio(int p,u32 nv){if(p==2)fmbus(nv,modc()==1);if(p==1&&bblog&&((P[1].odt^nv)>>1&1))printf("PB1=%d t=%.1f\n",nv>>1&1,ms());u32 o=P[p].odt,r=nv&~o,f=o&~nv;P[p].odt=nv;
 if(p==0&&(f>>15&1))lb=0;
 if(p==1&&(r>>1&1)){bbboot=cyc+HZ*3/2;} if(p==1&&(f>>1&1)){bbboot=0;bbown=0;}
 if(p==1){ if((r>>3&1)&&!(P[0].odt>>15&1)){lsh=lsh<<1|(nv>>5&1);if(++lb==8){lb=0;lcdbyte(lsh,nv>>4&1);}}
  if(f>>12&1){sfn=0;sfcmd=0;} if(r>>12&1)sfend(); if((r>>13&1)&&!(nv>>12&1))sfedge(nv>>15&1);
  if(f>>8&1){bkn=0;bksh=0;} if((r>>9&1)&&!(nv>>8&1))bkedge(nv>>7&1);}}
/* matrix: cols PA0 PA1 PF0 PB0 driven low; rows PF1 PA8 PA9 PB11. key bit = col*4+row; 16..18 direct to rows 0..2 */
static bool uartlow(void);
static u32 gpioin(int p){bool low[4]={!(P[0].odt&1),!(P[0].odt>>1&1),!(P[5].odt&1),!(P[1].odt&1)},row[4]={0};for(int c=0;c<4;c++)if(low[c])for(int r=0;r<4;r++)if(keys>>(c*4+r)&1)row[r]=1;for(int r=0;r<3;r++)if(keys>>(16+r)&1)row[r]=1;
 u32 v=P[p].odt; if(p==0){v&=~0x1300u;if(!row[1])v|=1<<8;if(!row[2])v|=1<<9;if(!ptt&&!uartlow())v|=1<<12;} if(p==1){v&=~0x4880u;if(!row[3])v|=1<<11;if(bksda)v|=1<<7;if(sfso)v|=1<<14;} if(p==2){if(modc()!=1)v=(v&~0x4000u)|(fmsda()?0x4000:0);} if(p==5){v&=~2u;if(!row[0])v|=2;} return v;}
/* HF6853 on USART3: ack every 0x68 frame as the project's contract mock does */
static int ptyfd=-1; static u64 ptyact;
static u8 bbf[2048]; static int bbn; static u8 q3[4096],q6[65536]; static int q3h,q3t,q6h,q6t; static u64 n3,n6; static bool bbdead; static long bbframes; static u8 tx6[65536]; static int tx6n;

static u16 csum(u8*b,int n){u32 s=0;for(int i=0;i<n;i+=2){u32 w=(i==4?0xffff:(b[i]<<8|(i+1<n?b[i+1]:0)));s+=w;}while(s>>16)s=(s&0xffff)+(s>>16);return ~s;}
static void q3put(const u8*b,int n){for(int i=0;i<n;i++){q3[q3t++&4095]=b[i];}if(n3<cyc)n3=cyc+((bbslow&2)?HZ/25:HZ/500);}
static void bbreply(u8 c,u8 a,u8 b2,const u8*pl,int n){u8 f[300]={0x68,c,a,b2,0,0,n>>8,n};memcpy(f+8,pl,n);f[8+n]=0x10;u16 k=csum(f,n+9);f[4]=k>>8;f[5]=k;q3put(f,n+9);}
static void bbbyte(u8 b){if(bbn==0&&b!=0x68)return;if(bbn<2048)bbf[bbn++]=b;if(bbn>=8){int n=bbf[6]<<8|bbf[7];if(n>1200){bbn=0;return;}if(bbn==n+9){bbframes++;if(!bbdead&&bbf[1]==0x42)bbown=0;if(!bbdead&&bbf[1]==0x3e)bbown=1;if(bblog){printf("BB>");for(int i=0;i<bbn&&i<200;i++)printf(" %02x",bbf[i]);printf(" t=%.1f\n",ms());}
  if(!bbdead){u8 c=bbf[1],pl[8]={0};if(c==6&&bbown){bkset(0x30,bbf[3]==1?0xC1FE:0xBFF1);}if(c==0x05){pl[0]=bbrssi;pl[1]=60;bbreply(c,0,0,pl,2);}else if(c==0x25){memcpy(pl,"\x01\x02\x00\x24",4);bbreply(c,0,0,pl,4);}else{if(c==0x3e)bbreply(c,0x3f,0,pl,0);else if(!(bbslow&1&&c==6))bbreply(c,0,(bbslow&4&&c==6&&bbf[3]==1)?0x05:0,pl,0);if(bbauto&&c==6&&bbf[3]==1)bbreply(6,2,0x61,bbf+8,n);if(bbauto&&c==6&&bbf[3]==0xff)bbreply(6,2,0x62,pl,0);}}bbn=0;}}}

static u8 sprx;static bool sprdy; static void spx(u8 b){sprx=0;if(!(P[1].odt>>12&1))for(int i=7;i>=0;i--){sfedge(b>>i&1);sprx=sprx<<1|sfso;}sprdy=1;}
static u32*pp(u32 a){return a>=0x40020000&&a<0x40028000?&per[0x18000/4+(a-0x40020000)/4]:&per[((a-0x40000000)&0x17fff)/4];}
static u32 podt2(void){return P[2].odt;}
static u32 modc(void){return *pp(0x40020800)>>28&3;}
static u32 pr(u32 a){
 if(a>=0x40020000&&a<0x40022000){int p=(a-0x40020000)>>10;u32 o=a&0x3ff;if(o==0x10)return gpioin(p);if(o==0x14)return P[p].odt;return *pp(a);}
 if(a==0xE0001004)return cyc-dwt0; if(a==0xE0001000)return 1|(4u<<28); if(a==0xE000EDFC)return 1u<<24;
 if(a==0xE000E010){if(stk_en&&(cyc-stk_t0)/stk_div>=stk_load)stk_flag=1;u32 v=(stk_en?1:0)|(stk_int?2:0)|(stk_div==1?4:0)|(stk_flag?0x10000:0);stk_flag=0;return v;} if(a==0xE000E014)return stk_load; if(a==0xE000E018)return stk_load-((cyc-stk_t0)/stk_div)%(stk_load+1);
 if(a==0xE000ED00)return 0x410FC241; if(a==0xE000ED04)return ipsr|(pendsv?1u<<28:0); if(a==0xE000ED08)return vtor; if(a==0xE000ED88)return 0xf00000; if(a==0xE000EF34)return per[0]&0?0:0xC0000000;
 if(a>=0xE000ED18&&a<0xE000ED24)return shpr[(a-0xE000ED18)/4]; if(a>=0xE000E100&&a<0xE000E110)return iser[(a>>2)&3]; if(a>=0xE000E400&&a<0xE000E480){u32 i=a-0xE000E400;return ipr[i]|ipr[i+1]<<8|ipr[i+2]<<16|(u32)ipr[i+3]<<24;} if(a>=0xE0000000)return 0;
 if(a>=0x40000000&&a<0x40030000){u32 v=*pp(a);
  if(a==0x40023800)return v|(v&1)<<1|(v>>24&1)<<25|(v>>16&1)<<17; if(a==0x40023874)return v|(v&1)<<1; if(a==0x40023808)return (v&~0xcu)|((v&3)<<2);
  if(a==0x40003808)return 2|sprdy; if(a==0x4000380C){sprdy=0;return sprx;}
  if(a==0x40004800)return 0xC0|(q3h!=q3t&&cyc>=n3?0x20:0); if(a==0x40011400)return 0xC0|(q6h!=q6t&&cyc>=n6?0x20:0);
  if(a==0x40004804){u8 b=q3[q3h&4095];if(q3h!=q3t)q3h++;n3=cyc+HZ/11520;return b;} if(a==0x40011404){u8 b=q6[q6h&65535];if(q6h!=q6t){q6h++;n6=cyc+HZ/11520;}return b;}
  if(a==0x40012000)return v|0x42; if(a==0x40012008)return v&~((1u<<2)|(1u<<3)); if(a==0x4001204C)return adc; return v;}
 fault("read",a);return 0;}
static bool adcirq;
#undef PER
#define PER(a) (*pp(a))
static void pw(u32 a,u32 v){
 if(a>=0x40020000&&a<0x40022000){int p=(a-0x40020000)>>10;u32 o=a&0x3ff;if(o==0x14)gpio(p,v&0xffff);else if(o==0x18)gpio(p,(P[p].odt&~(v>>16))|(v&0xffff));else if(o==0x28)gpio(p,P[p].odt&~v);else if(o==0x2c)gpio(p,P[p].odt^(v&0xffff));else{*pp(a)=v;if(a==0x40020800)fmbus(P[2].odt,(v>>28&3)==1);}return;}
 if(a==0xE000E010){bool e=v&1;stk_div=(v&4)?1:8;if(e&&!stk_en)stk_t0=cyc;stk_en=e;stk_int=v>>1&1;return;} if(a==0xE000E014){stk_load=v&0xffffff;return;} if(a==0xE000E018){stk_t0=cyc;return;}
 if(a==0xE000ED08){vtor=v;return;} if(a==0xE000ED04){if(v>>28&1)pendsv=1;if(v>>27&1)pendsv=0;if(v>>26&1)pendst=1;if(v>>25&1)pendst=0;return;} if(a==0xE000ED0C){if((v>>16)==0x5fa&&(v&4))reset("software");return;}
 if(a>=0xE000ED18&&a<0xE000ED24){shpr[(a-0xE000ED18)/4]=v;return;} if(a>=0xE000E100&&a<0xE000E110){iser[(a>>2)&3]|=v;return;} if(a>=0xE000E180&&a<0xE000E190){iser[(a>>2)&3]&=~v;return;} if(a>=0xE000E200&&a<0xE000E210){ipend[(a>>2)&3]|=v;return;} if(a>=0xE000E280&&a<0xE000E290){ipend[(a>>2)&3]&=~v;return;}
 if(a>=0xE000E400&&a<0xE000E480){u32 i=a-0xE000E400;for(int k=0;k<4;k++)ipr[i+k]=v>>(8*k);return;} if(a==0xE0001004){dwt0=cyc-v;return;} if(a>=0xE0000000)return;
 if(a>=0x40000000&&a<0x40030000){
  if(a==0x40003000){if((v&0xffff)==0xCCCC)wdt_on=1;if((v&0xffff)==0xAAAA||(v&0xffff)==0xCCCC)wdt_at=cyc+5*HZ;return;}
  if(a==0x4000300C)return; if(a==0x4000380C){spx(v);return;} if(a==0x40004804){bbbyte(v);return;} if(a==0x40011404){if(ptyfd>=0){u8 c=v;if(write(ptyfd,&c,1)){}ptyact=cyc;}else if(tx6n<65536)tx6[tx6n++]=v;return;} if(a==0x40012008&&(v>>30&1)){u32 m=PER(0x40026014);if(PER(0x40026008)&1&&m-0x20000000<RAMSZ){ram[m-0x20000000]=adc;ram[m-0x20000000+1]=adc>>8;}PER(0x40012000)|=0x20;adcirq=1;}
  if(a==0x40012000||(a&~0x10000)==0x40000010){*pp(a)&=v;return;} *pp(a)=v;return;}
 fault("write",a);}
static inline u32 rd(u32 a,int n){u8*p;if(a-0x20000000<RAMSZ)p=ram+(a-0x20000000);else if(a-0x08000000<0x40000){if(a<BASE)fault("read of loader",a);p=fl+(a-0x08000000);}else if(a-0x1FFFF000<0x1000)return 0x01000100;else{u32 v=pr(a&~3);v>>=8*(a&3);return n==1?v&0xff:n==2?v&0xffff:v;}return n==1?p[0]:n==2?p[0]|p[1]<<8:(u32)p[0]|p[1]<<8|p[2]<<16|(u32)p[3]<<24;}
static u32 watch;
static inline void wr(u32 a,u32 v,int n){if(watch&&a<=watch&&a+n>watch)printf("WATCH %08x=%x pc=%08x t=%.1f\n",a,v,curpc,ms());if(a-0x20000000<RAMSZ){u8*p=ram+(a-0x20000000);p[0]=v;if(n>1)p[1]=v>>8;if(n>2){p[2]=v>>16;p[3]=v>>24;}return;}if(a<0x10000000){fault("write to flash/null",a);return;}
 if(n<4){bool io=(a>=0x40020000&&a<0x40022000&&((a&0x3ff)>=0x18))||a==0x40004804||a==0x4000380C||a==0x40011404;u32 o=io?0:(a>=0xE000E400&&a<0xE000E480)||a>=0xE000ED00||1?pr(a&~3):0;u32 m=(n==1?0xffu:0xffffu)<<(8*(a&3));v=(o&~m)|((v<<(8*(a&3)))&m);}pw(a&~3,v);}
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
static u32 GEf;
static void undef(u32 op){printf("UNDEF %08x pc=%08x lr=%08x\n",op,curpc,R[14]);faults++;exit(3);}

static int prio(int e){return e==11?shpr[1]>>24:e==14?(shpr[2]>>16)&255:e==15?shpr[2]>>24:e>=16?ipr[e-16]:0;}
static int act[32],nact;
static void setsp(void){ if(!ipsr&&(control&2))psp=R[13];else msp=R[13]; }
static void getsp(void){ R[13]=(!ipsr&&(control&2))?psp:msp; }
static void excret(u32 v){setsp();if(v&8)fault("bad EXC_RETURN base",v);}
static void doret(u32 v){ msp=R[13]; if(nact)nact--; int prev=nact?act[nact-1]:0; bool toP=v>>2&1; u32 sp=toP?psp:msp; if(sp&3)fault("unaligned exc frame",sp);
 R[0]=rd(sp,4);R[1]=rd(sp+4,4);R[2]=rd(sp+8,4);R[3]=rd(sp+12,4);R[12]=rd(sp+16,4);R[14]=rd(sp+20,4);u32 pc=rd(sp+24,4),x=rd(sp+28,4);sp+=32;
 if(!(v&0x10)){for(int i=0;i<16;i++)S[i]=rd(sp+4*i,4);fpscr=rd(sp+64,4);sp+=72;control|=4;}else control&=~4u; if(x>>9&1)sp+=4;
 N=x>>31;Z=x>>30&1;C=x>>29&1;V=x>>28&1;itst=(x>>25&3)|((x>>10&0x3f)<<2);R[15]=pc&~1u; if(toP){psp=sp;control|=2;}else{msp=sp;if((v&15)==9)control&=~2u;} ipsr=(v&8)?0:prev; if((v&8)&&nact)fault("thread return while nested",v); getsp(); }
static void bx(u32 v){if((v&0xffffff00)==0xffffff00){doret(v);return;}if(!(v&1))fault("bx to ARM",v);R[15]=v&~1u;}
static void enter(int e){ bool thr=!ipsr,useP=thr&&(control&2); u32 sp=R[13]; bool fp=control>>2&1; u32 x=(u32)N<<31|(u32)Z<<30|(u32)C<<29|(u32)V<<28|(itst&3)<<25|(itst>>2)<<10|ipsr|1u<<24; if(sp&4){x|=1<<9;sp-=4;}
 if(fp){sp-=72;for(int i=0;i<16;i++)wr(sp+4*i,S[i],4);wr(sp+64,fpscr,4);} sp-=32;wr(sp,R[0],4);wr(sp+4,R[1],4);wr(sp+8,R[2],4);wr(sp+12,R[3],4);wr(sp+16,R[12],4);wr(sp+20,R[14],4);wr(sp+24,R[15],4);wr(sp+28,x,4);
 if(useP)psp=sp;else msp=sp; R[14]=0xffffffe1|(fp?0:0x10)|(thr?8:0)|(useP?4:0); control&=~4u; ipsr=e;act[nact++]=e;itst=0;R[13]=msp;R[15]=rd(vtor+e*4,4)&~1u; }
void reset(const char*why){printf("RESET (%s) t=%.1fms pc=%08x lr=%08x\n",why,ms(),curpc,R[14]);resets++;memset(ram,0xA5,!strcmp(why,"power cut")?RAMSZ:RAMSZ-272);memset(per,0,sizeof per);per[(0x18000+0x3800)/4]=1;P[1].odt=0;memset(P,0,sizeof P);memset(iser,0,sizeof iser);memset(ipend,0,sizeof ipend);primask=0;basepri=0;control=0;ipsr=0;nact=0;itst=0;stk_en=0;pendsv=pendst=0;wdt_on=0;vtor=BASE;R[13]=msp=rd(BASE,4);R[15]=rd(BASE+4,4)&~1u;R[14]=~0u;if(!strcmp(why,"power cut")||!strcmp(why,"power on"))memset(bk,0,sizeof bk);bbown=0;bbboot=0;bbn=0;q3h=q3t=0;sleeping=0;}
static float F(int i){float f;memcpy(&f,&S[i],4);return f;} static void SF(int i,float f){memcpy(&S[i],&f,4);}
static void vfp(u32 h,u32 l){ u32 op=h<<16|l; control|=4; bool dbl=l>>8&1; int D=h>>6&1,vd=l>>12&15,vn=h&15,Nn=l>>7&1,M=l>>5&1,vm=l&15; int sd=vd<<1|D,sn=vn<<1|Nn,sm=vm<<1|M; int dd=D<<4|vd;
 if((h&0xfe00)==0xec00){ bool Pp=h>>8&1,U=h>>7&1,W=h>>5&1,L=h>>4&1; int rn=h&15,rt=l>>12; u32 im=(l&0xff)*4;
  if(!Pp&&!U&&!W&&D){ int rt2=rn; if(dbl){int m=(M<<4|vm)*2;if(L){R[rt]=S[m];R[rt2]=S[m+1];}else{S[m]=R[rt];S[m+1]=R[rt2];}}else{if(L){R[rt]=S[sm];R[rt2]=S[sm+1];}else{S[sm]=R[rt];S[sm+1]=R[rt2];}}return;}
  if(Pp&&!W){u32 b=rn==15?R[15]&~3u:R[rn];u32 a=U?b+im:b-im;int d=dbl?dd*2:sd,n=dbl?2:1;if(a&3)fault("unaligned vldr",a);for(int i=0;i<n;i++)if(L)S[d+i]=rd(a+4*i,4);else wr(a+4*i,S[d+i],4);return;}
  {int n=l&0xff,d=dbl?dd*2:sd;u32 a=Pp?R[rn]-im:R[rn];u32 wb=Pp?a:a+im;if(a&3)fault("unaligned vldm",a);for(int i=0;i<n&&d+i<32;i++)if(L)S[d+i]=rd(a+4*i,4);else wr(a+4*i,S[d+i],4);if(W)R[rn]=wb;return;}}
 if((l&0x10)){ if((h&0xffe0)==0xee00&&!dbl){if(h>>4&1)R[l>>12]=S[sn];else S[sn]=R[l>>12];return;} if((h&0xff80)==0xee00&&dbl){int d=((Nn<<4|vn)*2)+(h>>5&1);if(h>>4&1)R[l>>12]=S[d];else S[d]=R[l>>12];return;} if((op&0xfff00fff)==0xeef00a10||(h==0xeef1)){if((l>>12)==15){N=fpscr>>31;Z=fpscr>>30&1;C=fpscr>>29&1;V=fpscr>>28&1;}else R[l>>12]=fpscr;return;} if(h==0xeee1){fpscr=R[l>>12];return;} undef(op);return;}
 if(dbl){undef(op);return;} int o=(h>>4&0xb); bool o6=l>>6&1; float a=F(sn),b=F(sm);
 if((h&0xff80)==0xfe00){bool r;switch(h>>4&3){case 0:r=Z;break;case 1:r=V;break;case 2:r=N==V;break;default:r=!Z&&N==V;}SF(sd,r?a:b);return;} if((h&0xffb0)==0xfe80){SF(sd,o6?fminf(a,b):fmaxf(a,b));return;}
 switch(o){case 0:SF(sd,o6?F(sd)-a*b:F(sd)+a*b);return;case 1:SF(sd,o6?-F(sd)-a*b:-F(sd)+a*b);return;case 2:SF(sd,o6?-(a*b):a*b);return;case 3:SF(sd,o6?a-b:a+b);return;case 8:if(o6)undef(op);SF(sd,a/b);return;case 9:SF(sd,o6?fmaf(-(-a),b,-F(sd))*1.0f:fmaf(-a,b,-F(sd)));if(o6)SF(sd,-fmaf(a,b,F(sd))+0*0);return;case 10:SF(sd,o6?fmaf(-a,b,F(sd)):fmaf(a,b,F(sd)));return;
 case 11:{ if(!o6){u32 i=(h&15)<<4|(l&15);u32 v=(i>>7)<<31|((i>>6&1)?0x3e000000u:0x40000000u)|(i&0x3f)<<19;S[sd]=v;return;} int x=h&15;bool t=l>>7&1; switch(x){case 0:S[sd]=t?S[sm]&0x7fffffff:S[sm];return;case 1:if(t)SF(sd,sqrtf(b));else S[sd]=S[sm]^0x80000000u;return;
  case 4:case 5:{float c=x==5?0:b,d=F(sd);fpscr=(fpscr&0x0fffffff)|(isnan(c)||isnan(d)?3u<<28:d==c?6u<<28:d<c?8u<<28:2u<<28);return;} case 8:SF(sd,t?(float)(s32)S[sm]:(float)S[sm]);return;
  case 12:{float d=t?b:rintf(b);S[sd]=isnan(d)||d<=0?0:d>=4294967296.f?~0u:(u32)d;return;} case 13:{float d=t?b:rintf(b);S[sd]=isnan(d)?0:d>=2147483648.f?0x7fffffff:d<=-2147483648.f?0x80000000u:(u32)(s32)d;return;}
  case 10:case 11:case 14:case 15:{bool toF=x<12,un=x&1;int sz=t?32:16,fb=sz-((l&15)<<1|(l>>5&1));float k=ldexpf(1,fb);if(toF){float v=un?(sz==16?(u16)S[sd]:S[sd]):(sz==16?(float)(int16_t)S[sd]:(float)(s32)S[sd]);SF(sd,v/k);}else{double v=(double)F(sd)*k;S[sd]=un?(v<=0?0:(u32)v):(u32)(s32)v;}return;} }undef(op);return;} } undef(op);}
static u32 timm(u32 h,u32 l,bool*co){u32 i=(h>>10&1)<<11|(l>>12&7)<<8|(l&0xff),b=i&0xff;*co=C;if(!(i>>10)){switch(i>>8&3){case 0:return b;case 1:return b|b<<16;case 2:return b<<8|b<<24;default:return b*0x01010101u;}}b=0x80|(i&0x7f);int r=i>>7;b=b>>r|b<<(32-r);*co=b>>31;return b;}
static void dp(int op,int rn,int rd_,bool S,u32 b,bool co){u32 a=R[rn],v;bool lg=1;
  switch(op){case 0:v=a&b;break;case 1:v=a&~b;break;case 2:v=rn==15?b:a|b;break;case 3:v=rn==15?~b:a|~b;break;case 4:v=a^b;break;
  case 8:v=addc(a,b,0,S);lg=0;break;case 10:v=addc(a,b,C,S);lg=0;break;case 11:v=addc(a,~b,C,S);lg=0;break;case 13:v=addc(a,~b,1,S);lg=0;break;case 14:v=addc(b,~a,1,S);lg=0;break;default:undef(op);return;}
  if(lg&&S){nz(v);C=co;} if(rd_==15){if(!S)undef(op);return;}R[rd_]=v;}
static void ldrw(int rt,u32 v){if(rt==15)bx(v);else R[rt]=v;}
static void t32(u32 h,u32 l){ if((h&0xec00)==0xec00&&((l>>8&15)==10||(l>>8&15)==11)){vfp(h,l);return;} u32 op=h<<16|l;int rn=h&15,rt=l>>12,rdd=l>>8&15,rm=l&15;bool co;
  switch(h>>11&3){
  case 1:
    if((h&0x0640)==0){ // ldm/stm
      bool L=h>>4&1,W=h>>5&1;int m=h>>7&3;u32 a=R[rn];int n=__builtin_popcount(l);if(m==2)a-=4*n;u32 wb=m==2?a:a+4*n; if(a&3)fault("unaligned multi",a);
      if(m!=1&&m!=2)undef(op);
      if(L){u32 pcv=0;if(W)R[rn]=wb;for(int i=0;i<16;i++)if(l>>i&1){u32 v=rd(a,4);a+=4;if(i==15)pcv=v;else R[i]=v;}if(l>>15)bx(pcv);}
      else{for(int i=0;i<15;i++)if(l>>i&1){wr(a,R[i],4);a+=4;}if(W)R[rn]=wb;} cyc+=n;return;}
    if((h&0x0640)==0x40){ // dual / excl / tbb
      if((h&0xfff0)==0xE850){R[rt]=rd(R[rn]+(l&255)*4,4);return;} if((h&0xfff0)==0xE840){wr(R[rn]+(l&255)*4,R[rt],4);R[rdd]=0;return;} if((h&0xfff0)==0xE8D0&&(l&0xc0)==0x40){R[rt]=rd(R[rn],(l&0x30)?2:1);return;} if((h&0xfff0)==0xE8C0&&(l&0xc0)==0x40){wr(R[rn],R[rt],(l&0x10)?2:1);R[rm]=0;return;}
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
      if((h&0xfff0)==0xF3B0)return; if((h&0xfff0)==0xF3A0)return; if(h==0xF3EF){u32 v=0;switch(l&255){case 0:case 1:case 2:case 3:v=(u32)N<<31|(u32)Z<<30|(u32)C<<29|(u32)V<<28|((l&255)==0||(l&255)==3?ipsr:0);break;case 5:v=ipsr;break;case 8:v=(!ipsr&&(control&2))?msp:R[13];break;case 9:v=(!ipsr&&(control&2))?R[13]:psp;break;case 16:v=primask;break;case 17:case 18:v=basepri;break;case 20:v=control;}R[rdd]=v;return;} if((h&0xffe0)==0xF380){u32 v=R[rn];setsp();switch(l&255){case 0:N=v>>31;Z=v>>30&1;C=v>>29&1;V=v>>28&1;break;case 8:msp=v;break;case 9:psp=v;break;case 16:primask=v&1;break;case 17:basepri=v&0xf0;break;case 18:if(v&&(!basepri||(v&0xf0)<basepri))basepri=v&0xf0;break;case 20:if(!ipsr)control=v&7;else control=(control&2)|(v&5);}getsp();return;} undef(op);return;}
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
      if((h&0x80)&&(l&0xf080)==0xf000&&((h>>4&7)==0||(h>>4&7)==1||(h>>4&7)==4||(h>>4&7)==5)){int o1=h>>4&7,o2=l>>4&7;bool sub=o1&4,h16=o1&1,un=o2&4;int w=h16?16:8;s32 lo=un?0:-(1<<(w-1)),hi=un?(1<<w)-1:(1<<(w-1))-1;u32 r=0,g=0;
        for(int i=0;i<32;i+=w){s32 x=R[rn]>>i&((1u<<w)-1),y=R[rm]>>i&((1u<<w)-1);if(!un){x=x<<(32-w)>>(32-w);y=y<<(32-w)>>(32-w);}s32 v=sub?x-y:x+y;bool ge=un?(sub?v>=0:v>hi):v>=0;if(ge)g|=(h16?3u:1u)<<(i/8);if((o2&3)==1)v=v<lo?lo:v>hi?hi:v;else if((o2&3)==2)v>>=1;r|=((u32)v&((1u<<w)-1))<<i;}
        if(!(o2&3))GEf=g;R[rdd]=r;return;}
      if((h&0xfff0)==0xFAA0&&(l&0xf0f0)==0xf080){u32 r=0;for(int i=0;i<4;i++)r|=((GEf>>i&1?R[rn]:R[rm])>>(8*i)&0xff)<<(8*i);R[rdd]=r;return;}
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
    if((h&0xff00)==0xBF00){if(h&15)itst=h&0xff;else if(h==0xBF30||h==0xBF20)sleeping=1;return;} undef(h);return;
  case 12:{int n=h>>8&7;u32 ad=R[n];if(ad&3)fault("unaligned multi",ad);bool L=h>>11&1;for(int i=0;i<8;i++)if(h>>i&1){if(L)R[i]=rd(ad,4);else wr(ad,R[i],4);ad+=4;}if(!L||!(h>>n&1))R[n]=ad;return;}
  case 13:{int cc=h>>8&15;if(cc==15){extern bool svcp;svcp=1;return;}if(cc>=14)undef(h);if(cond(cc))R[15]+=2+(s32)(int8_t)(h&0xff)*2;return;}
  case 14:{s32 o=(s32)((h&0x7ff)<<21)>>20;R[15]+=2+o;return;}
  } undef(h);}
bool inIT;

bool inIT,svcp; static u32 bps[32];static int nbp; static u32 minsp=~0u;
static struct{u32 base;int irq;u64 nx;bool on;}tm[2]={{0x40010000,25},{0x40000000,28}}; static bool adcirq;
#define PER(a) (*pp(a))
static void pinlog(void){static u32 o=~0u;u32 v=(P[0].odt>>2&1)|(P[1].odt>>10&1)<<1|(P[5].odt>>8&1)<<2|(P[0].odt>>13&1)<<3|(P[0].odt>>14&1)<<4|(P[0].odt>>10&1)<<5|((PER(0x40020400)>>16&0xf))<<8|(P[1].odt>>6&1)<<6; if(bblog&&v!=o)printf("PIN spk(PA2)=%d PB10=%d PF8=%d red=%d green=%d PA10=%d PB6=%d PB7-9mode=%02x t=%.1f\n",v&1,v>>1&1,v>>2&1,v>>3&1,v>>4&1,v>>5&1,v>>6&1,v>>8,ms());o=v;}
static void timers(void){pinlog();{static u64 bad;bool own=bbown||bbboot;if(own&&((PER(0x40020400)>>14)&0x3f)&&cyc>bad){busbad++;bad=cyc+HZ/100;printf("BUS CONFLICT pins driven while the module has them t=%.1f\n",ms());}}if(bbboot&&cyc>=bbboot){bbboot=0;bbown=1;bbreply(0x1a,0,0,(u8*)"",0);if(bblog)printf("BB< boot t=%.1f\n",ms());}for(int i=0;i<2;i++){u32 b=tm[i].base;bool en=PER(b)&1;if(!en){tm[i].on=0;ipend[tm[i].irq>>5]&=~(1u<<(tm[i].irq&31));continue;}u64 p=(u64)(PER(b+0x28)+1)*(PER(b+0x2c)+1)/6;if(p<200)p=200;if(!tm[i].on){tm[i].on=1;tm[i].nx=cyc+p;}if(cyc>=tm[i].nx){tm[i].nx+=p;if(tm[i].nx<cyc)tm[i].nx=cyc+p;PER(b+0x10)|=1;}
  u32 m=1u<<(tm[i].irq&31);if(PER(b+0xc)&PER(b+0x10)&1)ipend[tm[i].irq>>5]|=m;else ipend[tm[i].irq>>5]&=~m;}
 if(adcirq&&(PER(0x40012000)&0x21))ipend[0]|=1u<<18;else ipend[0]&=~(1u<<18);
 if(q3h!=q3t&&cyc>=n3&&(per[0x480C/4]>>5&1))ipend[1]|=1u<<7;else ipend[1]&=~(1u<<7);}
static u32 skippc;
static void step(void){ if(!(ninst&31))timers();
 if(wdt_on&&cyc>=wdt_at){reset("WATCHDOG");return;}
 if(stk_en&&(cyc-stk_t0)/stk_div>=stk_load){stk_t0+=(u64)(stk_load+1)*stk_div;if(stk_t0+(u64)stk_load*stk_div<cyc)stk_t0=cyc;stk_flag=1;if(stk_int)pendst=1;}
 if(q3h!=q3t&&cyc>=n3&&(per[0x480C/4]>>5&1))ipend[1]|=1u<<(39-32);else ipend[1]&=~(1u<<(39-32));
 if(q6h!=q6t&&cyc>=n6&&!(per[0x1140C/4]>>2&1)){q6h++;n6=cyc+HZ/11520;}if(q6h!=q6t&&cyc>=n6&&(per[0x1140C/4]>>5&1))ipend[2]|=1u<<(71-64);else ipend[2]&=~(1u<<(71-64));
 if(pendsv||pendst||svcp||(ipend[0]&iser[0])||(ipend[1]&iser[1])||(ipend[2]&iser[2])){int best=0,bp=256;
  if(svcp){best=11;bp=prio(11);} if(pendst&&prio(15)<bp){best=15;bp=prio(15);} if(pendsv&&prio(14)<bp){best=14;bp=prio(14);} for(int i=0;i<96;i++)if((ipend[i>>5]&iser[i>>5])>>(i&31)&1&&ipr[i]<bp){best=16+i;bp=ipr[i];}
  int cp=256;if(ipsr)cp=prio(ipsr);if(basepri&&basepri<cp)cp=basepri; if(best==11&&(primask||bp>=cp)){fault("SVC blocked: HardFault",0);reset("escalated svc");return;}
  if(best)sleeping=0; if(best&&!primask&&bp<cp){if(best==11)svcp=0;else if(best==15)pendst=0;else if(best==14)pendsv=0;enter(best);}}
 if(sleeping){u64 t=stk_en?stk_t0+(u64)stk_load*stk_div:cyc+1000;if(q3h!=q3t&&n3<t)t=n3;if(q6h!=q6t&&n6<t)t=n6;if(wdt_on&&wdt_at<t)t=wdt_at;if(t>cyc)cyc=t;else cyc++;return;}
static u32 skippc0; u32 pc=R[15];curpc=pc;if(skippc&&pc==skippc){R[15]=R[14]&~1u;return;}(void)skippc0;if(pc<BASE||pc>=0x08040000){fault("PC out of flash",pc);reset("lost");return;}
 for(int i=0;i<nbp;i++)if(pc==bps[i])printf("BP %08x r0=%x r1=%x r2=%x r3=%x lr=%08x t=%.1f\n",pc,R[0],R[1],R[2],R[3],R[14],ms());
 u32 h=fl[pc-0x08000000]|fl[pc-0x07ffffff]<<8;bool ex=1;inIT=0;if(itst){inIT=1;ex=cond(itst>>4);if((itst&7)==0)itst=0;else itst=(itst&0xe0)|((itst<<1)&0x1f);}
 cyc++;ninst++; if((h>>11)>=0x1d){u32 l=fl[pc-0x07fffffe]|fl[pc-0x07fffffd]<<8;R[15]=pc+4;if(ex)t32(h,l);}else{R[15]=pc+2;if(ex)t16(h);}
 if(R[13]-0x20000000>=RAMSZ+4){fault("SP outside RAM",R[13]);reset("sp");}
}
/* the byte on its way to USART6 as PA12 sees it: start bit, eight data bits, stop bit */
static bool uartlow(void){if(q6h==q6t||cyc>=n6)return 0;u64 L=HZ/11520;if(n6-cyc>L)return 0;int k=(int)((L-(n6-cyc))*10/L);return k==0||(k<9&&!(q6[q6h&65535]>>(k-1)&1));}
static int ptyidle=8;	// pty N: the cable is pulled after N seconds without a byte
static void ptyrun(void){ptyact=cyc+(u64)HZ*60;u64 nx=0;while((s64)(cyc-ptyact)<(s64)HZ*ptyidle){if(cyc>=nx){nx=cyc+HZ/2000;u8 t[256];int k=read(ptyfd,t,256);if(k>0){if(q6h==q6t)n6=cyc+HZ/11520;for(int i=0;i<k;i++)q6[q6t++&65535]=t[i];ptyact=cyc;}else if(q6h==q6t)usleep(100);}step();}}
static void run(double m){u64 e=cyc+(u64)(m*HZ/1000);while(cyc<e)step();}
static void shot(const char*f){FILE*o=fopen(f,"wb");int K=4;fprintf(o,"P6\n%d %d\n255\n",128*K,64*K);for(int y=0;y<64;y++)for(int k=0;k<K;k++)for(int x=0;x<128;x++){int pg=7-(y>>3);bool on=lcd[pg][x]>>(getenv("LSB")?(y&7):7-(y&7))&1;u8 c=on?20:225;for(int i=0;i<K;i++){fputc(c,o);fputc(c+8,o);fputc(c,o);}}fclose(o);}
static int kidx(const char*k){static const char*n[]={"MENU","1","4","7","UP","2","5","8","DOWN","3","6","9","EXIT","*","0","#","F2","F1","MONI"};for(int i=0;i<19;i++)if(!strcmp(n[i],k))return i;return -1;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");memset(fl,0xff,sizeof fl);flsize=fread(fl+0x2800,1,sizeof fl-0x2800,f);fclose(f);sf=malloc(16<<20);memset(sf,0xff,16<<20);if(c>2&&(f=fopen(v[2],"rb"))){if(fread(sf,1,16<<20,f)){}fclose(f);}
 setvbuf(stdout,0,_IOLBF,0);reset("power on");char ln[512];
 while(fgets(ln,sizeof ln,stdin)){char a[8][64];int n=sscanf(ln,"%63s %63s %63s %63s %63s",a[0],a[1],a[2],a[3],a[4]);if(n<1||a[0][0]=='/')continue;
  if(!strcmp(a[0],"fmst"))fmst[fmstn++]=(int)(atof(a[1])*10-875+.5);else if(!strcmp(a[0],"fmclk"))fmneed=strtol(a[1],0,16);else if(!strcmp(a[0],"fmlog"))fmlog=atoi(a[1]);else if(!strcmp(a[0],"run"))run(atof(a[1])); else if(!strcmp(a[0],"key")){double m=n>2?atof(a[2]):80;if(!strcmp(a[1],"PTT")){ptt=1;run(m);ptt=0;}else{int k=kidx(a[1]);if(k<0){puts("badkey");continue;}keys|=1u<<k;run(m);keys=0;}run(n>3?atof(a[3]):250);}
  else if(!strcmp(a[0],"shot"))shot(a[1]); else if(!strcmp(a[0],"sig"))sig[nsig++]=(Sig){atoi(a[1]),atoi(a[2]),n>3?atoi(a[3]):500}; else if(!strcmp(a[0],"nosig"))nsig=0; else if(!strcmp(a[0],"settle"))settau=atof(a[1]); else if(!strcmp(a[0],"spikes"))spikes=atoi(a[1]); else if(!strcmp(a[0],"noise")){noise=atoi(a[1]);n65=n>2?atoi(a[2]):90;n63=n>3?atoi(a[3]):120;} else if(!strcmp(a[0],"amp")){u32 f=tuned(),g=bk[0x33]&0x7f;bool v=f<24000000,sw=P[0].odt>>10&1&&(PER(0x40020000)>>20&3)==1,pw=P[2].odt>>15&1;printf("AMP f=%u bias=%02x path=%s switch=%s supply=%s -> %s\n",f,bk[0x36]>>8,g==0x0c?"VHF":g==0x28?"UHF":"none",sw?"VHF":"UHF",pw?"on":"off",g==(v?0x0c:0x28)&&sw==v&&pw&&bk[0x36]>>8?"POWER OUT":"nothing");} else if(!strcmp(a[0],"light"))printf("LIGHT pin mode %u level %u mux %u duty %u/%u run %u main %u\n",PER(0x40020000)>>6&3,P[0].odt>>3&1,PER(0x40020020)>>12&15,PER(0x40014038),PER(0x4001402c)+1,PER(0x40014000)&1,PER(0x40014044)>>15&1); else if(!strcmp(a[0],"pty")){if(n>1)ptyidle=atoi(a[1]);ptyfd=posix_openpt(O_RDWR|O_NOCTTY|O_NONBLOCK);grantpt(ptyfd);unlockpt(ptyfd);int q=open(ptsname(ptyfd),O_RDWR|O_NOCTTY);struct termios t;tcgetattr(q,&t);cfmakeraw(&t);tcsetattr(q,TCSANOW,&t);FILE*z=fopen("pty.name","w");fputs(ptsname(ptyfd),z);fclose(z);ptyrun();close(ptyfd);ptyfd=-1;} else if(!strcmp(a[0],"tone"))tonebits=strtol(a[1],0,16); else if(!strcmp(a[0],"bklog"))bklog=atoi(a[1]); else if(!strcmp(a[0],"bblog"))bblog=atoi(a[1]); else if(!strcmp(a[0],"bbdead"))bbdead=1;else if(!strcmp(a[0],"bbslow"))bbslow=atoi(a[1]); else if(!strcmp(a[0],"adc"))adc=atoi(a[1]); else if(!strcmp(a[0],"sflog"))sflog=1;
  else if(!strcmp(a[0],"bp"))bps[nbp++]=strtoul(a[1],0,16);else if(!strcmp(a[0],"nobp"))nbp=0;else if(!strcmp(a[0],"watch"))watch=strtoul(a[1],0,16);else if(!strcmp(a[0],"cut"))reset("power cut");
  else if(!strcmp(a[0],"peek")){u32 p=strtoul(a[1],0,16);int k=atoi(a[2]);printf("%08x:",p);for(int i=0;i<k;i++)printf(" %02x",ram[p-0x20000000+i]);puts("");}
  else if(!strcmp(a[0],"speek")){u32 p=strtoul(a[1],0,16);int k=atoi(a[2]);printf("sf %06x:",p);for(int i=0;i<k;i++)printf(" %02x",sf[p+i]);puts("");}
  else if(!strcmp(a[0],"dump")){FILE*t=fopen(a[1],"wb");fwrite(ram,1,RAMSZ,t);fclose(t);} else if(!strcmp(a[0],"rx6")){for(int i=0;i<atoi(a[1]);i++)q6[q6t++&65535]=rand();n6=cyc;} else if(!strcmp(a[0],"rx3")){for(int i=0;i<atoi(a[1]);i++)q3[q3t++&4095]=rand();n3=cyc;} else if(!strcmp(a[0],"savesf")){FILE*t=fopen(a[1],"wb");fwrite(sf,1,16<<20,t);fclose(t);} else if(!strcmp(a[0],"bbrssi"))bbrssi=atoi(a[1]); else if(!strcmp(a[0],"bbauto"))bbauto=atoi(a[1]); else if(!strcmp(a[0],"pttd"))ptt=atoi(a[1]); else if(!strcmp(a[0],"bb")){u8 z[300];int k=0,o=3;char*q=ln+3;unsigned x;int m;while(k<299&&sscanf(q,"%x%n",&x,&m)==1){z[k++]=x;q+=m;}printf("BB< %st=%.1f\n",ln+3,ms());bbreply(z[0],z[1],z[2],z+3,k-3);}else if(!strcmp(a[0],"regs")){for(int i=0;i<16;i++)printf("r%d=%08x ",i,R[i]);printf("load=%u\n",stk_load);u32 sp=R[13];for(int i=0;i<64&&sp+4*i<0x2000c000;i++){u32 w=rd(sp+4*i,4);if(w>BASE&&w<0x08040000&&(w&1))printf(" %08x",w);}puts("");}else if(!strcmp(a[0],"echo"))(printf("%s",ln+5),0);
  else if(!strcmp(a[0],"hardfault")){printf("INJECT hardfault t=%.1f\n",ms());enter(3);} else if(!strcmp(a[0],"skip"))skippc=strtoul(a[1],0,16); else if(!strcmp(a[0],"poke")){u32 p=strtoul(a[1],0,16);ram[p-0x20000000]=strtoul(a[2],0,16);} else if(!strcmp(a[0],"bkregs")){printf("BKREGS");for(int i=0;i<128;i++)printf(" %02x=%04x",i,bk[i]);puts("");}
  else if(!strcmp(a[0],"stat"))printf("t=%.1fms inst=%ld faults=%d resets=%d bkw=%ld bbframes=%ld lcd=%ld on=%d erase=%ld prog=%ld wrote=[%06x,%06x) tuned=%u pc=%08x leds=%x pa=%04x r30=%04x spk=%d\n",ms(),ninst,faults,resets-1,bkw,bbframes,ldat,lon,sferase,sfprog,wlo==~0u?0:wlo,whi,tuned(),R[15],P[0].odt>>13&3,bk[0x36],bk[0x30],P[0].odt>>2&1);
  else printf("?? %s",ln);}
 return 0;}
