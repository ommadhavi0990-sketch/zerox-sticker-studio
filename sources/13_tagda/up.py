import glob,math,random,subprocess,os,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open('config.json'));K=C['colors'];E=C['enhance'];TM=C['timing']
os.makedirs('st',exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-c:v','libvpx-vp9','-i',C['input'],'st/%03d.png'],check=True)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance,ImageChops
os.makedirs('up',exist_ok=True)
W,H,S=512,208,3
for i,p in enumerate(sorted(glob.glob('st/*.png'))):
    t=i/30; im=Image.open(p).convert('RGBA'); A=im.getchannel('A')
    rgb=ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(E['color'])).enhance(E['contrast']).filter(ImageFilter.UnsharpMask(1.2,E['sharpen_percent'],2))
    im=rgb.convert('RGBA');im.putalpha(A)
    a=np.array(im).astype(float)
    # water in the dark part of the name bar
    yy,xx=np.mgrid[0:H,0:W]
    lv=130-52*min(1,max(0,(t-TM['water_start'])/TM['water_duration']))
    wave=lv+4*np.sin(xx/22+t*7)+2*np.sin(xx/11-t*9)
    bar=(xx>186)&(xx<482-np.abs(yy-92)*.7)&(yy>62)&(yy<123)&(a[...,3]>200)&(a[...,:3].max(2)<110)
    water=bar&(yy>wave)
    a[...,:3][water]=a[...,:3][water]*.25+np.array(K['water'])*.75
    a[...,:3][bar&(np.abs(yy-wave)<1.3)]=K['wave_line']
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    d=ImageDraw.Draw(im);R=random.Random(3)
    for k in range(18):
        x=R.randint(195,465);y=int(122-((t*R.uniform(30,70)+R.uniform(0,60))%60));r=R.choice((1,2,3))
        if water[min(y,H-1),x] and water[min(y+r,H-1),x]:d.ellipse((x-r,y-r,x+r,y+r),outline=tuple(K['bubble']))
    fade=min(1,A.getextrema()[1]/255)
    # outer glow
    g=Image.new('RGBA',(W,H),tuple(K['glow'])+(0,));g.putalpha(A.filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(min(255,v*(1.0+.35*math.sin(t*12))))))
    g.alpha_composite(im);im=g
    fx=Image.new('RGBA',(W*S,H*S));d=ImageDraw.Draw(fx);R=random.Random(int(t*15))
    if TM['lightning_from']<t<TM['lightning_to']:
        for k in range(3):
            st=t*5+k*2.1;pts=[((98+(91+R.uniform(-6,6))*math.cos(st+j*.12))*S,(100+(91+R.uniform(-6,6))*math.sin(st+j*.12))*S) for j in range(9)]
            d.line(pts,fill=tuple(K['lightning'])+(int(255*fade),),width=2*S)
        Q=random.Random(21)
        for k in range(14):
            x,y,ph=Q.uniform(12,500),Q.uniform(14,192),Q.uniform(0,6)
            s=max(0,math.sin(t*8+ph))**4*7
            if s>1:
                for dx,dy in ((s,0),(0,s)):d.line(((x-dx)*S,(y-dy)*S,(x+dx)*S,(y+dy)*S),fill=tuple(K['sparkle'])+(int(255*fade),),width=S)
    fx=fx.resize((W,H),Image.LANCZOS)
    b=fx.filter(ImageFilter.GaussianBlur(4));im.alpha_composite(b);im.alpha_composite(b);im.alpha_composite(fx)
    if fade<.99: im.putalpha(im.getchannel('A').point(lambda v:int(v*fade)))
    im.save(f'up/{i:03}.png')
for br in (650,550,460,380,300,240,190,150):
    subprocess.run(f'ffmpeg -v error -y -framerate 30 -i up/%03d.png -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 -b:v {br}k -cpu-used 1 -an {C["output"]}',shell=True,check=True)
    n=os.path.getsize(C['output'])
    if n<256000:break
print(n,br)
import shutil;shutil.rmtree('st');shutil.rmtree('up')
