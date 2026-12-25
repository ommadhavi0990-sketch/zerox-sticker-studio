import math,random,subprocess,os,json,sys,shutil
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
C=json.load(open(HERE+'config.json',encoding='utf-8'))
W,H,CY,N=1536,444,222,87
ANTON=HERE+'fonts/Anton-Regular.ttf';POP=HERE+'fonts/Poppins-Bold.ttf'
F=lambda s,p=ANTON:ImageFont.truetype(p,int(s))
K=C['colors']
WHITE,PUR,LIL,DARK,GRN,GOLD,CYAN,PINK=[tuple(K[k]) for k in ('white','purple','lilac','dark','green','gold','cyan','pink')]
cl=lambda v:max(0.,min(1.,v))
pr=lambda t,a,d:cl((t-a)/d)
out=lambda v:1-(1-v)**3
def back(v):v-=1;return 1+v*v*(2.6*v+1.6)
new=lambda:Image.new('RGBA',(W,H))
def grad(stops,h=H,w=W):
    y=np.linspace(0,1,h);g=np.stack([np.interp(y,[s[0] for s in stops],[s[1][k] for s in stops]) for k in range(3)],1)
    return Image.fromarray(np.repeat(g[:,None,:],w,1).astype(np.uint8)).convert('RGBA')
BODY=grad(C['bar_gradient'])
def glow(im,l,col,r=34,k=1.2):
    a=l.getchannel('A').resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(r/4)).point(lambda v:min(255,int(v*k)))
    g=Image.new('RGBA',(W,H),col+(0,));g.putalpha(a.resize((W,H),Image.BILINEAR));im.alpha_composite(g)
def put(im,l,col=None,**kw):
    if col:glow(im,l,col,**kw)
    im.alpha_composite(l)
def move(l,dx=0,dy=0):
    o=new();o.paste(l,(int(dx),int(dy)));return o
def scale(l,s,cx,cy):
    if abs(s-1)<.004:return l
    return l.transform((W,H),Image.AFFINE,(1/s,0,cx-cx/s,0,1/s,cy-cy/s),Image.BILINEAR)
def fade(l,a):
    o=l.copy();o.putalpha(l.getchannel('A').point(lambda v:int(v*cl(a))));return o
def clip(l,box):
    m=Image.new('L',(W,H));ImageDraw.Draw(m).rectangle(box,fill=255)
    o=l.copy();o.putalpha(ImageChops.multiply(l.getchannel('A'),m));return o
def bar(pts,rim=LIL,body=BODY):
    m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon(pts,fill=255)
    l=new();l.paste(body,(0,0),m);d=ImageDraw.Draw(l);d.line(pts+pts[:2],fill=rim+(255,),width=10,joint='curve')
    d.line(pts+pts[:2],fill=(255,255,255,200),width=3,joint='curve');return l
def shine(im,t,t0,dur=.5):
    v=(t-t0)/dur
    if 0<v<1:
        x=-200+1950*v;m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
        d.polygon([(x,0),(x+100,0),(x-40,H),(x-140,H)],fill=130);d.polygon([(x+130,0),(x+155,0),(x+15,H),(x-10,H)],fill=90)
        w=Image.new('RGBA',(W,H),WHITE+(0,));w.putalpha(ImageChops.multiply(m,im.getchannel('A').point(lambda v:255 if v>240 else 0)));im.alpha_composite(w)
LOGO=Image.open(HERE+C['logo_file']).convert('RGBA')
if C['logo_crop']:LOGO=LOGO.crop(tuple(C['logo_crop']))
def badge(kind,D=380,rim=LIL):
    S=D*2;m=Image.new('L',(S,S));d=ImageDraw.Draw(m)
    def shape(i):
        if kind=='hex':return [(S/2+(S/2-i)*math.cos(math.pi/3*k),S/2+(S/2-i)*math.sin(math.pi/3*k)) for k in range(6)]
        return [(S/2+(S/2-i)*math.cos(k/90*math.tau),S/2+(S/2-i)*math.sin(k/90*math.tau)) for k in range(90)]
    o=Image.new('RGBA',(S,S));ImageDraw.Draw(o).polygon(shape(4),fill=rim+(255,));ImageDraw.Draw(o).polygon(shape(22),fill=DARK+(255,))
    d.polygon(shape(34),fill=255);o.paste(LOGO.resize((S,S),1),(0,0),m)
    return o.resize((D,D),Image.LANCZOS)
RND=badge('round');HEX=badge('hex')
def stamp_img(im,img,cx,cy,sc=1,sx=1,rot=0,col=PUR,k=1.0):
    w,h=int(img.width*sc*sx),int(img.height*sc)
    if w<4 or h<4:return
    f=img.resize((w,h),1)
    if rot:f=f.rotate(rot,Image.BICUBIC,expand=True)
    l=new();l.paste(f,(int(cx-f.width/2),int(cy-f.height/2)),f);put(im,l,col,r=40,k=k)
def fit(t,size,maxw,p=ANTON):
    while F(size,p).getlength(t)>maxw:size-=2
    return F(size,p)
def letters(text,cx,cy,size,maxw,fill=WHITE,fn=None,p=ANTON,depth=tuple(K['letter_shadow'])):
    f=fit(text,size,maxw,p);x=cx-f.getlength(text)/2;l=new()
    n=max(1,len(text)-1)
    for i,ch in enumerate(text):
        a,dx,dy,s=fn(i,i/n) if fn else (1,0,0,1)
        w=f.getlength(ch)
        if a>0 and ch!=' ' and s>.05:
            g=Image.new('RGBA',(int(w)+60,int(f.size*1.7)));d=ImageDraw.Draw(g);gx,gy=g.width/2,g.height/2
            for o in (9,6,3):d.text((gx+o*.4,gy+o),ch,font=f,anchor='mm',fill=depth+(255,),stroke_width=5,stroke_fill=depth+(255,))
            d.text((gx,gy),ch,font=f,anchor='mm',fill=fill+(255,),stroke_width=2,stroke_fill=DARK+(255,))
            if s!=1:g=g.resize((max(1,int(g.width*s)),max(1,int(g.height*s))),1)
            if a<1:g=fade(g,a)
            l.paste(g,(int(x+w/2+dx-g.width/2),int(cy+dy-g.height/2)),g)
        x+=w
    return l
def chip(im,text,cx,u,typ=1,fill=DARK,rim=PUR,y=312):
    if u<=0:return
    f=fit(text,48,800,POP);w=f.getlength(text);h=(w/2+40)*back(cl(u))
    if h<30:return
    l=new();d=ImageDraw.Draw(l);d.rounded_rectangle((cx-h,y-32,cx+h,y+32),32,fill=fill+(245,),outline=rim+(255,),width=5)
    d.text((cx-w/2,y),text[:int(len(text)*cl(typ))],font=f,anchor='lm',fill=WHITE+(255,));put(im,l,rim,r=18,k=.8)
def sparks(im,t,t0,x,y,seed,cols=(LIL,WHITE),n=34,dur=.6,g=200,conf=False):
    v=(t-t0)/dur
    if not 0<v<1:return
    R=random.Random(seed);l=new();d=ImageDraw.Draw(l)
    for i in range(n):
        a=R.uniform(0,math.tau);q=R.uniform(80,420)*out(v);px=x+math.cos(a)*q;py=y+math.sin(a)*q*.55+g*v*v;s=R.uniform(7,15)*(1-v)
        c=cols[i%len(cols)]+(255,)
        if conf:
            an=a+v*12;d.line((px,py,px+math.cos(an)*s*2.6,py+math.sin(an)*s*2.6),fill=c,width=int(s)+2)
        else:d.ellipse((px-s,py-s,px+s,py+s),fill=c)
    put(im,l,cols[0],r=16,k=1.6)
def tick(im,cx,cy,r,u,ring=1):
    l=new();d=ImageDraw.Draw(l)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(4,40,24,int(255*cl(ring*1.5))))
    d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*cl(ring),fill=GRN+(255,),width=int(r*.14))
    pts=[(cx-r*.48,cy+r*.02),(cx-r*.12,cy+r*.36),(cx+r*.52,cy-r*.32)]
    def line(a,b,k):
        if k>0:
            e=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k);w=r*.2;d.line([a,e],fill=WHITE+(255,),width=int(w))
            for p in (a,e):d.ellipse((p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2),fill=WHITE+(255,))
    line(pts[0],pts[1],cl(u*2.4));line(pts[1],pts[2],cl((u-.4)*1.7));put(im,l,GRN,r=36,k=1.1)
BX=[(230,82),(1450,82),(1515,147),(1515,362),(230,362)]
CAP=[(220,80),(1400,80)]+[(1400+141*math.sin(a/20*math.pi),222-142*math.cos(a/20*math.pi)) for a in range(1,20)]+[(1400,364),(220,364)]
SLANT=[(250,78),(1520,78),(1420,366),(150,366)]
ARROW=[(230,82),(1430,82),(1522,222),(1430,362),(230,362)]
LX,TX=215,938
# ---------------- ZEROX GFX ----------------
def bolt(d,a,b,R,w=9,col=WHITE,j=34):
    pts=[a]
    for i in range(1,11):
        k=i/11;pts.append((a[0]+(b[0]-a[0])*k+R.uniform(-j,j),a[1]+(b[1]-a[1])*k+R.uniform(-j,j)))
    d.line(pts+[b],fill=col+(255,),width=w,joint='curve')
def thunder(t):
    im=new();R=random.Random(int(t*15));l=new();d=ImageDraw.Draw(l)
    if t<.5:
        bolt(d,(LX+R.randint(-200,200),0),(LX,CY),R,16);bolt(d,(TX,0),(LX,CY),R,8);put(im,l,PUR,r=60,k=3)
    if t>.3:
        u=back(pr(t,.3,.35));b=bar(ARROW);put(im,scale(b,.2+.8*u,TX,CY),PUR,k=.7+.3*math.sin(t*14))
    if t>.6:
        def fn(i,q):
            v=pr(t,.6+i*.07,.2);return (v,0,-(1-v)*130,1+(1-v)*.8)
        im.alpha_composite(letters(C['title'],TX-10,185,185,880,fn=fn))
    chip(im,C['line2'],TX,pr(t,1.35,.3),pr(t,1.4,.5))
    if t>.9:
        e=new();d=ImageDraw.Draw(e);E=ARROW+[ARROW[0]]
        for k in range(3):
            s=int(t*11+k*2)%5;a,b=E[s],E[s+1];q=(t*2.3+k*.33)%.6
            f=lambda v:(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)
            bolt(d,f(q),f(q+.4),R,6,j=17)
        put(im,e,PUR,r=30,k=2.6)
    ring=new();d=ImageDraw.Draw(ring)
    for k in range(3):d.arc((LX-205,CY-205,LX+205,CY+205),t*420+k*120,t*420+k*120+70,fill=LIL+(int(255*pr(t,.35,.3)),),width=12)
    stamp_img(im,RND,LX,CY,back(pr(t,.15,.4))*(1+.025*math.sin(t*12)));put(im,ring,PUR,r=24,k=2)
    sparks(im,t,.42,LX,CY,1);sparks(im,t,1.9,TX,CY,2)
    if .3<t<.7:
        s=26*(1-pr(t,.3,.4));im=move(im,R.uniform(-s,s),R.uniform(-s,s))
    shine(im,t,2.3);return im
def liquid(t):
    im=new();u=back(pr(t,.15,.5))
    if t>.15:
        shell=bar(CAP,LIL,grad(C['liquid_shell_gradient']))
        lv=360-300*out(pr(t,.45,1.1));m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon(CAP,fill=255)
        for amp,sp,col,off in ((20,7,tuple(K['liquid_back']),-14),(15,-9,tuple(K['liquid_front']),10)):
            pts=[(x,lv+off+amp*math.sin(x/95+t*sp)) for x in range(0,W+20,16)]
            wm=Image.new('L',(W,H));ImageDraw.Draw(wm).polygon(pts+[(W,H),(0,H)],fill=255)
            shell.paste(Image.new('RGBA',(W,H),col+(255,)),(0,0),ImageChops.multiply(wm,m))
        d=ImageDraw.Draw(shell);R=random.Random(5)
        for i in range(30):
            x=R.uniform(400,1470);r=R.uniform(5,16);y=360-((t*R.uniform(80,220)+R.uniform(0,300))%280)
            if y>lv+20:d.ellipse((x-r,y-r,x+r,y+r),outline=(235,210,255,190),width=3)
        d.line(CAP+CAP[:2],fill=LIL+(255,),width=12,joint='curve')
        put(im,scale(shell,max(.05,u),LX,CY),PUR,k=1)
    if t>1:
        def fn(i,q):
            v=pr(t,1+i*.055,.4);wave=14*math.sin(t*9-i*.7) if t>1.9 else 0
            return (cl(v*3),0,(1-back(v))*170+wave,1)
        im.alpha_composite(letters(C['title'],TX-10,183,185,880,fn=fn))
    chip(im,C['line2'],TX,pr(t,1.6,.3),pr(t,1.65,.5),rim=LIL)
    w=.09*math.exp(-3*max(0,t-.4))*math.sin(t*26)
    stamp_img(im,RND,LX,CY,back(pr(t,0,.5)),sx=1+w)
    sparks(im,t,.3,LX,CY,8,g=320);shine(im,t,2.25);return im
def racer(t):
    im=new();v=out(pr(t,.1,.5));dx=1700*(1-v)
    if t<.75:
        l=new();d=ImageDraw.Draw(l);R=random.Random(4)
        for i in range(24):
            y=R.uniform(70,370);x=(R.uniform(0,1600)-t*4200)%1900-200;d.line((x,y,x+R.uniform(150,380),y),fill=(LIL if i%3 else WHITE)+(int(255*(1-pr(t,.5,.25))),),width=R.randint(4,10))
        put(im,l,PUR,r=20,k=2)
    b=bar(SLANT,WHITE);d=ImageDraw.Draw(b)
    ch=new();c=ImageDraw.Draw(ch)
    for k in range(-1,4):
        x=1290+k*55+(t*190)%55;c.line([(x,100),(x+55,222),(x,344)],fill=tuple(K['chevron'])+(int(150*cl(1-abs(x-1360)/170)),),width=20)
    b.alpha_composite(ch);put(im,move(b,dx),PUR)
    if t>.55:
        def fn(i,q):
            e=out(pr(t,.55+i*.05,.25));return (e,(1-e)*600,0,1)
        im.alpha_composite(letters(C['title'],TX-70,183,180,800,fn=fn))
    chip(im,C['line2'],TX-90,pr(t,1.25,.3),pr(t,1.3,.5),rim=WHITE)
    e=out(pr(t,0,.65));stamp_img(im,RND,-200+(LX+200)*e,CY,rot=720*(1-e) if e<1 else 0)
    sparks(im,t,.62,LX+150,330,11);shine(im,t,1.7,.4);shine(im,t,2.35,.4);return im
# ---------------- PAYMENT RECEIVED ----------------
def ptitle(t,t0,cx,style,maxw=870,fill=WHITE):
    def fn(i,q):
        v=pr(t,t0+i*.03,.3)
        if style=='rise':return (v,0,(1-back(v))*120,1)
        if style=='pop':return (cl(v*3),0,0,max(.01,back(v)))
        if style=='drop':return (cl(v*3),0,-(1-back(v))*150,1)
        return (cl(v*3),(1-out(v))*260,0,1)
    return letters(C['pay_title'],cx,183,160,maxw,fill=fill,fn=fn)
def coinimg(D=110):
    c=Image.new('RGBA',(D,D));d=ImageDraw.Draw(c);d.ellipse((1,1,D-2,D-2),fill=(190,120,10,255));d.ellipse((8,8,D-9,D-9),fill=GOLD+(255,),outline=(255,240,170,255),width=4)
    d.text((D/2,D/2),'₹',font=F(D*.58,POP),anchor='mm',fill=(130,70,0,255));return c
COIN=coinimg()
def pay_coins(t):
    im=new();hit=sum(math.exp(-((t-h)/.04)**2) for h in (.45,.6,.75,.9))
    if t>.7:
        put(im,scale(bar(BX,GOLD),.3+.7*back(pr(t,.7,.4)),LX,CY),PUR)
    if t>1:im.alpha_composite(ptitle(t,1,TX,'pop'))
    chip(im,C['pay_line2'],TX,pr(t,1.55,.3),pr(t,1.6,.5),rim=GOLD)
    stamp_img(im,RND,LX,CY+10*hit,back(pr(t,0,.35))*(1+.05*hit),col=GOLD,k=.6+hit)
    R=random.Random(9)
    for i in range(12):
        t0=.12+i*.055;v=(t-t0)/.38
        if 0<v<1:
            sx=LX+R.uniform(-190,260);stamp_img(im,COIN,sx+(LX-sx)*v,-60+(CY+40)*v*v,sx=max(.15,abs(math.cos(v*9+i))),col=GOLD)
    for i in range(9):
        x=520+i*118;v=((t*.9+i*.37)%1)
        if t>1.7:stamp_img(im,COIN,x,-50+170*v,sc=.42*math.sin(math.pi*v),sx=max(.15,abs(math.cos(t*7+i))),col=GOLD,k=.7)
    tick(im,LX+135,CY+112,66*back(pr(t,1.35,.3)),pr(t,1.45,.35)) if t>1.4 else None
    sparks(im,t,.95,LX,CY,6,(GOLD,WHITE));shine(im,t,2.25);return im
def paid():
    l=Image.new('RGBA',(330,190));d=ImageDraw.Draw(l);d.rounded_rectangle((8,8,322,182),28,fill=(6,50,30,240),outline=GRN+(255,),width=14)
    d.rounded_rectangle((30,30,300,160),14,outline=GRN+(255,),width=4);d.text((165,95),C['stamp_text'],font=F(120),anchor='mm',fill=WHITE+(255,));return l
PAID=paid()
def pay_stamp(t):
    im=new();u=out(pr(t,.05,.4))
    put(im,clip(bar(SLANT,LIL),(int(768-800*u),0,int(768+800*u),H)),PUR)
    if t>.4:im.alpha_composite(ptitle(t,.4,745,'drop',760))
    chip(im,C['pay_line2'],725,pr(t,.95,.3),pr(t,1,.45))
    stamp_img(im,HEX,190,CY,back(pr(t,.1,.4))*.95)
    if t>1.45:
        v=pr(t,1.45,.2);stamp_img(im,PAID,1320,205,sc=1+2.2*(1-v)**2,rot=13,col=GRN,k=.9)
    v=(t-1.65)/.4
    if 0<v<1:
        l=new();rx,ry=120+420*v,60+210*v;ImageDraw.Draw(l).ellipse((1320-rx,205-ry,1320+rx,205+ry),outline=GRN+(int(255*(1-v)),),width=12);put(im,l,GRN)
    sparks(im,t,1.65,1320,205,12,(GRN,WHITE),44)
    if 1.64<t<1.95:
        s=30*(1-pr(t,1.64,.31));R=random.Random(int(t*30));im=move(im,R.uniform(-s,s),R.uniform(-s,s))
    shine(im,t,2.3);return im
def pay_verify(t):
    im=new();done=t>1.3;sx=1
    if 1.15<t<1.45:sx=max(.03,abs(t-1.3)/.15)
    card=bar(CAP,GRN if done else LIL,grad(C['success_gradient']) if done else BODY)
    d=ImageDraw.Draw(card)
    if not done:
        p=out(pr(t,.2,.9));d.text((TX-10,160),'%s  %d%%'%(C['verify_text'],int(p*100)),font=F(100),anchor='mm',fill=WHITE+(255,))
        d.rounded_rectangle((520,260,1350,310),25,fill=(8,0,18,255),outline=LIL+(255,),width=4)
        d.rounded_rectangle((528,268,578+764*p,302),17,fill=PUR+(255,))
    else:
        card.alpha_composite(ptitle(t,1.35,TX,'side'));chip(card,C['pay_line2'],TX,pr(t,1.8,.3),pr(t,1.85,.4),rim=GRN)
    o=back(pr(t,0,.35))
    put(im,scale(card,max(.05,o*sx),TX-60,CY) if sx==1 else card.resize((W,max(2,int(H*sx)))).transform((W,H),Image.AFFINE,(1,0,0,0,1,-(H-int(H*sx))/2)),GRN if done else PUR)
    if not done:
        stamp_img(im,RND,LX,CY,o)
        l=new();ImageDraw.Draw(l).arc((LX-202,CY-202,LX+202,CY+202),t*600,t*600+110,fill=LIL+(255,),width=14);put(im,l,PUR,r=20,k=2)
    else:
        tick(im,LX,CY,185*back(pr(t,1.3,.35)),pr(t,1.45,.4)) if t>1.33 else None
    sparks(im,t,1.45,LX,CY,21,(GRN,WHITE,LIL),50,.8,conf=True);shine(im,t,2.3);return im
def note():
    n=Image.new('RGBA',(150,82));d=ImageDraw.Draw(n);d.rounded_rectangle((1,1,148,80),10,fill=(30,170,100,255),outline=(200,255,220,255),width=4)
    d.ellipse((50,16,100,66),fill=(200,255,220,255));d.text((75,41),'₹',font=F(36,POP),anchor='mm',fill=(10,90,50,255));return n
NOTE=note()
def pay_cash(t):
    im=new();u=back(pr(t,.2,.45));R=random.Random(15)
    def notes(front):
        for i in range(16):
            t0=i*.07 if i<9 else 1.75+(i-9)*.07;v=(t-t0)/.75;y=R.uniform(40,400);ph=R.uniform(0,6)
            if 0<v<1 and (i%3==0 and i<9)==front:stamp_img(im,NOTE,-90+1720*v,y+40*math.sin(v*7+ph),sc=1 if front else .75,rot=24*math.sin(v*9+ph),col=GRN,k=.6)
    R=random.Random(15);notes(False)
    if t>.2:put(im,scale(bar(ARROW,GRN),max(.05,u),TX,CY),PUR)
    if t>.6:
        def fn(i,q):
            v=pr(t,.6+i*.045,.35);f=abs(math.cos((1-v)*math.pi*2.5))
            return (cl(v*4),0,0,max(.08,f))
        im.alpha_composite(letters(C['pay_title'],TX-10,183,160,870,fn=fn))
    chip(im,C['pay_line2'],TX,pr(t,1.4,.3),pr(t,1.45,.5),rim=GRN)
    s=back(pr(t,0,.45));flip=math.cos(math.tau*pr(t,1.55,.6))
    stamp_img(im,RND,LX,CY,s,sx=max(.08,abs(flip)),col=GRN,k=.8)
    if t>2.15:tick(im,LX+135,CY+112,66*back(pr(t,2.15,.25)),pr(t,2.2,.3))
    R=random.Random(15);notes(True);shine(im,t,2.35);return im
ALL={'02_thunder':thunder,'03_liquid':liquid,'04_racer':racer,
'06_pay_coins':pay_coins,'07_pay_stamp':pay_stamp,'08_pay_verify':pay_verify,'09_pay_cash':pay_cash}
def build(name):
    fr=HERE+f'build/frames/{name}/';os.makedirs(fr,exist_ok=True)
    for i in range(N):
        ALL[name](i/30).convert('RGBa').resize((512,148),Image.LANCZOS).convert('RGBA').save(fr+f'{i:03}.png')
    o=HERE+f'build/{name}.webm'
    for br in (650,550,460,380,300,240,190):
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',fr+'%03d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-auto-alt-ref','0','-b:v',f'{br}k','-deadline','good','-cpu-used','1','-an',o],check=True)
        if os.path.getsize(o)<256000:break
    print(name,os.path.getsize(o),flush=True)
if __name__=='__main__':
    names=sys.argv[1:] or list(ALL)
    with Pool(min(len(names),os.cpu_count())) as p:p.map(build,names)
