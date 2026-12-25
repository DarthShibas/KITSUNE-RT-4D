// SPDX-License-Identifier: MIT
// Small C library for the KITSUNE build (clang, Cortex-M4F). Only what the firmware links.
#include <stddef.h>
#include <stdint.h>
#ifndef HOST
#define N(x) x
#else
#define N(x) mini_##x
#endif
#define NOLOOP __attribute__((no_builtin))
NOLOOP void *N(memcpy)(void *restrict d,const void *restrict s,size_t n){uint8_t *a=d;const uint8_t *b=s;
	if(!(((uintptr_t)a|(uintptr_t)b)&3))for(;n>=4;n-=4,a+=4,b+=4)*(uint32_t*)a=*(const uint32_t*)b;
	while(n--)*a++=*b++;return d;}
NOLOOP void *N(memmove)(void *d,const void *s,size_t n){uint8_t *a=d;const uint8_t *b=s;if(a<=b||a>=b+n){while(n--)*a++=*b++;}else while(n--)a[n]=b[n];return d;}
NOLOOP void *N(memset)(void *d,int c,size_t n){uint8_t *a=d;while(n&&((uintptr_t)a&3)){*a++=(uint8_t)c;n--;}uint32_t w=(uint8_t)c*0x01010101u;for(;n>=4;n-=4,a+=4)*(uint32_t*)a=w;while(n--)*a++=(uint8_t)c;return d;}
NOLOOP int N(memcmp)(const void *x,const void *y,size_t n){const uint8_t *a=x,*b=y;for(;n--;a++,b++)if(*a!=*b)return *a-*b;return 0;}
NOLOOP size_t N(strlen)(const char *s){const char *p=s;while(*p)p++;return (size_t)(p-s);}
NOLOOP int N(strcmp)(const char *a,const char *b){while(*a&&*a==*b)a++,b++;return (uint8_t)*a-(uint8_t)*b;}
NOLOOP int N(strncmp)(const char *a,const char *b,size_t n){for(;n;n--,a++,b++){if(*a!=*b)return (uint8_t)*a-(uint8_t)*b;if(!*a)break;}return 0;}
NOLOOP char *N(strcpy)(char *d,const char *s){char *r=d;while((*d++=*s++));return r;}
NOLOOP char *N(strncpy)(char *d,const char *s,size_t n){size_t i=0;for(;i<n&&s[i];i++)d[i]=s[i];for(;i<n;i++)d[i]=0;return d;}
NOLOOP char *N(strchr)(const char *s,int c){for(;;s++){if(*s==(char)c)return (char*)s;if(!*s)return 0;}}
NOLOOP char *N(strstr)(const char *h,const char *n){for(;;h++){size_t i=0;while(n[i]&&h[i]==n[i])i++;if(!n[i])return (char*)h;if(!*h)return 0;}}
// 64-bit unsigned divide, quotient in r0:r1 and remainder in r2:r3
#ifdef HOST
#define PART static
#else
#define PART
#endif
uint64_t mini_udiv64(uint64_t n,uint64_t d,uint64_t *r){
	uint64_t q=0;if(!d){*r=n;return ~0ull;}
	if(!(n>>32)&&!(d>>32)){uint32_t a=(uint32_t)n,b=(uint32_t)d,x=a/b;*r=a-x*b;return x;}
	int s=0;while(!(d>>63)&&d<n){d<<=1;s++;}
	for(;s>=0;s--){q<<=1;if(n>=d){n-=d;q|=1;}d>>=1;}
	*r=n;return q;}
#ifndef HOST
int errno;
void __aeabi_memcpy(void*,const void*,size_t) __attribute__((alias("memcpy")));
void __aeabi_memcpy4(void*,const void*,size_t) __attribute__((alias("memcpy")));
void __aeabi_memcpy8(void*,const void*,size_t) __attribute__((alias("memcpy")));
void __aeabi_memmove(void*,const void*,size_t) __attribute__((alias("memmove")));
void __aeabi_memmove4(void*,const void*,size_t) __attribute__((alias("memmove")));
void __aeabi_memset(void*d,size_t n,int c){N(memset)(d,c,n);}
void __aeabi_memset4(void*,size_t,int) __attribute__((alias("__aeabi_memset")));
void __aeabi_memclr(void*d,size_t n){N(memset)(d,0,n);}
void __aeabi_memclr4(void*,size_t) __attribute__((alias("__aeabi_memclr")));
void __aeabi_memclr8(void*,size_t) __attribute__((alias("__aeabi_memclr")));
extern void (*__preinit_array_start[])(void),(*__preinit_array_end[])(void),(*__init_array_start[])(void),(*__init_array_end[])(void);
void __libc_init_array(void){for(void(**f)(void)=__preinit_array_start;f<__preinit_array_end;f++)(*f)();for(void(**f)(void)=__init_array_start;f<__init_array_end;f++)(*f)();}
__attribute__((naked)) void __aeabi_uldivmod(void){__asm__ volatile("push {r4,lr}\n sub sp,#16\n add r4,sp,#8\n str r4,[sp]\n bl mini_udiv64\n ldrd r2,r3,[sp,#8]\n add sp,#16\n pop {r4,pc}\n");}
// shifts by r2 = 0..63 (r0 low, r1 high)
__attribute__((naked)) void __aeabi_llsl(void){__asm__ volatile("subs r3,r2,#32\n rsb r12,r2,#32\n lsl.w r1,r1,r2\n lsr.w r12,r0,r12\n orr.w r1,r1,r12\n it pl\n lslpl.w r1,r0,r3\n lsl.w r0,r0,r2\n bx lr\n");}
__attribute__((naked)) void __aeabi_llsr(void){__asm__ volatile("subs r3,r2,#32\n rsb r12,r2,#32\n lsr.w r0,r0,r2\n lsl.w r12,r1,r12\n orr.w r0,r0,r12\n it pl\n lsrpl.w r0,r1,r3\n lsr.w r1,r1,r2\n bx lr\n");}
#endif
