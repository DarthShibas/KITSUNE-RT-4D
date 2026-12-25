#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The KITSUNE Project
# Packs a folder into a disk image macOS can open: an ISO 9660 volume with Rock Ridge (long names, permissions,
# symbolic links), the layout Linux-built Mac disk images have used for years. No tools beyond Python.
import os,sys,struct,time,stat
SEC=2048
def both16(v): return struct.pack('<H',v)+struct.pack('>H',v)
def both32(v): return struct.pack('<I',v)+struct.pack('>I',v)
T=time.gmtime(1798156800)   # fixed, so the same input gives the same image
def dt7(): return bytes([T.tm_year-1900,T.tm_mon,T.tm_mday,T.tm_hour,T.tm_min,T.tm_sec,0])
def dt17(): return time.strftime('%Y%m%d%H%M%S00',T).encode()+b'\0'
class N:
    def __init__(s,path,name,parent):
        s.path,s.name,s.parent=path,name,parent or s; st=os.lstat(path); s.link=os.readlink(path) if stat.S_ISLNK(st.st_mode) else None
        s.dir=stat.S_ISDIR(st.st_mode); s.x=bool(st.st_mode&0o100); s.kids=[]; s.ext=0; s.size=0 if s.dir or s.link else st.st_size
        if s.dir:
            for i,n in enumerate(sorted(os.listdir(path))): s.kids.append(N(os.path.join(path,n),n,s))
            for i,k in enumerate(s.kids): k.iso=(('D%07d'%i) if k.dir else ('F%07d.;1'%i)).encode()
def rr(n,kind):
    o=b''
    if kind=='rootdot': o+=b'SP\x07\x01\xbe\xef\x00'
    mode=(0o040755 if n.dir else 0o120755 if n.link else 0o100755 if n.x else 0o100644); nl=2+sum(k.dir for k in n.kids) if n.dir else 1
    o+=b'PX'+bytes([36,1])+both32(mode)+both32(nl)+both32(0)+both32(0)
    o+=b'TF'+bytes([5+14,1,0x06])+dt7()+dt7()
    if kind=='name':
        b=n.name.encode(); o+=b'NM'+bytes([5+len(b),1,0])+b
        if n.link:
            c=b''
            for i,p in enumerate(n.link.split('/')): c+=bytes([8,0]) if p=='' and i==0 else bytes([0,len(p)])+p.encode()
            o+=b'SL'+bytes([5+len(c),1,0])+c
    if kind=='rootdot': o+=b'CE'+bytes([28,1])+both32(CEsec)+both32(0)+both32(len(ER))
    return o
ER=b'ER'+bytes([8+10+84+135,1,10,84,135,1])+b'RRIP_1991A'+b'THE ROCK RIDGE INTERCHANGE PROTOCOL PROVIDES SUPPORT FOR POSIX FILE SYSTEM SEMANTICS'+b'PLEASE CONTACT DISC PUBLISHER FOR SPECIFICATION SOURCE.  SEE PUBLISHER IDENTIFIER IN PRIMARY VOLUME DESCRIPTOR FOR CONTACT INFORMATION.'
assert len(ER)==8+10+84+135
def rec(n,ident,su,ext=None,size=None):
    l=33+len(ident); pad=b'\0' if l&1 else b''; L=l+len(pad)+len(su); su+=b'\0'*(L&1); L=33+len(ident)+len(pad)+len(su); assert L<256,(n.name,L)
    return bytes([L,0])+both32(n.ext if ext is None else ext)+both32(n.size if size is None else size)+dt7()+bytes([2 if n.dir else 0,0,0])+both16(1)+bytes([len(ident)])+ident+pad+su
def dirdata(d,root):
    r=[rec(d,b'\0',rr(d,'rootdot' if d is root else 'dot')),rec(d.parent,b'\1',rr(d.parent,'dot'))]+[rec(k,k.iso,rr(k,'name')) for k in d.kids]
    o=b''
    for x in r:
        if len(o)%SEC+len(x)>SEC: o+=b'\0'*(SEC-len(o)%SEC)
        o+=x
    return o+b'\0'*(-len(o)%SEC)
def build(src,out,vol):
    global CEsec
    root=N(src,'',None); dirs=[root]; files=[]
    for d in dirs: dirs+= [k for k in d.kids if k.dir]; files+=[k for k in d.kids if not k.dir and not k.link]
    def pt(e):
        o=b''
        for d in dirs:
            i=b'\0' if d is root else d.iso; o+=bytes([len(i),0])+struct.pack(e+'I',d.ext)+struct.pack(e+'H',dirs.index(d.parent)+1)+i+(b'\0' if len(i)&1 else b'')
        return o
    CEsec=0; n=len(pt('<')); ps=(n+SEC-1)//SEC; L=18; M=L+ps; cur=M+ps
    for d in dirs: d.size=len(dirdata(d,root)); d.ext=cur; cur+=d.size//SEC
    CEsec=cur; cur+=1      # readers go forward only: after every directory
    for f in files: f.ext=cur if f.size else 0; cur+=(f.size+SEC-1)//SEC
    a=lambda s,n: s.encode().ljust(n)[:n]
    pvd=b'\x01CD001\x01\0'+a('',32)+a(vol,32)+b'\0'*8+both32(cur)+b'\0'*32+both16(1)+both16(1)+both16(SEC)+both32(n)+struct.pack('<II',L,0)+struct.pack('>II',M,0)+rec(root,b'\0',b'')+a('',128)*4+a('',37)*3+dt17()+dt17()+b'0'*16+b'\0'+b'0'*16+b'\0'+b'\x01\0'
    with open(out,'wb') as o:
        w=lambda s,b:(o.seek(s*SEC),o.write(b))
        w(16,pvd.ljust(SEC,b'\0')); w(17,b'\xffCD001\x01'.ljust(SEC,b'\0')); w(L,pt('<')); w(M,pt('>')); w(CEsec,ER)
        for d in dirs: w(d.ext,dirdata(d,root))
        for f in files:
            if f.size: w(f.ext,open(f.path,'rb').read())
        o.truncate(cur*SEC)
if __name__=='__main__': build(*sys.argv[1:4])
