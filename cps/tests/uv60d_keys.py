# UV60D: path of the KITSUNE-UV-60D folder, built, with its emulator
import subprocess,re,os,sys,struct
H0=os.environ.get('UV60D','../../../kitsune-uv-60d')+'/emulator'; H0=os.path.abspath(H0); W=os.environ.get('WORK','/tmp/kitsune-keys'); os.makedirs(W,exist_ok=True)
E=H0+'/emu'; B=H0+'/../kitsune.bin'
def image(n=12,zones={},**kw):
    e=bytearray(b'\xff'*8192)
    for i in range(n):
        f=14600000+i*10000 if i<8 else 44600000+i*10000
        e[16*i:16*i+16]=struct.pack('<II',f,0)+bytes([0,0,0,0,8,0,4,0]); z=zones.get(i,0); e[0xd60+i]=(2 if i<8 else 5)|(z&1)<<7|(z&2)<<5|(z&4)<<1
        e[0xf50+16*i:0xf60+16*i]=(b'CH %d'%(i+1)).ljust(16,b'\0')
    e[0xe70:0xe78]=bytes([4,3,5,0,0,0,0,4]); e[0xe78:0xe80]=bytes([10,3,0,0,0,6,0,1]); e[0xe80:0xe88]=bytes([0,0,205,0,0,205,0,0]); e[0xe90:0xe98]=bytes([1,0,0,0,0,1,0,0])
    e[0xe88:0xe8c]=struct.pack('<HBB',950,0,0)
    for b in range(7): e[0x1ed0+16*b:0x1ed9+16*b]=bytes([50,50,50,100,100,100,140,140,140])
    e[0x1f40:0x1f4c]=struct.pack('<6H',1900,2000,2100,2200,2300,2300)
    for k,v in kw.items(): a=int(k[1:],16); e[a:a+len(v)]=v
    return e
def run(cmds,img=None):
    os.chdir(W); open('r.img','wb').write(img or image()); L=[]
    for c in ['run 4000']+cmds: L+=[c] if ' ' in c else ['key '+c]
    r=subprocess.run([E,B,'r.img'],input='\n'.join(L+['stat'])+'\n',capture_output=True,text=True).stdout
    assert 'FAULT' not in r and 'faults=0' in r,r[-400:]
    return r
def ee(r): return [bytes(int(x,16) for x in m.split()) for m in re.findall(r'ee \w+:((?: \w\w)+)',r)]
H=lambda k:'key %s 900'%k
