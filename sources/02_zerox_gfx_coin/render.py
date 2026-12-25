import math,random,subprocess,os,json,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
CFG=json.load(open(HERE+(sys.argv[1] if len(sys.argv)>1 else 'config.json'),encoding='utf-8'))
K={k:(v if isinstance(v[0],list) else tuple(v)) for k,v in CFG['colors'].items()}
S=lambda n:[(p,tuple(c)) for p,c in K[n]]
AL=lambda n:K[n]+(255,)
TM=CFG['timing']
FR=HERE+'build/frames/';shutil.rmtree(FR,ignore_errors=True);os.makedirs(FR)
W,H=1536,444;CY=222
A=HERE+CFG['fonts']['title'];P=HERE+CFG['fonts']['line2']
F=lambda s,p=A:ImageFont.truetype(p,s)
cl=lambda v:max(0.,min(1.,v))
out=lambda v:1-(1-cl(v))**3
io=lambda v:cl(v)**2*(3-2*cl(v))
def back(v):
    v=cl(v)-1;return 1+v*v*(2.4*v+1.4)
new=lambda s=(W,H):Image.new('RGBA',s)
def vgrad(size,stops):
    w,h=size;y=np.linspace(0,1,h)
    g=np.stack([np.interp(y,[s[0] for s in stops],[s[1][k] for s in stops]) for k in range(3)],1)
    return Image.fromarray(np.repeat(g[:,None,:],w,1).astype(np.uint8)).convert('RGBA')
GOLD=S('gold_metal')
def masked(img,m):
    o=img.copy();o.putalpha(ImageChops.multiply(o.split()[3],m));return o
def bevel(m,depth=5):
    soft=np.array(m.filter(ImageFilter.GaussianBlur(depth)),float)
    gy,gx=np.gradient(soft);lit=(gx+gy)*depth*.022
    a=np.array(m,float)/255
    def lay(c,v):
        l=Image.new('RGBA',m.size,c+(0,));l.putalpha(Image.fromarray((np.clip(v,0,1)*a*255).astype(np.uint8)));return l
    return lay(K['bevel_light'],lit),lay(K['bevel_shadow'],-lit)
def glow(im,l,col,r,k):
    s=(W//4,H//4);al=l.split()[3].resize(s,Image.BILINEAR).filter(ImageFilter.GaussianBlur(r/4)).point(lambda v:min(255,int(v*k)))
    g=Image.new('RGBA',s,col+(0,));g.putalpha(al);im.alpha_composite(g.resize((W,H),Image.BILINEAR))
# ---------- coin ----------
D=390
def disc(face):
    c=new((D,D));m=Image.new('L',(D*2,D*2));ImageDraw.Draw(m).ellipse((4,4,D*2-4,D*2-4),fill=255);m=m.resize((D,D),1)
    c.alpha_composite(masked(vgrad((D,D),GOLD),m))
    hi,sh=bevel(m,7);c.alpha_composite(hi);c.alpha_composite(sh)
    n=D-44;fm=Image.new('L',(n*2,n*2));ImageDraw.Draw(fm).ellipse((2,2,n*2-2,n*2-2),fill=255);fm=fm.resize((n,n),1)
    fc=face.resize((n,n),1);fc.putalpha(fm);c.alpha_composite(fc,(22,22))
    d=ImageDraw.Draw(c);d.ellipse((20,20,D-21,D-21),outline=(70,35,0,255),width=5)
    return c
src=Image.open(HERE+CFG['logo_file']).convert('RGBA')
FRONT=disc(src.crop(tuple(CFG['logo_crop'])) if CFG['logo_crop'] else src)
def tickface():
    n=600;y,x=np.mgrid[0:n,0:n];r=np.hypot(x-n*.42,y-n*.36)/n
    g=np.clip(1-r*1.25,0,1)[...,None]
    a=np.array(K['tick_dark'])*(1-g)+np.array(K['tick_bright'])*g
    im=Image.fromarray(a.astype(np.uint8)).convert('RGBA');d=ImageDraw.Draw(im);pts=[(150,315),(262,420),(458,200)]
    for off,c in ((16,AL('tick_shadow')),(0,(255,255,255,255))):
        d.line([(px,py+off) for px,py in pts],fill=c,width=82,joint='curve')
        for px,py in pts:d.ellipse((px-41,py-41+off,px+41,py+41+off),fill=c)
    return im
BACK=disc(tickface())
def coin(im,cx,cy,sc,ang,glowk=1.0):
    c=math.cos(ang);face=FRONT if c>=0 else BACK
    w=max(10,int(D*sc*abs(c)));h=int(D*sc)
    if h<8:return
    th=int(30*sc*abs(math.sin(ang)));sg=1 if math.sin(ang)*c>=0 else -1
    body=new()
    edge=Image.new('RGBA',(w,h));m=face.split()[3].resize((w,h),1)
    edge=masked(vgrad((w,h),S('coin_edge')),m)
    for i in range(th,0,-3):body.alpha_composite(edge,(int(cx-w/2+sg*i),int(cy-h/2))) if 0<=cx-w/2+sg*i and 0<=cy-h/2 else body.paste(edge,(int(cx-w/2+sg*i),int(cy-h/2)),edge)
    f=face.resize((w,h),1)
    sh=.55+.45*abs(c);r,g,b,a=f.split();f=Image.merge('RGBA',[p.point(lambda v:int(v*sh)) for p in (r,g,b)]+[a])
    body.paste(f,(int(cx-w/2),int(cy-h/2)),f)
    glow(im,body,K['coin_glow'],40,.9*glowk);im.alpha_composite(body)
# ---------- bar ----------
BX0,BX1,BT,BB=250,1510,82,362
def barshape(right,inset=0):
    m=Image.new('L',(W*2,H*2));d=ImageDraw.Draw(m);t,b=BT+inset,BB-inset
    d.polygon([(p*2,q*2) for p,q in [(BX0,t),(right-92-inset*.4,t),(right-inset*1.6,CY),(right-92-inset*.4,b),(BX0,b)]],fill=255)
    return m.resize((W,H),1)
def make_bar(right):
    m=barshape(right);inner=barshape(right,14);l=new()
    gold=new();gold.paste(vgrad((W,BB-BT),GOLD),(0,BT));l.alpha_composite(masked(gold,m))
    hi,sh=bevel(m,5);l.alpha_composite(hi);l.alpha_composite(sh)
    body=new();body.paste(vgrad((W,BB-BT),S('bar_body')),(0,BT))
    # soft light streaks
    st=new();d=ImageDraw.Draw(st)
    for x,wd,al in [(560,70,30),(700,24,45),(1180,110,22),(1340,20,38)]:d.polygon([(x,BT),(x+wd,BT),(x+wd-150,BB),(x-150,BB)],fill=K['bar_streak']+(al,))
    body.alpha_composite(st.filter(ImageFilter.GaussianBlur(6)))
    gl=new();ImageDraw.Draw(gl).rounded_rectangle((BX0,BT+18,max(BX0+10,right-110),BT+60),20,fill=(255,255,255,30));body.alpha_composite(gl.filter(ImageFilter.GaussianBlur(9)))
    l.alpha_composite(masked(body,inner))
    rim=ImageChops.subtract(inner,inner.filter(ImageFilter.MinFilter(7)));r=Image.new('RGBA',(W,H),K['bar_rim']+(0,));r.putalpha(rim);l.alpha_composite(r)
    return l,m
FULL=make_bar(BX1)
# ---------- text ----------
def gold_text(t,size,maxw,grad):
    while F(size).getlength(t)>maxw:size-=2
    w=int(F(size).getlength(t))+60;h=int(size*1.55)
    m=Image.new('L',(w,h));ImageDraw.Draw(m).text((w/2,h/2),t,font=F(size),fill=255,anchor='mm')
    l=new((w,h));d=ImageDraw.Draw(l)
    for o in range(11,0,-1):d.text((w/2+o*.4,h/2+o),t,font=F(size),fill=AL('title_shadow'),anchor='mm',stroke_width=4,stroke_fill=AL('title_outline'))
    g=new((w,h));top=int(h/2-size*.48);g.paste(vgrad((w,int(size*.98)),grad),(0,top))
    l.alpha_composite(masked(g,m));hi,sh=bevel(m,3);l.alpha_composite(hi);l.alpha_composite(sh)
    return l
T=gold_text(CFG['title'],176,930,GOLD)
TX,TY=938,188
TL=new();TL.paste(T,(int(TX-T.width/2),int(TY-T.height/2)))
SUB=('DM  '+CFG['dm_id']) if CFG['dm_id'] else CFG['store_name']
SFS=50
while F(SFS,P).getlength(SUB)>820:SFS-=1
def star(im,x,y,s,col=(255,255,255)):
    if s<3:return
    l=new();d=ImageDraw.Draw(l);k=s*.13
    d.polygon([(x,y-s),(x+k,y-k),(x+s,y),(x+k,y+k),(x,y+s),(x-k,y+k),(x-s,y),(x-k,y-k)],fill=col+(255,))
    glow(im,l,K['star_glow'],24,2.4);im.alpha_composite(l)
def swoosh(t,front):
    u=(t-TM['swoosh_start'])/TM['swoosh']
    l=new()
    if not 0<u<1:return l
    d=ImageDraw.Draw(l);head=-200+560*io(u)
    for i in range(80):
        a=math.radians(head-i*2.4);isf=math.sin(a)>0
        if isf!=front:continue
        a2=math.radians(head-(i+1)*2.4);k=(1-i/80)*math.sin(math.pi*u)**.4
        for off,col,wd in ((0,K['swoosh_white'],18),(34,K['swoosh_gold'],12)):
            p=lambda an:(768+(300+off)*math.cos(an),236+(78+off*.35)*math.sin(an)-60*math.cos(an)*.5)
            d.line([p(a),p(a2)],fill=col+(int(255*k),),width=max(1,int(wd*k)))
    return l
def scene(t):
    im=new()
    # coin path
    if t<TM['coin_move_start']:
        cx=768;cy=CY+330*(1-back(t/TM['coin_rise']));sc=.55+.45*out(t/.6);ang=4*math.pi*out(t/TM['coin_spin'])
    else:
        u=(t-TM['coin_move_start'])/TM['coin_move'];cx=768+(206-768)*back(u)if u<1 else 206;cy=CY;sc=1
        ang=4*math.pi
    if TM['tick_flip_start']<t<TM['tick_flip_start']+TM['tick_flip']: ang=4*math.pi+2*math.pi*io((t-TM['tick_flip_start'])/TM['tick_flip'])   # flips through the green tick
    breathe=1+.012*math.sin(max(0,t-1.5)*5)
    sw=swoosh(t,False);glow(im,sw,K['swoosh_glow'],34,2.2);im.alpha_composite(sw)
    # bar slides out of the coin
    if t>TM['bar_start']:
        u=out((t-TM['bar_start'])/TM['bar_open']);right=int(cx+200+(BX1-cx-200)*u)
        bar,m=FULL if u>=1 else make_bar(right)
        cut=Image.new('L',(W,H));ImageDraw.Draw(cut).rectangle((int(cx),0,W,H),fill=255)
        bar=masked(bar,cut)
        glow(im,bar,K['bar_glow'],34,.55+.2*math.sin(t*6));im.alpha_composite(bar)
        if u<1:
            fl=new();ImageDraw.Draw(fl).ellipse((right-130,CY-150,right+10,CY+150),fill=K['bar_flash']+(int(200*(1-u)),));glow(im,masked(fl,m),K['bar_flash_glow'],30,1.3)
    # title ignites from the middle
    if t>TM['title_start']:
        u=out((t-TM['title_start'])/TM['title_open']);half=int(500*u)
        cut=Image.new('L',(W,H));ImageDraw.Draw(cut).rectangle((TX-half,0,TX+half,H),fill=255);cut=cut.filter(ImageFilter.GaussianBlur(14))
        tl=masked(TL,cut)
        glow(im,tl,K['title_glow'],30,.9+1.6*(1-cl((t-TM['title_start'])/.8)));im.alpha_composite(tl)
        if u<.98:
            e=new();d=ImageDraw.Draw(e)
            for x in (TX-half,TX+half):d.ellipse((x-13,TY-95,x+13,TY+95),fill=K['title_flare']+(int(255*(1-u**3)),))
            glow(im,e,K['title_flare_glow'],44,2.6)
    if t>TM['line2_start']:
        u=back((t-TM['line2_start'])/.35);s=F(SFS,P).getlength(SUB)
        d=ImageDraw.Draw(im);half=(s/2+44)*u
        if half>8:
            chip=new();ImageDraw.Draw(chip).rounded_rectangle((TX-half,281,TX+half,343),31,fill=K['chip_fill']+(240,),outline=AL('chip_border'),width=5);im.alpha_composite(chip)
        n=int(cl((t-TM['typing_start'])/TM['typing'])*len(SUB))
        if n:ImageDraw.Draw(im).text((TX-s/2,312),SUB[:n],font=F(SFS,P),fill=AL('chip_text'),anchor='lm')
    coin(im,cx,cy,sc*breathe if t>1.5 else sc,ang,1+.35*math.sin(t*6))
    sw=swoosh(t,True);glow(im,sw,K['swoosh_glow'],34,2.2);im.alpha_composite(sw)
    # shine
    for t0 in (TM['shine_start'],):
        if t0<t<t0+.55:
            x=-150+1900*(t-t0)/.55
            m=Image.new('L',(W,H));d=ImageDraw.Draw(m);d.polygon([(x,0),(x+90,0),(x-60,H),(x-150,H)],fill=150);d.polygon([(x+120,0),(x+145,0),(x-5,H),(x-30,H)],fill=110)
            wh=Image.new('RGBA',(W,H),(255,255,255,0));wh.putalpha(ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(5)),im.split()[3].point(lambda v:255 if v>235 else 0)));im.alpha_composite(wh)
    # tick badge stays on the coin
    if t>TM['badge_start']:
        u=back((t-TM['badge_start'])/.25);r=int(50*u)
        if r>6:
            b=BACK.resize((r*2,r*2),1);im.alpha_composite(b,(int(cx+142-r),int(cy+132-r)))
    for (x,y,t0) in [(352,96,1.45),(1478,92,1.75),(1420,352,2.1),(72,340,2.45),(330,70,2.6)]:
        v=(t-t0)/.45
        if 0<v<1:star(im,x,y,52*math.sin(math.pi*v))
    if 2.5<t<2.9:
        r_=random.Random(3);l=new();d=ImageDraw.Draw(l);v=(t-2.5)/.4
        for i in range(26):
            a=r_.uniform(0,6.28);q=(80+r_.uniform(40,170)*out(v));x=206+142+math.cos(a)*q*.8;y=CY+132+math.sin(a)*q*.6;s=8*(1-v)
            d.ellipse((x-s,y-s,x+s,y+s),fill=AL('particle_1') if i%2 else AL('particle_2'))
        glow(im,l,K['particle_glow'],20,2);im.alpha_composite(l)
    return im
for i in range(87):
    t=i/30;sub=14 if t<TM['coin_move_start'] else 8 if t<TM['coin_move_start']+.45 or TM['tick_flip_start']<t<TM['tick_flip_start']+TM['tick_flip'] else 1
    acc=np.zeros((H,W,4),np.float32)
    for k in range(sub):acc+=np.asarray(scene(t+k/sub*.022).convert('RGBa'),np.float32)
    Image.fromarray((acc/sub+.5).astype(np.uint8),'RGBa').convert('RGBA').resize((512,148),Image.LANCZOS).save(FR+f'{i:03}.png')
OUT=HERE+'build/'+CFG['output']
for br in (700,600,500,420,350,280):
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',FR+'%03d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-auto-alt-ref','0','-b:v',f'{br}k','-deadline','best','-an',OUT],check=True)
    if os.path.getsize(OUT)<256000:break
print(OUT,os.path.getsize(OUT),'bytes')
# layer PNGs, exported from the same code (reference copies)
LY=HERE+'assets/layers/'
FRONT.save(LY+'coin_front_logo.png');BACK.save(LY+'coin_back_tick.png');FULL[0].save(LY+'bar.png');T.save(LY+'title_text.png')
def only(draw,name):
    l=new();draw(l);l.save(LY+name+'.png')
def chip(l):
    s_=F(SFS,P).getlength(SUB);d=ImageDraw.Draw(l);h=s_/2+44
    d.rounded_rectangle((TX-h,281,TX+h,343),31,fill=K['chip_fill']+(240,),outline=AL('chip_border'),width=5)
    d.text((TX-s_/2,312),SUB,font=F(SFS,P),fill=AL('chip_text'),anchor='lm')
only(chip,'line2_chip')
only(lambda l:[l.alpha_composite(swoosh(.95,f)) for f in (False,True)],'light_swoosh')
only(lambda l:star(l,768,222,52),'sparkle')
