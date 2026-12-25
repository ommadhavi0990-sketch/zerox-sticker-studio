#!/usr/bin/env python3
"""config.json + assets/ (original frames) -> frames_out/ and sticker.webm"""
import os, json, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open('config.json'))
F=[cv2.imread('assets/%03d.png'%(i+1),-1) for i in range(51)]
plate=F[18][...,:3].astype(np.float32)

def word(t,font,color):
    f=ImageFont.truetype(font,120); b=f.getbbox(t)
    im=Image.new('RGBA',(b[2]-b[0],b[3]-b[1]))
    ImageDraw.Draw(im).text((-b[0],-b[1]),t,font=f,fill=color)
    return np.array(im)[...,[2,1,0,3]].astype(np.float32)
a=word(C['name1'],'fonts/name.ttf',(245,245,250,255)); b=word(C['name2'],'fonts/name.ttf',(125,0,245,255))
gap=np.zeros((max(a.shape[0],b.shape[0]),45,4),np.float32)
pad=lambda x:np.pad(x,((0,gap.shape[0]-x.shape[0]),(0,0),(0,0)))
NAME=np.hstack([pad(a),gap,pad(b)])

def over(img,layer,x,y,m=None):
    h,w=layer.shape[:2]
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,512),min(y+h,288)
    l=layer[y0-y:y1-y,x0-x:x1-x]; al=l[...,3:]/255
    img[y0:y1,x0:x1,:3]=l[...,:3]*al+img[y0:y1,x0:x1,:3]*(1-al)

def card_art(w,h):
    L=cv2.imread(C['logo'])
    bg=cv2.GaussianBlur(cv2.resize(L,(w,h)),(0,0),14)*0.45
    d=72; S=d*4                                   # full logo in a circle
    big=cv2.resize(L,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
    m=np.zeros((S,S),np.float32); cv2.circle(m,(S//2,S//2),S//2-2,1,-1,cv2.LINE_AA)
    c=cv2.resize(np.dstack([big*m[...,None],m*255]),(d,d),interpolation=cv2.INTER_AREA)
    al=c[...,3:]/255; x,y=76-d//2,(h-d)//2
    bg[y:y+d,x:x+d]=c[...,:3]+bg[y:y+d,x:x+d]*(1-al)
    return bg.astype(np.float32)
ART=card_art(190,76)
POLY=np.array([(13,111),(33,98),(203,98),(145,174),(13,174)],np.float32)

def left_top(al):
    m=al[:,:215]>128
    ys,xs=np.nonzero(m); return np.array([xs.min(),ys.min()],np.float32) if len(xs) else None
REF=left_top(F[32][...,3])

def logo(img,i):
    al=F[i][...,3]
    if al.max()<30: return
    if i<11:                      # entry: card is warped and blurred
        m=(al>128).astype(np.uint8)
        if not m.any(): return
        p=np.argwhere(m)[:,::-1].astype(np.float32)
        s=p.sum(1); d=p[:,0]-p[:,1]
        q=np.float32([p[s.argmin()],p[d.argmax()],p[s.argmax()],p[d.argmin()]])
        src=np.float32([(0,0),(190,0),(190,76),(0,76)])
        art=cv2.warpPerspective(ART,cv2.getPerspectiveTransform(src,q),(512,288),borderMode=cv2.BORDER_REPLICATE)
        k={4:25,5:31,6:31,7:15,8:13,9:7}.get(i,1)
        art=cv2.blur(art,(k,1))
        mask=cv2.erode(m,np.ones((9,9),np.uint8)).astype(np.float32)
    else:
        lt=left_top(al)
        if lt is None: return
        off=lt-REF
        art=cv2.warpAffine(ART,np.float32([[1,0,13+off[0]],[0,1,98+off[1]]]),(512,288),borderMode=cv2.BORDER_REPLICATE)
        mask=np.zeros((288,512),np.float32); cv2.fillPoly(mask,[np.round(POLY+off).astype(np.int32)],1)
        mask*=al/255.
    mask=cv2.GaussianBlur(mask,(0,0),0.8)[...,None]
    img[...,:3]=art*mask+img[...,:3]*(1-mask)

TAGCOL=np.median(F[50][160:176,226:365][F[50][160:176,226:365,3]>200][:,:3],0)
def tag_box(f):
    m=((np.abs(f[...,:3]-TAGCOL).sum(2)<45)&(f[...,3]>200)).astype(np.uint8)[150:190,215:380]
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,9),np.uint8))
    ys=np.nonzero(m.sum(1)>80)[0]
    if not len(ys): return None
    xs=np.nonzero(m[ys].sum(0)>len(ys)*0.5)[0]
    return (215+xs.min(),150+ys.min(),xs.max()-xs.min()+1,ys.max()-ys.min()+1)
def text_box(i,tb):
    f=F[i][...,:3].astype(int)
    b,g,r=f[...,0],f[...,1],f[...,2]
    white=(r>150)&(g>150)&(b>150); purple=(b>170)&(r>85)&(g<50)
    m=((white|purple)&(np.abs(f-plate).sum(2)>90)).astype(np.uint8)
    m[:, :165]=0; m[:, 455:]=0; m[:100]=0
    m[(tb[1]-1 if tb is not None else 158):]=0
    # ignore the panel's own edge glow
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    ys,xs=np.nonzero(m)
    return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(xs)>25 else None

os.makedirs('frames_out',exist_ok=True)
done_dm=None
for i in range(51):
    img=F[i].astype(np.float32)
    tb=tag_box(F[i]) if i>=19 else None
    if 19<=i<50:
        bx=text_box(i,tb)
        if bx:
            x0,y0,x1,y1=bx
            m=np.zeros((288,512),np.float32)
            m[max(y0-4,0):y1+3,max(x0-6,0):x1+6]=1
            m=(cv2.GaussianBlur(m,(0,0),2)*(F[i][...,3]/255.)*(F[18][...,3]/255.))[...,None]
            img[...,:3]=plate*m+img[...,:3]*(1-m)
            if x1-x0>60:
                t=cv2.resize(NAME,(int(x1-x0),int(y1-y0)),interpolation=cv2.INTER_AREA)
                if i==20: t=cv2.blur(t,(7,1))
                over(img,t,int(x0),int(y0))
    if tb is not None:
        x,y,w,h=[int(v) for v in tb]
        roi=F[i][y:y+h,x:x+w,:3]
        dark=np.nonzero(((roi[...,0]<170)&(roi[...,2]<60))[2:-2].sum(0)>0)[0]
        if len(dark):
            col=np.median(roi.reshape(-1,3),0)
            img[y:y+h,x:x+w,:3]=col
            frac=min(1,(dark.max()+1)/(w*0.82))
            d=word(C['dm'],'fonts/dm.ttf',(20,8,8,255))
            th=max(int(h*0.82),4); tw=min(int(d.shape[1]*th/d.shape[0]),w-8)
            d=cv2.resize(d,(tw,th),interpolation=cv2.INTER_AREA)
            n=len(C['dm']); d=d[:,:max(1,int(tw*max(1,round(frac*n))/n))]
            over(img,d,x+(w-tw)//2,y+(h-th)//2)
    logo(img,i)
    lt=left_top(F[i][...,3]) if i>=11 else None
    if lt is not None:
        ox,oy=[int(v) for v in np.round(lt-REF)]
        x0,y0=180+ox,88+oy
        if x0-30>=0 and y0>=0:
            img[y0:y0+11,x0:x0+25]=img[y0:y0+11,x0-30:x0-5].copy()
    cv2.imwrite('frames_out/%03d.png'%(i+1),img.clip(0,255).astype(np.uint8))
subprocess.run('ffmpeg -v error -y -framerate 15 -i frames_out/%03d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 20 -auto-alt-ref 0 sticker.webm'.split(),check=True)
