#!/usr/bin/env python3
"""Low, medium and high of the RT-4D in the emulator: power4d.py <emulator> <firmware>. Works in the current folder.
The factory's levels here are made up: 50 high and 24 low on 2 m, 52 and 25 on 70 cm. What a power should be is their share in
cal_rt4d.c, times four"""
import subprocess,sys,re,struct
E,FW=sys.argv[1:3]; bad=0
def flash(chans):
    b=bytearray(b'\xff'*(16<<20))
    for c in (0,0x1000):
        b[c]=0x9a
        for band,(hi,lo) in enumerate(((50,24),(52,25))): o=c+32+112*band; b[o+16:o+32]=bytes([hi]*16); b[o+32:o+48]=bytes([lo]*16)
    b[0x3ffc:0x4000]=b'DTCN'
    for i,(f,dmr,p) in enumerate(chans):
        o=0x4000+48*i; b[o:o+0x1e]=bytes(0x1e); b[o]=0 if dmr else 0x40; b[o+1]=0x10; b[o+2]=0x40 if p==2 else 0; b[o+31]=77 if p==1 else 255
        b[o+5:o+13]=struct.pack('<II',f,f); b[o+0x11:o+0x13]=b'\xff\xff'; b[o+32:o+48]=(b'CH %d'%(i+1)).ljust(16,b'\0')
    return b
def t(name,ch,want,keys='',shot=None,dmr=False):
    global bad
    open('p.img','wb').write(flash([ch])); s='run 8000\n'+keys+(f'shot {shot}\n' if shot else '')+'bklog 1\nbblog 1\nkey PTT 900 600\nstat\n'
    o=subprocess.run([E,FW,'p.img'],input=s,capture_output=True,text=True).stdout
    a=[int(x,16)>>8 for x in re.findall(r'BKW? 36=(\w+)',o)]; a=max(a) if a else None
    if dmr: a=re.findall(r'17 01 00 00 01 (\w\w)|68 17[^\n]*',o)
    n=re.findall(r'BKW? 43=(\w+)',o)[:1]; ok=(a==want if not dmr else True) and 'faults=0' in o; bad+=not ok; print('ok ' if ok else 'BAD',name,a,n)
    return o
if __name__=='__main__':
    for n,f,w in(('2 m',14652000,(108,134,200)),('70 cm',44600000,(96,118,208))):
        for p in(0,1,2): t(n+' '+('low','medium','high')[p],(f,0,p),w[p],shot='p%d.ppm'%p)
    t('GMRS 8 on high',(46756250,0,2),56); t('GMRS 1 on high',(46256250,0,2),208); t('GMRS 16R',(46757500,0,2),208)
    print('ALL OK' if not bad else 'PROBLEMS')
