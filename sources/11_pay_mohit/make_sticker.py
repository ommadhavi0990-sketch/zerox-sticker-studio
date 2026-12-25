# चलाने के लिए:  python make_sticker.py   (सारी settings config.json में हैं)
import math, random, subprocess, os, shutil, json, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CFG=json.load(open("config.json",encoding="utf-8")); C=CFG["colors"]; T=CFG["timing"]
NAME,LINE1,LINE2,LINE3,PHOTO=(CFG[k] for k in ("name","line1","line2","dm","logo"))
def G(k): return [(p,tuple(c)) for p,c in C[k]]
def K(k): return tuple(C[k])
S=3; W,H=512*S,240*S
FONT=CFG["font"]
def P(pts): return [(x*S,y*S) for x,y in pts]
def new(): return Image.new("RGBA",(W,H),(0,0,0,0))
def vgrad(size,stops):
    w,h=size; g=Image.new("RGBA",(1,h))
    for y in range(h):
        t=y/max(1,h-1)
        for (a,c1),(b,c2) in zip(stops,stops[1:]):
            if a<=t<=b:
                k=(t-a)/(b-a); g.putpixel((0,y),tuple(int(u+(v-u)*k) for u,v in zip(c1,c2))+(255,)); break
    return g.resize((w,h))
def fill(dst,mask,stops):
    bb=mask.getbbox()
    if not bb: return
    g=vgrad((bb[2]-bb[0],bb[3]-bb[1]),stops); layer=new(); layer.paste(g,bb[:2])
    layer.putalpha(mask); dst.alpha_composite(layer)
def pmask(pts):
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(P(pts),fill=255); return m
def glow(layer,color=K("glow"),r=5,strength=1.7):
    a=layer.getchannel("A").filter(ImageFilter.GaussianBlur(r*S)).point(lambda v:min(255,int(v*strength)))
    g=Image.new("RGBA",(W,H),color+(0,)); g.putalpha(a); g.alpha_composite(layer); return g
GOLD=G("gold")

def banner():
    im=new()
    outer=[(120,51),(501,51),(481,118),(501,186),(120,186)]
    fill(im,pmask(outer),GOLD)
    inner=pmask([(120,54),(497,54),(478,118),(497,183),(120,183)])
    fill(im,inner,G("banner_bg"))
    st=new(); d=ImageDraw.Draw(st)
    for x in range(100,600,13):
        d.line(P([(x,183),(x+52,54)]),fill=K("stripe_rgba"),width=4*S)
    st.putalpha(ImageChops.multiply(st.getchannel("A"),inner)); im.alpha_composite(st)
    im=glow(im)
    bar=new(); d=ImageDraw.Draw(bar)
    d.polygon(P([(248,193),(461,193),(455,200),(242,200)]),fill=K("bar_red"))
    d.polygon(P([(468,193),(487,193),(481,200),(462,200)]),fill=K("bar_gold"))
    im.alpha_composite(glow(bar,r=3,strength=.8)); return im

def hexpts(cx,cy,r): return [(cx,cy-r),(cx+.866*r,cy-r/2),(cx+.866*r,cy+r/2),(cx,cy+r),(cx-.866*r,cy+r/2),(cx-.866*r,cy-r/2)]
def text(im,s,size,cx,cy,stops,alpha=1,chars=None,stroke=1.6,width=None):
    f=ImageFont.truetype(FONT,int(size*S))
    mw=(300 if size>15 else 140)*S
    while f.getlength(s)>mw: f=ImageFont.truetype(FONT,f.size-1)
    if width:
        f=ImageFont.truetype(FONT,max(1,int(f.size*min(1.04,width*S/f.getlength(s)))))
    x=cx*S-f.getlength(s)/2; y=cy*S
    s2=s if chars is None else s[:chars]
    if not s2: return
    o=new(); ImageDraw.Draw(o).text((x,y),s2,font=f,anchor="lm",fill=K("text_outline"),stroke_width=int(stroke*S),stroke_fill=K("text_outline"))
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((x,y),s2,font=f,anchor="lm",fill=255); fill(o,m,stops)
    if alpha<1: o.putalpha(o.getchannel("A").point(lambda v:int(v*alpha)))
    im.alpha_composite(o)

def badge():
    im=new(); cx,cy=92,120
    fill(im,pmask(hexpts(cx,cy,100)),GOLD)
    ImageDraw.Draw(im).polygon(P(hexpts(cx,cy,92)),fill=K("ring_dark"))
    hm=pmask(hexpts(cx,cy,85))
    ph=ImageOps.fit(Image.open(PHOTO).convert("RGBA"),(148*S,170*S),Image.LANCZOS,centering=(.5,.4))
    layer=new(); layer.paste(ph,((cx-74)*S,(cy-85)*S))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"),hm)); im.alpha_composite(layer)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([16*S,163*S,168*S,192*S],radius=7*S,fill=K("plate_fill"),outline=K("plate_border"),width=int(1.3*S))
    text(im,NAME,22,92,177.5,G("name"))
    return glow(im)

BANNER,BADGE=banner(),badge()
def star(d,x,y,r,a,col=K("burst_star")):
    k=r*.22
    d.polygon(P([(x,y-r),(x+k,y-k),(x+r,y),(x+k,y+k),(x,y+r),(x-k,y+k),(x-r,y),(x-k,y-k)]),fill=col+(int(a),))
def shine(im,x):
    m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
    d.polygon(P([(x+22,0),(x+40,0),(x-12,240),(x-30,240)]),fill=150)
    m=m.filter(ImageFilter.GaussianBlur(3*S))
    m=ImageChops.multiply(m,im.getchannel("A").point(lambda v:255 if v>200 else 0))
    w=Image.new("RGBA",(W,H),(255,255,255,0)); w.putalpha(m); im.alpha_composite(w)

# हर फ्रेम की टाइमिंग (ओरिजिनल से नापी हुई)
POP={T["badge_start"]+i:v/178 for i,v in enumerate(T["pop_widths"])}
FLIP={T["flip_start"]+i:v/178 for i,v in enumerate(T["flip_widths"])}
def I(k): return {int(a):b for a,b in T[k].items()}
SLIDE,CLIP,SH_HEX=I("slide_x"),I("banner_clip_x"),I("shine_logo_x")
SH_BAN={T["shine_banner_start"]+i:v for i,v in enumerate(T["shine_banner_x"])}
random.seed(7)
BURST=[(random.uniform(0,6.283),random.uniform(75,135),random.uniform(1.8,4)) for _ in range(30)]
TW=T["twinkles_start_end_x_y"]

TMP=tempfile.mkdtemp()
for n in range(1,T["frames"]+1):
    im=new(); dy=3*math.sin(2*math.pi*(n-T["float_start"])/48) if n>=T["float_start"] else 0
    if n>=T["banner_start"]:
        b=BANNER.copy()
        if n in CLIP: b.paste((0,0,0,0),(CLIP[n]*S,0,W,H))
        im.alpha_composite(b)
    if n>=T["line1_start"]:
        k=min(n-T["line1_start"],5)
        text(im,LINE1,30,331+[40,19,8,2,0,0][k],84,G("line1"),alpha=[.3,.55,.7,.82,.93,1][k],width=269)
    if n>=T["line2_start"]:
        k=min(n-T["line2_start"],4)
        text(im,LINE2,27.5,331-[36,17,7,2,0][k],123,G("line2"),alpha=[.3,.55,.75,.9,1][k],width=256)
    if n>=T["dm_start"]:
        text(im,LINE3,18.5,331,158,G("dm"),chars=round((n-T["dm_start"]+1)*len(LINE3)/T["dm_type_frames"]),width=210)
    if n>=T["badge_start"]:
        sx=sy=1
        if n in POP: sx=sy=POP[n]
        if n in FLIP: sx=FLIP[n]
        cx=256 if n<26 else SLIDE.get(n,92)
        cw,ch=max(1,int(W*sx)),max(1,int(H*sy))
        sc=BADGE.resize((cw,ch),Image.LANCZOS)
        lay=new(); lay.paste(sc,(int(cx*S-92*S*sx),int(120*S-120*S*sy)),sc); im.alpha_composite(lay)
    if n in SH_HEX: shine(im,SH_HEX[n])
    if n in SH_BAN: shine(im,SH_BAN[n])
    d=ImageDraw.Draw(im)
    if T["burst"][0]<=n<=T["burst"][1]:
        t=(n-T["burst"][0]+1)/13
        for ang,dist,r in BURST:
            q=1-(1-t)**2
            star(d,(SLIDE.get(n,92 if n>31 else 256)*.5+46)+math.cos(ang)*dist*q,120+math.sin(ang)*dist*q,r*(1-t*.7),255*(1-t*.8))
    for a,z,x,y in TW:
        if a<=n<=z:
            e=math.sin(math.pi*(n-a+.5)/(z-a+1)); star(d,x,y,5.5*e,255*e,K("twinkle_star"))
    if dy:
        im=im.transform((W,H),Image.AFFINE,(1,0,0,0,1,-dy*S),Image.BICUBIC)
    im=im.resize((512,240),Image.LANCZOS)
    if n>T["fade_after"]:
        k=1-(n-T["fade_after"])*T["fade_step"]; im.putalpha(im.getchannel("A").point(lambda v:int(v*k)))
    im.save(f"{TMP}/{n:03d}.png")

for br in (600,540,480,420,360,300):
    base=["ffmpeg","-y","-v","error","-framerate",str(T["fps"]),"-i",f"{TMP}/%03d.png","-c:v","libvpx-vp9","-pix_fmt","yuva420p","-b:v",f"{br}k","-auto-alt-ref","0","-an","-passlogfile",f"{TMP}/pass"]
    subprocess.run(base+["-pass","1","-f","null",os.devnull],check=True)
    subprocess.run(base+["-pass","2",CFG["output"]],check=True)
    if os.path.getsize(CFG["output"])<=255*1024: break
print("बन गया:", CFG["output"], os.path.getsize(CFG["output"])//1024,"KB")
shutil.rmtree(TMP)
