#!/usr/bin/env python3
"""ZEROX GFX animated sticker (512x288, transparent VP9). python render.py"""
import os,json,subprocess,shutil,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open('config.json')); S=2; W,H=512*S,288*S

def clamp(x): return min(max(x,0.0),1.0)
def prog(t,a,b): return clamp((t-a)/(b-a))
def out(x): return 1-(1-x)**4
def back(x): x-=1; return 1+x*x*(2.4*x+1.4)
def inn(x): return x**3
def pm(rgba):  # RGBA uint8 -> premultiplied float BGRA
    a=np.asarray(rgba).astype(np.float32)/255
    return np.dstack([a[...,2::-1]*a[...,3:],a[...,3]])
def over(c,l): c*=1-l[...,3:]; c+=l
def place(c,spr,cx,cy,sx=1,sy=1,ang=0,op=1,clip=None):
    if op<=0.002 or sx<=0.01 or sy<=0.01: return
    h,w=spr.shape[:2]
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,1)
    M=np.diag([sx,sy])@M
    M[:,2]+=np.array([cx*S-sx*w/2,cy*S-sy*h/2])
    l=cv2.warpAffine(spr,M.astype(np.float32),(W,H),flags=cv2.INTER_LINEAR)*op
    if clip is not None: l=l*clip[...,None]
    over(c,l)

# ---------- artwork ----------
def medallion(d=150*S):
    L=Image.open(C['logo']).convert('RGBA').resize((d*2,d*2),Image.LANCZOS)
    m=Image.new('L',L.size,0); ImageDraw.Draw(m).ellipse((4,4,d*2-4,d*2-4),fill=255)
    L.putalpha(m); return pm(L.resize((d,d),Image.LANCZOS))
def ring(d=164*S):
    y,x=np.mgrid[0:d,0:d].astype(np.float32)-d/2+0.5
    r=np.hypot(x,y); th=(np.arctan2(y,x)/(2*np.pi))%1
    band=np.clip(3.2-np.abs(r-d/2+9),0,1)
    glow=np.exp(-((r-d/2+9)/6.0)**2)*0.45
    comet=0.25+0.75*((th*2)%1)**2
    col=np.zeros((d,d,3),np.float32)
    hot=(comet**4)[...,None]
    col[:]=np.array([255,30,140])/255.; col=col*(1-hot)+np.array([1,0.9,0.98])*hot
    a=np.clip(band+glow,0,1)*comet
    return np.dstack([col*a[...,None],a]).astype(np.float32)
POLY=[(100,108),(498,108),(466,180),(100,180)]
def panel():
    k=S*2
    m=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in POLY],fill=255)
    m=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    x=np.linspace(0,1,W,dtype=np.float32)[None,:,None]
    col=np.array([28,6,14])/255.+(np.array([92,12,40])/255.-np.array([28,6,14])/255.)*x
    col=np.broadcast_to(col,(H,W,3)).astype(np.float32)
    body=np.dstack([col*m[...,None],m]).astype(np.float32)
    e=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(e)
    d.line([(100*k,108*k),(498*k,108*k),(466*k,180*k),(100*k,180*k)],fill=255,width=3*k,joint='curve')
    e=np.asarray(e.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    a=np.clip(e+cv2.GaussianBlur(e,(0,0),5*S)*1.6,0,1)
    edge=np.array([255,40,150])/255.+(np.array([255,190,235])/255.-np.array([255,40,150])/255.)*e[...,None]
    over(body,np.dstack([edge*a[...,None],a]).astype(np.float32))
    return body,m
def text(t,font,size,color,shadow=True):
    f=ImageFont.truetype(font,size*S); asc,desc=f.getmetrics()
    w=int(f.getlength(t))+24*S; h=asc+desc+16*S
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    if shadow: d.text((12*S+3*S,8*S+3*S),t,font=f,fill=(10,0,30,190))
    d.text((12*S,8*S),t,font=f,fill=color)
    return pm(im)

MED=medallion(); RING=ring(); PANEL,PMASK=panel()
# name, letter by letter, auto-fitted to the panel
full=C['name1']+' '+C['name2']; size=54
while ImageFont.truetype('name.ttf',size*S).getlength(full)>260*S: size-=1
NF=ImageFont.truetype('name.ttf',size*S)
X0=322-NF.getlength(full)/S/2
letters=[]
for i,ch in enumerate(full):
    if ch==' ': continue
    col=(255,255,255,255) if i<len(C['name1']) else (185,75,255,255)
    cx=X0+(NF.getlength(full[:i])+NF.getlength(ch)/2)/S
    letters.append((text(ch,'name.ttf',size,col),cx))
bb=NF.getbbox(full); asc,desc=NF.getmetrics()
NY=138+((asc+desc+16*S)/2-(8*S+(bb[1]+bb[3])/2))/S
def pill(n):
    f=ImageFont.truetype('dm.ttf',17*S)
    tw=f.getlength(C['dm']); w,h=int(tw)+34*S,28*S
    im=Image.new('RGBA',(w*2,h*2)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,w*2-3,h*2-3),radius=h,fill=(128,35,240,255),outline=(230,190,255,255),width=4)
    im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
    d.text(((w-tw)/2,h/2),C['dm'][:n],font=f,fill=(255,255,255,255),anchor='lm')
    return pm(im)
PILLS=[pill(n) for n in range(len(C['dm'])+1)]
PW=PILLS[0].shape[1]/S
rng=np.random.default_rng(7)
SPARK=[(rng.uniform(30,490),rng.uniform(72,222),rng.uniform(0.6,2.3),rng.uniform(3,7)) for _ in range(9)]
def star(r=16*S):
    y,x=np.mgrid[-r:r+1,-r:r+1].astype(np.float32)/r
    a=np.clip(np.exp(-(np.abs(x)*14+np.abs(y)*2.2))+np.exp(-(np.abs(y)*14+np.abs(x)*2.2))+np.exp(-(x*x+y*y)*30),0,1)
    a*=np.clip(1-np.hypot(x,y),0,1)**0.5
    return np.dstack([a,a*0.82,a*0.93,a]).astype(np.float32)
STAR=star()
XX=np.tile(np.arange(W,dtype=np.float32)/S,(H,1)); YY=np.tile(np.arange(H,dtype=np.float32)[:,None]/S,(1,W))

def frame(t):
    c=np.zeros((H,W,4),np.float32)
    end=C['seconds']
    # panel wipes out of the logo, retracts at the end
    wipe=out(prog(t,0.35,0.95))*(1-inn(prog(t,end-0.48,end-0.18)))
    if wipe>0.002:
        edge=90+420*wipe
        clip=np.clip((edge-XX+(144-YY)*0.45),0,1)
        over(c,PANEL*clip[...,None])
        # light sweeps across the panel
        for a,b in ((1.55,2.15),(2.35,2.9)):
            p=prog(t,a,b)
            if 0<p<1:
                sx=80+480*p
                band=np.exp(-(((XX-sx)+(YY-144)*0.6)/16)**2)*PMASK*clip*0.38
                c[...,:3]+=band[...,None]*c[...,3:]
    # name: letters spring up one by one
    for i,(spr,cx) in enumerate(letters):
        p=prog(t,0.68+i*0.065,1.13+i*0.065)
        q=inn(prog(t,end-0.72+i*0.022,end-0.45+i*0.022))
        wave=-3.5*np.sin(np.pi*prog(t,2.0+i*0.045,2.3+i*0.045))
        y=NY+(1-back(p))*34-q*22+wave
        place(c,spr,cx,y,1,1+0.25*np.sin(np.pi*p)*(1-p),0,clamp(p*3)*(1-q))
    # DM pill slides in then types
    p=prog(t,1.05,1.5); q=inn(prog(t,end-0.62,end-0.34))
    n=int(round(prog(t,1.3,1.95)*len(C['dm'])))
    place(c,PILLS[n],322+(1-back(p))*70-q*50,180,1,1,0,clamp(p*2.5)*(1-q))
    # logo medallion and spinning ring
    p=prog(t,0.02,0.6); q=prog(t,end-0.32,end-0.02)
    s=back(p)*(1-inn(q)) if p>0 else 0
    s*=1+0.025*np.sin((t-0.6)*4.2)*prog(t,0.6,0.9)*(1-prog(t,2.7,3.0))
    ang=(1-out(p))*-200+inn(q)*160
    place(c,RING,90,144,s,s,-t*170,clamp(p*3))
    place(c,MED,90,144,s,s,ang,clamp(p*4))
    # shock ring when the logo lands
    p=prog(t,0.3,0.85)
    if 0<p<1:
        r=np.hypot(XX-90,YY-144); a=np.exp(-((r-(70+55*out(p)))/(1+4*(1-p)))**2)*(1-p)**1.5*0.8
        over(c,np.dstack([a,a*0.6,a*0.85,a]).astype(np.float32))
    for x,y,t0,sz in SPARK:
        p=prog(t,t0,t0+0.55)
        if 0<p<1:
            v=np.sin(np.pi*p); k=v*sz/10
            place(c,STAR,x,y-p*8,k,k,p*60,v)
    return c

shutil.rmtree('frames',ignore_errors=True); os.makedirs('frames')
fps=C['fps']; N=int(round(C['seconds']*fps))
for i in range(N):
    acc=sum(frame((i+j/4*0.7)/fps) for j in range(4))/4      # motion blur
    acc=cv2.resize(acc,(512,288),interpolation=cv2.INTER_AREA)
    a=np.clip(acc[...,3:],0,1)
    rgb=np.where(a>1e-3,acc[...,:3]/np.maximum(a,1e-3),0)
    cv2.imwrite('frames/%04d.png'%i,(np.dstack([rgb,a]).clip(0,1)*255+.5).astype(np.uint8))
for crf in (26,32,38,44,50):                                 # stay under 256 KB
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i','frames/%04d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf',str(crf),'-auto-alt-ref','0','-an','sticker.webm'],check=True)
    if os.path.getsize('sticker.webm')<=256*1024: break
print(os.path.getsize('sticker.webm'),crf,N)
