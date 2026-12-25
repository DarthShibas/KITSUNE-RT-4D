import struct,io
from PIL import Image,ImageDraw
O=[(11,9),(41,33),(59,33),(89,9),(89,56),(55,94),(45,94),(11,56)]; EY=([(23,50),(40,58),(40,66),(23,59)],[(77,50),(60,58),(60,66),(77,59)]); NO=[(45,86),(55,86),(52,94),(48,94)]
CH=[(11,56),(34,66),(50,88),(66,66),(89,56)]
def tile(S,white):
    s=4 if S<512 else 2; n=S*s; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); m=n*.09; dk=(29,36,34,255); d.rounded_rectangle((m,m,n-m,n-m),n*.185,fill=dk)
    k=lambda P:[(n*(.2+.6*x/100),n*(.21+.6*y/100)) for x,y in P]
    if white:
        d.polygon(k(O),fill=(255,255,255,255)); w=max(1,int(n*.0105)); d.line(k(CH),fill=dk,width=w,joint='curve')
    else:
        d.polygon(k(O),fill=(238,116,64,255)); d.polygon(k([(11,56),(45,94),(55,94),(89,56),(66,66),(50,88),(34,66)]),fill=(247,236,224,255))
    for P in (*EY,NO): d.polygon(k(P),fill=dk)
    return im.resize((S,S),Image.LANCZOS)
def shiba(S):	# MIKA: the same face in a red Shiba Inu's colors
    s=4 if S<512 else 2; n=S*s; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); m=n*.09; dk=(29,36,34,255); d.rounded_rectangle((m,m,n-m,n-m),n*.185,fill=dk)
    k=lambda P:[(n*(.2+.6*x/100),n*(.21+.6*y/100)) for x,y in P]; mir=lambda P:[(100-x,y) for x,y in P]
    coat,cream,shade=(222,140,70,255),(255,248,236,255),(178,96,44,255)
    d.polygon(k(O),fill=coat); d.polygon(k([(11,56),(45,94),(55,94),(89,56),(66,66),(50,88),(34,66)]),fill=cream)
    for q in (lambda P:P,mir):
        d.polygon(k(q([(17,20.5),(33,33),(17,41)])),fill=shade)			# inside of the ear
        d.polygon(k(q([(27,44.5),(36,41.5),(42,46.5),(40,52)])),fill=cream)	# the spot over the eye
    for P in (*EY,NO): d.polygon(k(P),fill=dk)
    return im.resize((S,S),Image.LANCZOS)
def icns(f,white):
    o=b''
    for t,S in ((b'ic11',32),(b'ic12',64),(b'ic07',128),(b'ic08',256),(b'ic09',512),(b'ic10',1024)):
        b=io.BytesIO(); (tile(S,True) if white else shiba(S)).save(b,'PNG'); b=b.getvalue(); o+=t+struct.pack('>I',len(b)+8)+b
    open(f,'wb').write(b'icns'+struct.pack('>I',len(o)+8)+o)
if __name__=='__main__':
    icns('MIKA.icns',False)
    icns('AppIcon.icns',True); tile(1024,True).save('KITSUNE icon white.png'); shiba(1024).save('MIKA icon.png')
    a=Image.new('RGB',(880,300),'#ddd'); a.paste(tile(256,True),(20,20),tile(256,True)); a.paste(tile(64,True),(300,20),tile(64,True)); a.paste(tile(32,True),(300,100),tile(32,True)); a.paste(shiba(256),(420,20),shiba(256)); a.paste(shiba(64),(700,20),shiba(64)); a.paste(shiba(32),(700,100),shiba(32)); a.save('p.png')
