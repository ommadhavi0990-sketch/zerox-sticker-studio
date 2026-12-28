from glass import *
TG=grad(SC['title_gradient'],h=170).resize((W,170))
G=new();G.paste(TG,(0,90))
def maxf(t):
    im=new();R=random.Random(int(t*15));E=[(280,78),(1446,78),(1516,148),(1516,296),(1446,366),(280,366),(210,296),(210,148),(280,78)]
    if t<.5:
        l=new();d=ImageDraw.Draw(l);bolt(d,(215+R.randint(-200,200),0),(215,CY),R,18);bolt(d,(1400,0),(215,CY),R,9);put(im,l,RED,r=60,k=3)
    u=back(pr(t,.15,.5))
    if t>.15:put(im,scale(panel(t),max(.05,u),215,CY),RED,k=1.2+.4*math.sin(t*12))
    if t>TM['title_start']:
        def fn(i,q):
            v=pr(t,TM['title_start']+i*.04,.25);return (cl(v*3),0,0,1+(1-v)*1.3)
        w=letters(S['title'],945,175,165,930,fn=fn,depth=tuple(SC['title_shadow']))
        a=np.array(w);s=(a[...,:3].min(2)>235)
        a[...,:3][s]=np.array(G.convert('RGB'))[s];put(im,Image.fromarray(a),GOLD,r=22,k=.8)
    chip(im,S['name']+'  \u2022  DM '+S['dm'],955,pr(t,TM['chip_start'],.3),pr(t,TM['chip_type_start'],.5),fill=tuple(SC['chip_fill']),rim=GOLD,y=303)
    if t>.9:
        e=new();d=ImageDraw.Draw(e)
        for k in range(3):
            s=int(t*11+k*3)%8;a,b=E[s],E[s+1];bolt(d,a,b,R,6,j=16)
        put(im,e,GOLD,r=30,k=2.8)
    ring=new();d=ImageDraw.Draw(ring)
    for k in range(3):d.arc((10,CY-205,420,CY+205),t*420+k*120,t*420+k*120+75,fill=GOLD+(int(255*pr(t,.35,.3)),),width=13)
    stamp_img(im,L,215,CY,back(pr(t,0,.45))*(1+.025*math.sin(t*10)),col=RED,k=1.3);put(im,ring,RED,r=24,k=2)
    a=TM['tick_start']
    if t>a:tick(im,405,345,50*back(pr(t,a,.3)),pr(t,a+.1,.35))
    for x,y,t0,sd in ((215,CY,.35,1),(945,175,1.2,2),(405,345,1.75,7),(1440,100,2.0,9)):sparks(im,t,t0,x,y,sd,(GOLD,WHITE),40,.7,conf=sd==2)
    if .55<t<.95:
        s=24*(1-pr(t,.55,.4));im=move(im,R.uniform(-s,s),R.uniform(-s,s))
    [shine(im,t,x,.4) for x in TM['shine']];return im
r.ALL['zerox_max']=maxf
if __name__=='__main__':
    build('zerox_max');maxf(2.1).convert('RGBa').resize((1536,444)).convert('RGBA').save('build/max.png')
