# Draws the MIKA and KITSUNE icon, a Shiba Inu's head: AppIcon.icns of this program, and two pictures. Coordinates 0 to 100, the right half; the left one is its mirror image
import io,math,struct
from PIL import Image, ImageDraw
DK,COAT,CREAM,SHADE,WHITE=(29,36,34,255),(222,140,70,255),(255,248,236,255),(178,96,44,255),(255,255,255,255)
def bez(p0,*seg,n=24):
    o=[p0]
    for c1,c2,p in seg:
        a=o[-1]
        for i in range(1,n+1):
            t=i/n;u=1-t; o.append(tuple(u**3*a[j]+3*u*u*t*c1[j]+3*u*t*t*c2[j]+t**3*p[j] for j in(0,1)))
    return o
L=lambda a,b:((a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3),(a[0]+(b[0]-a[0])*2/3,a[1]+(b[1]-a[1])*2/3),b)
HEAD=bez((50,26.5),((55,26.5),(59.5,27),(63.5,28.6)),((68,21.5),(74,14.5),(80.3,10)),((82.8,8.3),(85.5,9.4),(86,12.4)),((87.3,21),(88.6,31),(89,41)),
    ((92.5,48),(96.5,55),(96.8,62.5)),((97.2,75),(87,85.5),(73.5,91)),((66,94),(58,95.5),(50,95.5)))
# where the red coat ends: over the cheek, up beside the muzzle, and down the bridge of the nose
EDGE=bez((95.6,54.5),((89,62.5),(82,67.5),(74.5,67)),((67,66.5),(64.5,58.5),(59.5,58.2)),((56.5,58),(54.6,61.5),(54,66.5)))
_lo=bez((95.6,54.5),((96.4,57),(96.7,59.8),(96.8,62.5)),((97.2,75),(87,85.5),(73.5,91)),((66,94),(58,95.5),(50,95.5)))
CHEEK=EDGE+[(50,66.5),(50,95.5)]+list(reversed(_lo))
EAR=bez((70,28.6),((73.5,23.5),(77,19.2),(80.6,16)),((81.4,23),(82.2,30),(82.4,36.5)),((79,33),(75,30.4),(70,28.6)))
MOUTH=bez((50,79.5),((52,84.6),(58,84.8),(61,81)))
EYE,ER=(68,52.5),4.1
BROW=(65.5,41,5,3.2,-20)
NOSE=bez((50,67.5),((54,67.5),(57.8,68.1),(57.8,70.8)),((57.8,74.2),(53.2,77.2),(50,77.2)))
def oval(cx,cy,a,b,deg,n=48):
    r=math.radians(deg); return [(cx+a*math.cos(t)*math.cos(r)-b*math.sin(t)*math.sin(r),cy+a*math.cos(t)*math.sin(r)+b*math.sin(t)*math.cos(r)) for t in (2*math.pi*i/n for i in range(n))]
mir=lambda P:[(100-x,y) for x,y in P]
both=lambda P:P+list(reversed(mir(P)))
def head(d,k,white,u):	# u: one unit in pixels
    line=lambda P,w:[d.line(k(P),fill=DK,width=max(1,round(w*u)),joint='curve')]+[d.ellipse((x-w*u/2,y-w*u/2,x+w*u/2,y+w*u/2),fill=DK) for x,y in (k(P)[0],k(P)[-1])]
    d.polygon(k(both(HEAD)),fill=WHITE if white else COAT)
    if not white: [d.polygon(k(q(CHEEK)),fill=CREAM) for q in (lambda P:P,mir)]; d.polygon(k([(49.7,66.5),(50.3,66.5),(50.3,95.3),(49.7,95.3)]),fill=CREAM)
    for q in (lambda P:P,mir):
        if white: line(q(EDGE[:35]),2); d.polygon(k(q(EAR)),fill=DK)
        else: d.polygon(k(q(EAR)),fill=SHADE); d.polygon(k(q(oval(*BROW))),fill=CREAM)
        d.polygon(k(q(oval(*EYE,ER,ER,0))),fill=DK); line(q(MOUTH),2.1)
    d.polygon(k(both(NOSE)),fill=DK); line([(50,76),(50,79.5)],2.1)
def tile(S,white):
    s=4 if S<512 else 2; n=S*s; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); m=n*.09
    d.rounded_rectangle((m,m,n-m,n-m),n*.185,fill=DK); z=.62; x0,y0=(1-z)/2,.5-z*.515
    head(d,lambda P:[(n*(x0+z*x/100),n*(y0+z*y/100)) for x,y in P],white,n*z/100)
    return im.resize((S,S),Image.LANCZOS)
def icns(f,white):
    o=b''
    for t,S in ((b'ic11',32),(b'ic12',64),(b'ic07',128),(b'ic08',256),(b'ic09',512),(b'ic10',1024)):
        b=io.BytesIO(); (tile(S,white)).save(b,'PNG'); b=b.getvalue(); o+=t+struct.pack('>I',len(b)+8)+b
    open(f,'wb').write(b'icns'+struct.pack('>I',len(o)+8)+o)
if __name__=='__main__':
    icns('AppIcon.icns',True); tile(1024,True).save('KITSUNE icon.png'); tile(256,False).save('MIKA icon.png')
