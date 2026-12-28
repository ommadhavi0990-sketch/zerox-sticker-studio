import max as mx
from glass import *
old=mx.panel
def panel(t):
    base=old(t); lv=370-235*out(pr(t,TM['water_start'],TM['water_duration']))
    w=new()
    for amp,sp,col,off in ((22,7,tuple(SC['water_back']),-20),(16,-9,tuple(SC['water_front']),8)):
        pts=[(x,lv+off+amp*math.sin(x/95+t*sp)) for x in range(0,W+20,16)]
        layer=new();d=ImageDraw.Draw(layer);d.polygon(pts+[(W,H),(0,H)],fill=col);d.line(pts,fill=tuple(SC['wave_line']),width=5);w.alpha_composite(layer)
    d=ImageDraw.Draw(w);R=random.Random(5)
    for i in range(45):
        x=R.uniform(250,1490);s=R.uniform(4,15);y=370-((t*R.uniform(80,230)+R.uniform(0,300))%290)
        if y>lv+20:
            d.ellipse((x-s,y-s,x+s,y+s),outline=(255,235,200,210),width=3);d.ellipse((x-s*.5,y-s*.5,x-s*.1,y-s*.1),fill=(255,255,255,230))
    m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((220,88,1506,356),60,fill=255)
    w.putalpha(ImageChops.multiply(w.getchannel('A'),m));base.alpha_composite(w)
    d=ImageDraw.Draw(base);d.rounded_rectangle((260,98,1466,135),18,fill=(255,255,255,38))
    d.rounded_rectangle((220,88,1506,356),60,outline=(255,255,255,140),width=3)
    return base
mx.panel=panel
r.ALL['zerox_water']=mx.maxf
r.N=S['frames']
build('zerox_water')
