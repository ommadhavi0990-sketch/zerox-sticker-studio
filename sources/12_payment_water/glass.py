from render import *
import render as r
S=C['sticker'];SC=S['colors'];TM=S['timing'];GOLD=tuple(SC['gold']); RED=tuple(SC['red'])
L=Image.open(HERE+C['logo_file']).convert('RGBA').resize((760,760))
m=Image.new('L',(760,760));ImageDraw.Draw(m).ellipse((6,6,753,753),fill=255);L.putalpha(m)
L=L.resize((380,380),Image.LANCZOS)
BOX=(210,78,1516,366)
M=Image.new('L',(W,H));ImageDraw.Draw(M).rounded_rectangle(BOX,70,fill=255)
def panel(t):
    base=new();base.paste(Image.new('RGBA',(W,H),tuple(SC['panel_bg'])),(0,0),M)
    b=new();d=ImageDraw.Draw(b)
    for x,y,c,ph in ((500,120,RED,0),(1000,340,GOLD,2),(1380,100,RED,4)):
        x+=90*math.sin(t*2+ph);d.ellipse((x-220,y-130,x+220,y+130),fill=c+(150,))
    b=b.filter(ImageFilter.GaussianBlur(70));b.putalpha(ImageChops.multiply(b.getchannel('A'),M));base.alpha_composite(b)
    g=np.zeros((H,W,4),np.uint8);g[...,:3]=255
    g[78:215,:,3]=np.linspace(85,18,137).astype(np.uint8)[:,None]
    g=Image.fromarray(g);g.putalpha(ImageChops.multiply(g.getchannel('A'),M));base.alpha_composite(g)
    d=ImageDraw.Draw(base)
    d.rounded_rectangle(BOX,70,outline=GOLD+(255,),width=8)
    d.rounded_rectangle((220,88,1506,356),60,outline=(255,255,255,120),width=3)
    return base
def frame(t):
    im=new();u=back(pr(t,.15,.5))
    if t>.15:put(im,scale(panel(t),max(.05,u),215,CY),RED,k=.9)
    if t>.6:
        def fn(i,q):
            v=pr(t,.6+i*.04,.35);return (cl(v*3),0,(1-back(v))*120,1)
        im.alpha_composite(letters('PAYMENT RECEIVED',940,175,155,940,fn=fn,depth=(120,20,10)))
    chip(im,'ZEROX BGMI STORE',940,pr(t,1.3,.3),pr(t,1.35,.5),fill=(40,8,12),rim=GOLD,y=300)
    stamp_img(im,L,215,CY,back(pr(t,0,.45))*(1+.02*math.sin(t*8)),col=GOLD)
    if t>1.6:tick(im,405,345,48*back(pr(t,1.6,.3)),pr(t,1.7,.35))
    sparks(im,t,.3,215,CY,3,(GOLD,WHITE));sparks(im,t,1.75,405,345,7,(GOLD,WHITE));shine(im,t,2.2)
    return im
r.ALL['zerox_glass']=frame
if __name__=='__main__':
    build('zerox_glass')
    frame(2.1).convert('RGBa').resize((1536,444)).convert('RGBA').save('build/preview.png')
