const fs=require('fs'),{chromium}=require('playwright');
const [,,logoPath,HANDLE,only]=process.argv;
const font=(p)=>'data:font/woff2;base64,'+fs.readFileSync('node_modules/@fontsource/'+p).toString('base64');
function page_(){
const O='#FF7A00',D='#E85400',G='#FFC233',S='#EDEDED',K='#0B0806',TAU=Math.PI*2;
const cl=(x)=>Math.max(0,Math.min(1,x)),P=(t,a,b)=>cl((t-a)/(b-a)),eo=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,back=x=>1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2),L=(a,b,p)=>a+(b-a)*p;
let X,H='',T=0;
const mk=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));return c};
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647;
const grad=(c,x0,y0,x1,y1,cols)=>{const g=c.createLinearGradient(x0,y0,x1,y1);cols.forEach((v,i)=>g.addColorStop(i/(cols.length-1),v));return g};
const poly=(c,pts)=>{c.beginPath();pts.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath()};
const fill=(pts,f,st,lw=2)=>{poly(X,pts);X.fillStyle=f;X.fill();if(st){X.strokeStyle=st;X.lineWidth=lw;X.stroke()}};
function text(s,x,y,size,o={}){X.save();X.font=`${o.w||''} ${size}px ${o.f||'Anton'}`;const w=X.measureText(s).width,max=o.max||999,k=Math.min(1,max/w);X.translate(x,y);X.transform(1,0,o.sk??-.12,1,0,0);X.scale(k,1);X.textAlign=o.al||'center';X.textBaseline='middle';X.globalAlpha*=o.a??1;let c=o.c||S;const big=size>=20,h=size*.5;
 const M={[S]:['#ffffff','#f4f4f4','#9a9a9e','#ffffff','#cfcfd4'],[O]:['#ffe08a','#ffae1f','#e85400','#ff9a1f','#ffd06a'],[G]:['#fff6c8','#ffd447','#c98500','#ffd447','#fff0a8']};
 if(big){X.fillStyle='#160800';for(let d=4;d>0;d--)X.fillText(s,d*.45,d*.8);X.lineJoin='round';X.lineWidth=3.5;X.strokeStyle='#120600';X.strokeText(s,0,0)}
 if(M[c])c=grad(X,0,-h,0,h,M[c]);
 X.shadowColor=o.glow||'rgba(0,0,0,.9)';X.shadowBlur=o.glow?10:4;X.fillStyle=c;X.fillText(s,0,0);
 if(big){X.shadowBlur=0;X.lineWidth=.6;X.strokeStyle='rgba(255,255,255,.2)';X.strokeText(s,0,0)}X.restore();return w*k}
// two-colour title: ZEROX BGMI silver, STORE accent
function title(x0,x1,y,size,o={}){X.save();X.font=`${size}px Anton`;const a=o.a1||'ZEROX BGMI ',b=o.a2||'STORE',wa=X.measureText(a).width,wb=X.measureText(b).width,k=Math.min(1,(x1-x0)/(wa+wb));X.translate((x0+x1)/2-(wa+wb)*k/2,y);X.scale(k,1);X.restore;X.restore();
 const sx=(x0+x1)/2-(wa+wb)*k/2;text(a.trim(),sx,y+(o.d1||0),size,{al:'left',max:X_m(a.trim(),size)*k,c:o.c1||S,a:o.al1,glow:o.glow});text(b,sx+wa*k,y+(o.d2||0),size,{al:'left',max:wb*k,c:o.c2||O,a:o.al2,glow:o.glow})}
const X_m=(s,z)=>{X.save();X.font=`${z}px Anton`;const w=X.measureText(s).width;X.restore();return w};
let SQ,RD;
function plane(x,y,r){X.save();X.translate(x,y);fill([[-r,0],[r,-r*.8],[r*.5,r*.85],[0,r*.35],[-r*.25,r*.75],[-r*.3,r*.2]],'#fff');X.restore()}
// image with perspective turn around the vertical axis
function flip(img,cx,cy,w,h,ang=0){const c=Math.cos(ang),s=Math.sin(ang),f=w*2.6,n=90;if(w<1)return;for(let i=0;i<n;i++){const u0=(i/n-.5)*w,u1=((i+1)/n-.5)*w,z0=f/(f+u0*s),z1=f/(f+u1*s),a=cx+u0*Math.abs(c)*z0,b=cx+u1*Math.abs(c)*z1,z=(z0+z1)/2;X.drawImage(img,i/n*img.width,0,img.width/n,img.height,a,cy-h*z/2,b-a+.7,h*z)}}
function shine(path,p,al=.85){if(p<=0||p>=1)return;X.save();X.beginPath();path();X.clip();const x=L(-150,660,p);X.transform(1,0,-.6,1,200,0);X.fillStyle=grad(X,x-45,0,x+45,0,['rgba(255,255,255,0)',`rgba(255,255,255,${al})`,'rgba(255,255,255,0)']);X.fillRect(x-45,-50,90,500);X.restore()}
const rect=(x,y,w,h)=>()=>X.rect(x,y,w,h),circ=(x,y,r)=>()=>X.arc(x,y,r,0,TAU);
function card(cx,cy,w,h,ang=0,sh=-1,frame=O){flip(SQ,cx,cy,w,h,ang);if(Math.abs(Math.cos(ang))>.97&&w>2){X.save();X.shadowColor=O;X.shadowBlur=14;X.strokeStyle=frame;X.lineWidth=3;X.strokeRect(cx-w/2,cy-h/2,w,h);X.restore();shine(rect(cx-w/2,cy-h/2,w,h),sh,.55)}}
function coin(cx,cy,r,ang=0,sh=-1,ring=O){if(r<1)return;X.save();X.shadowColor=ring;X.shadowBlur=14;X.beginPath();X.ellipse(cx,cy,Math.max(1,r*Math.abs(Math.cos(ang))),r,0,0,TAU);X.fillStyle=K;X.fill();X.restore();flip(RD,cx,cy,r*2,r*2,ang);X.strokeStyle=ring;X.lineWidth=3;X.beginPath();X.ellipse(cx,cy,Math.max(1,r*Math.abs(Math.cos(ang))),r,0,0,TAU);X.stroke();shine(circ(cx,cy,r),sh,.55);if(Math.abs(Math.cos(ang))>.95&&r>20){X.save();X.lineCap='round';X.shadowColor=G;X.shadowBlur=9;X.strokeStyle='#ffe9b0';X.lineWidth=2.5;X.beginPath();X.arc(cx,cy,r,T*2.4,T*2.4+.8);X.stroke();X.restore()}}
// opaque banner background
const bgs={};
function bg(v,w,h){if(!bgs[v])bgs[v]=mk(w,h,c=>{const r=rnd(91),pal={orange:['#3a1200',D,O],gold:[K,'#6b4a05',G],deep:[K,'#4a1400',D],mono:['#222','#777','#cfcfcf']}[v];c.fillStyle=grad(c,0,0,w,h,v=='deep'?[K,pal[1],pal[2],pal[0]]:[pal[1],pal[2],pal[1],pal[0]]);c.fillRect(0,0,w,h);
 for(let i=0;i<260;i++){const x=r()*w,y=r()*h,s=5+r()*30,g=c.createRadialGradient(x,y,0,x,y,s);g.addColorStop(0,r()<.5?'rgba(0,0,0,.28)':(v=='mono'?'rgba(255,255,255,.14)':'rgba(255,190,60,.13)'));g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x-s,y-s,s*2,s*2)}
 c.fillStyle='rgba(8,5,3,.93)';c.beginPath();c.moveTo(w,0);for(let y=0;y<=h;y+=9)c.lineTo(w*.74-y*.55+r()*24+25,y);c.lineTo(w,h);c.fill();
 for(let i=0;i<70;i++){c.fillStyle=`rgba(0,0,0,${.3+r()*.5})`;const x=r()*w,y=r()*h;c.fillRect(x,y,1+r()*4,1+r()*3)}
 // helicopter silhouette
 c.fillStyle=c.strokeStyle='rgba(10,5,0,.45)';c.beginPath();c.ellipse(70,70,30,13,.1,0,TAU);c.fill();c.lineWidth=5;c.beginPath();c.moveTo(95,70);c.lineTo(138,58);c.moveTo(138,46);c.lineTo(138,70);c.moveTo(20,50);c.lineTo(125,55);c.moveTo(70,52);c.lineTo(70,62);c.stroke();
 c.strokeStyle='#fff';c.shadowColor='#fff';c.shadowBlur=7;for(const [sx,sy,dx,dy] of [[0,h-8,9,-4],[w-4,0,-3,13],[w-60,h,6,-8]]){c.lineWidth=1.3;c.beginPath();let x=sx,y=sy;c.moveTo(x,y);for(let i=0;i<11;i++){x+=dx+(r()-.5)*14;y+=dy+(r()-.5)*14;c.lineTo(x,y)}c.stroke()}});X.drawImage(bgs[v],0,0)}
function panel(pts,cols,edge,lw=2){const ys=pts.map(p=>p[1]),xs=pts.map(p=>p[0]);X.save();poly(X,pts);X.fillStyle=grad(X,Math.min(...xs),Math.min(...ys),Math.max(...xs)*.9,Math.max(...ys),cols);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=5;X.fill();X.restore();
 const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),w=x1-x0,h=y1-y0,e=edge||O;
 X.save();poly(X,pts);X.clip();X.fillStyle=grad(X,0,y0,0,y0+h*.5,['rgba(255,255,255,.13)','rgba(255,255,255,0)']);X.fillRect(x0,y0,w,h*.5);X.restore();
 const q=P(T,1.75,2.45);if(q>0&&q<1){X.save();poly(X,pts);X.clip();const sx=x0-50+q*(w+100);X.fillStyle=grad(X,sx-35,0,sx+35,0,['rgba(255,220,170,0)','rgba(255,225,180,.22)','rgba(255,220,170,0)']);X.fillRect(sx-35,y0,70,h);X.restore()}
 X.save();poly(X,pts);X.shadowColor=O;X.shadowBlur=10;X.strokeStyle=e;X.lineWidth=lw+.5;X.stroke();X.shadowBlur=0;X.strokeStyle='rgba(255,235,190,.6)';X.lineWidth=.7;X.stroke();X.restore()}
const clipx=(x0,x1,f)=>{X.save();X.beginPath();X.rect(x0,-50,Math.max(0,x1-x0),600);X.clip();f();X.restore()};
const tag=(x0,x1,y0,y1,c)=>panel([[x0,y0],[x1-12,y0],[x1,(y0+y1)/2],[x1-12,y1],[x0,y1]],[c,D],null);

function A(t,o){bg(o.bg,512,o.h||148);const f=o.fast;
 const np=eo(P(t,f?.04:.33,f?.22:.55));X.save();X.translate((np-1)*180,0);
 text('ZEROX',92,62,66,{max:118,c:o.bg=='orange'?S:S,sk:-.16});panel([[38,100],[150,100],[145,124],[33,124]],o.bg=='mono'?['#fff','#bbb']:o.bg=='gold'?[G,O]:[K,'#2a1608']);text('BGMI STORE',92,113,17,{c:o.bg=='gold'?K:o.bg=='mono'?K:O,max:100});X.restore();
 [0,1].forEach(i=>{const order=o.rev?1-i:i,p=eo(f?P(t,.04,.22):P(t,.53+order*.1,.75+order*.1));const y=(f?[33,78]:[33,87])[i];X.save();X.translate((1-p)*200,0);const x=f?342:328;X.fillStyle=grad(X,x+30,0,512,0,['rgba(0,0,0,.92)','rgba(0,0,0,.25)']);X.fillRect(x+26,y+2,186,26);tag(x,x+40,y,y+30,o.bg=='gold'?G:O);plane(x+15,y+15,9);text(i?HANDLE:'ZEROX BGMI STORE',x+44,y+16,16,{al:'left',max:512-x-48,sk:0});shine(rect(x,y,190,30),P(t,f?.3:.6,f?.65:1.9));X.restore()});
 const d=eo(f?P(t,.18,.30):P(t,.07,.35));let a=0;if(f)a=TAU*(io(P(t,.70,.85))+io(P(t,1.05,1.20)));else a=TAU*io(P(t,1.10,1.45));
 card(255,L(-70,75,d),118,118,a,f?P(t,.3,.65):P(t,.5,1.9),'#fff')}

function S2(t){const w=eo(P(t,.4,.85));X.save();X.beginPath();X.rect(0,0,w*512,148);X.clip();panel([[62,19],[496,28],[470,124],[38,118]],[K,'#1d1008'],O,3);X.restore();
 const r=P(t,.9,1.1);if(t>=.9){X.save();X.globalAlpha=r;panel([[420,10],[456,10],[475,30],[475,70]],[t<1.5?'#ffd9a8':O,t<2?O:D]);const q=io(P(t,1.5,2));X.fillStyle=`rgba(255,235,200,${.7*(1-q)})`;X.fill();plane(459,30,8);X.restore()}
 const u=eo(P(t,.85,1.15));if(t>=.85){X.save();X.beginPath();X.rect(210,20,230,100);X.clip();title(220,425,70+(1-u)*70,38);X.restore()}
 const m=io(P(t,.85,1.0)),cx=L(256,141.5,m),wob=t<.35?Math.sin(t*18)*.3*(1-t/.35):TAU*io(P(t,1.05,1.35));card(cx,70,122,122,wob,P(t,.5,.9))}

function B(t0,o){const k=.75,t=t0/k;if(t<.07)return;const s=eo(P(t,.07,.6)),m=io(P(t,.85,1.55)),cx=L(L(256,285,s),130.5,m),cy=L(178,178,m),w=153*s;
 const u=eo(P(t,1.5,1.9));if(!(o.cut&&t>=3.3)){if(u>0){clipx(150,512,()=>{X.translate(-(1-u)*290,0);panel([[205,120],[492,120],[468,236],[205,236]],o.cols,null);X.fillStyle=o.lip;poly(X,[[205,231],[469,231],[468,236],[205,236]]);X.fill();X.fillRect(466,120,0,0);poly(X,[[488,120],[492,120],[468,236],[464,236]]);X.fill()})}
  const q=eo(P(t,2.15,2.5));if(t>=2.15){clipx(207,490,()=>{X.translate(-(1-q)*200,0);title(222,462,160,30,{c2:o.acc});plane(245,195,8);text(HANDLE,258,196,15,{al:'left',max:195,sk:0,f:'Montserrat',w:800})});}}
 card(cx,cy,w,w,TAU*m*(m<1?1:0),-1,o.lip);if(m>=1)shine(()=>{X.rect(57,104,153,148);if(!(o.cut&&t>=3.3))X.rect(205,120,280,116)},P(t,2.3,2.75),.9)}

function B7(t0){const t=t0/.87;if(t0>=2.89)return;const s=eo(P(t,0,.45)),m=io(P(t,.65,1.35)),cx=L(256,125.5,m),cy=L(180,175.5,m),u=eo(P(t,.75,1.35));
 if(u>0){clipx(cx,cx+u*380,()=>panel([[150,121],[468,121],[491,154.5],[468,188],[150,188]],[K,'#2a1206',K],O,3))}
 if(t>=1.3){const q=eo(P(t,1.3,1.6)),h=eo(P(t,1.3,1.55));clipx(192,478,()=>title(208,462,155,31,{d2:-(1-q)*60,al1:q}));clipx(191,330,()=>{X.translate(-(1-h)*140,0);tag(186,325,188,222,O);text(HANDLE,255,205,14,{sk:-.08,max:116,f:'Montserrat',w:800})})}
 card(cx,cy,129*s,129*s,TAU*m,-1);if(m>=1)shine(()=>{X.rect(61,111,129,129);X.rect(190,121,300,67)},P(t,1.6,2.3),.9)}

function S8(t){if(t<.55)return;const p=eo(P(t,.55,.8));clipx(512-p*330-10,512,()=>{X.translate((1-p)*60,0);panel([[196,83],[498,83],[476,207],[196,207]],[K,'#3a1500','#7a2c00'],null);X.fillStyle=G;poly(X,[[196,203],[477,203],[476,207],[196,207]]);X.fill();poly(X,[[494,83],[498,83],[476,207],[472,207]]);X.fill();
   if(t>=.85){const q=eo(P(t,.85,1));title(215,465,128,48,{c2:G,al1:q,al2:q});X.globalAlpha=q;plane(238,177,9);text(HANDLE,254,178,18,{al:'left',max:205,sk:0,f:'Montserrat',w:800});X.globalAlpha=1}});
 const a=TAU*io(P(t,1.2,1.5));card(L(300,118,p),143,152*p,152,a,P(t,1.6,2.1));
 if(p<1){fill([[512-p*330-40,190],[512-p*330+30,85],[512-p*330+55,100],[512-p*330,207]],'rgba(255,220,160,.8)')}
 shine(rect(196,83,290,124),P(t,.9,1.4),.5);shine(rect(196,83,290,124),P(t,1.8,2.35),.4)}

const slant=(x,y,w,h)=>[[x+28,y],[x+w,y],[x+w-30,y+h],[x,y+h]];
function S5(t0){const t=t0;const p=eo(P(t,.2,.7)),u=eo(P(t,.65,1.1));
 if(u>0)clipx(150,190+u*310,()=>panel(slant(160,100,338,70),[K,'#2b1204',K],O,2));
 if(t>=1){const q=eo(P(t,1,1.4));X.save();X.globalAlpha=q;title(212-(1-q)*40,470-(1-q)*40,136,36);X.restore()}
 if(t>=1.35){const q=eo(P(t,1.35,1.7));X.save();X.globalAlpha=q;X.translate(0,(1-q)*-12);panel([[232,174],[432,174],[424,198],[224,198]],['#b84300','#5a2000'],O,1.5);text(HANDLE,328,186.5,13,{sk:0,max:180,f:'Montserrat',w:800,c:'#fff'});X.restore()}
 if(p>0){X.save();X.globalAlpha=P(t,.2,.4);X.translate(L(256,108,eo(P(t,.6,1.05))),135);X.scale(back(P(t,.2,.65)),back(P(t,.2,.65)));const pts=[[-72,-58],[106,-58],[72,58],[-106,58],[-106,-24]];poly(X,pts);X.fillStyle='#000';X.fill();X.drawImage(RD,-56,-54,108,108);X.shadowColor=O;X.shadowBlur=12;X.strokeStyle=S;X.lineWidth=3;poly(X,pts);X.stroke();X.restore()}}

function C(t,o){const s=eo(P(t,0,.55)),m=io(P(t,.65,1.1)),cx=L(256,79,m),cy=L(105,113,m),r=Math.max(2,68*s);
 const u=eo(P(t,.65,1.1));if(u>0)clipx(cx,cx+u*440,()=>{panel([[110,58],[476,58],[503,91],[476,124],[110,124]],o.bar,o.ac,2.5);X.strokeStyle=o.ac;X.lineWidth=4;X.beginPath();X.moveTo(462,64);X.lineTo(486,91);X.lineTo(462,118);X.stroke()});
 const h=eo(P(t,1.1,1.35));if(t>=1.1){clipx(120,300,()=>{X.translate(-(1-h)*170,0);tag(112,285,126,162,o.tag);text(HANDLE,210,145,14,{sk:-.08,max:122,f:'Montserrat',w:800})});
  const q=eo(P(t,1.1,1.4)),q2=back(P(t,1.2,1.5));X.save();X.beginPath();X.rect(146,58,335,66);X.clip();X.translate(-(1-q)*60,0);title(156,466,93,32,{a1:'ZEROX ',a2:'BGMI STORE',c2:grad(X,0,78,0,108,[G,O,D]),al1:q,al2:q});X.restore()}
 [[160,55,7],[176,56,5]].forEach(([x,y,d],i)=>{const k=back(P(t,1.6+i*.05,1.75+i*.05))*d;if(t>1.6)fill([[x,y-k],[x+k,y],[x,y+k],[x-k,y]],o.ac)});
 if(t<.05){X.fillStyle=o.ac;X.beginPath();X.arc(256,105,2,0,TAU);X.fill()}else coin(cx,cy,r,Math.PI*2*m,P(t,1.7,2.3),o.ac)}

function Dd(t,o){if(t<.07)return;const s=back(P(t,.07,.45)),m=io(P(t,.5,1)),cx=L(256,119,m),cy=L(133,140,m),u=eo(P(t,.5,1)),w=L(4,L(440,457,P(t,1.45,2)),u);
 if(t>=.45){const h=L(80,99,eo(P(t,.45,.6))),x=25;X.save();X.beginPath();X.roundRect(x,126.5-h/2,w,h,Math.min(24,w/2));X.fillStyle=grad(X,x,77,x+w,176,['#2a2230','#0d0a0c']);X.fill();X.strokeStyle=o.ac;X.lineWidth=1.5;X.stroke();X.clip();
   const q=eo(P(t,.95,1.35));title(208,462,117,34,{a1:'ZEROX BGMI ',c2:S,al1:q,al2:q});X.restore()}
 const p=eo(P(t,1.45,1.85));if(p>0)clipx(150,400,()=>{const dx=-(1-p)*240;X.translate(dx,0);X.fillStyle='#fff';X.beginPath();X.roundRect(150,151,228,53,10);X.fill();X.fillStyle=o.ac;X.beginPath();X.roundRect(150,151,L(212,225,p),53,10);X.fill();text(HANDLE,286,179,17,{sk:0,a:P(t,1.6,1.9),max:165,f:'Montserrat',w:800})});
 coin(cx,cy,80*s,0,-1,o.ac);if(t<.2){X.fillStyle=o.ac;X.beginPath();X.arc(cx,cy,80*s,0,TAU);X.fill()}}

function orbit(cx,cy,t,al){X.save();X.translate(cx,cy);X.lineCap='round';[[78,26,G,0],[92,20,'#fff',2.6]].forEach(([a,b,c,ph])=>{X.strokeStyle=c;X.shadowColor=c;X.shadowBlur=10;X.globalAlpha=al;X.lineWidth=3;X.beginPath();X.ellipse(0,0,a,b,-.15,t*11+ph,t*11+ph+1.7);X.stroke()});X.restore()}
function ringlight(x,y,r,t){X.save();X.strokeStyle='#fff';X.shadowColor=G;X.shadowBlur=12;X.lineWidth=3;X.beginPath();X.arc(x,y,r,t*4,t*4+.9);X.stroke();X.restore()}
function S13(t){const s=eo(P(t,0,.5)),m=io(P(t,1,1.4)),cx=L(256,57,m),cy=125;
 const u=eo(P(t,.8,1.2));if(u>0)clipx(cx,cx+u*460,()=>{X.save();X.beginPath();X.roundRect(126,89,379,90,45);X.fillStyle=grad(X,0,89,0,179,['#8a3000','#3b0f00','#120400','#7a2c00']);X.fill();X.strokeStyle=G;X.lineWidth=2;X.stroke();X.fillStyle='rgba(255,255,255,.18)';X.beginPath();X.roundRect(150,94,330,22,11);X.fill();X.restore()});
 if(t>=1.15){const q=eo(P(t,1.15,1.6));X.save();X.globalAlpha=q;X.translate((1-q)*-30,0);title(145,486,123,42,{c1:S,c2:G});X.restore()}if(t>=1.45){const q=eo(P(t,1.45,1.75));X.save();X.globalAlpha=q;plane(248,161,7);text(HANDLE,263,161+(1-q)*12,14,{al:'left',sk:0,max:190,f:'Montserrat',w:800});X.restore()}
 X.save();if(s>0){coin(cx,cy,54*s,TAU*m,-1);const k=Math.abs(Math.cos(TAU*m));[[0,-1],[1,0],[0,1],[-1,0]].forEach(([a,b])=>{const x=cx+a*56*k,y=cy+b*56;fill([[x,y-5],[x+5,y],[x,y+5],[x-5,y]],G,D,1)});if(t>.5)ringlight(cx,cy,55,t)}X.restore();
 if(t>.8&&t<1.4)orbit(cx,cy,t,1-P(t,1.2,1.4))}

function S16(t){const s=back(P(t,0,.25)),hx=(r,cy=105)=>[0,1,2,3,4,5].map(i=>[71+r*Math.cos(i*Math.PI/3),cy+r*Math.sin(i*Math.PI/3)]);
 const u=eo(P(t,.25,.45)),pts=[[128,67],[508,67],[488,150],[128,150],[160,108]];if(u>0)clipx(100,128+u*390,()=>panel(pts,[K,'#2c1100','#140a05'],null));
 const n=P(t,.45,1.15);if(n>0){X.save();poly(X,pts);X.strokeStyle=O;X.shadowColor=O;X.shadowBlur=11;X.lineWidth=3;X.setLineDash([n*1100,2000]);X.stroke();X.restore();shine(()=>{pts.forEach((p,i)=>i?X.lineTo(...p):X.moveTo(...p))},(t*.8)%1,.3)}
 if(t>=.7){const q=eo(P(t,.7,.95));clipx(150,480,()=>{X.translate(-(1-q)*200,0);plane(228,127,8);text(HANDLE,242,128,14,{al:'left',sk:-.1,max:210,f:'Montserrat',w:800})})}
 if(t>=.75){const str='ZEROX BGMI STORE',z=31;X.save();X.font=z+'px Anton';const W=X.measureText(str).width,k=Math.min(1,310/W),r=rnd(7);let x=318-W*k/2;[...str].forEach((ch,i)=>{const w=X.measureText(ch).width*k,at=.75+r()*.7;if(t>=at&&ch!=' ')text(ch,x+w/2,99,z,{c:i>10?O:S,a:P(t,at,at+.08),max:w+1,glow:t<at+.12?G:null});x+=w});X.restore()}
 if(s>0){const r=60*s;X.save();poly(X,hx(r));X.fillStyle=K;X.fill();X.clip();X.drawImage(RD,71-r*.88,105-r*.88,r*1.76,r*1.76);X.restore();X.save();X.strokeStyle=O;X.shadowColor=O;X.shadowBlur=8+6*Math.sin(t*9);X.lineWidth=2;poly(X,hx(r));X.stroke();X.lineWidth=4;X.setLineDash([24,13]);X.lineDashOffset=-t*20;poly(X,hx(70*s));X.stroke();X.restore()}}

function S18(t){const s=eo(P(t,0,.5)),m=io(P(t,1.1,1.4)),cx=L(256,52,m),cy=128;
 const u=eo(P(t,.85,1.2));if(u>0)clipx(cx,cx+u*470,()=>panel([[78,80],[455,80],[505,130],[455,180],[78,180]],[K,'#3a1c05','#140a04'],G,2.5));
 if(t>=1.15){const q=eo(P(t,1.15,1.65));X.save();X.globalAlpha=q;X.translate((1-q)*-40,0);text('ZEROX BGMI STORE',292,124,46,{c:G,max:345});X.restore()}
 if(t>=1.6){X.save();X.globalAlpha=P(t,1.6,1.75);plane(200,167,7);text(HANDLE,214,167,13,{al:'left',sk:0,max:220,f:'Montserrat',w:800});X.restore()}
 if(s>0)coin(cx,cy,48*s,TAU*m,-1,G);if(t>.85&&t<1.45)orbit(cx,cy,t,1-P(t,1.25,1.45))}

const Tc=(bar,ac,tg)=>t=>C(t,{bar,ac,tag:tg});
const list=[
[148,2.7,t=>A(t,{bg:'orange'})],[148,2.4,S2],[360,3,t=>B(t,{cols:[K,'#777',K],lip:S,acc:S,cut:1})],[147,1.64,t=>A(t,{bg:'gold',fast:1,h:147})],[288,3,S5],
[360,3,t=>B(t,{cols:['#1a0800','#5a2200','#8a3400'],lip:G,acc:G})],[360,3,B7],[288,2.4,S8],[148,2.67,t=>A(t,{bg:'deep',rev:1})],
[265,2.68,Tc([K,'#1c1410',K],D,O)],[265,2.85,Tc(['#1a0d02','#3d2506','#160b02'],G,G)],[334,2.85,t=>Dd(t,{ac:O})],[246,2.97,S13],[265,2.85,Tc([K,'#181210',K],O,O)],
[148,2.7,t=>A(t,{bg:'mono'})],[280,2.9,S16],[334,2.85,t=>Dd(t,{ac:'#E8430A'})],[300,2.9,S18]];
window.init=async(src,h)=>{HANDLE=h;const im=new Image();im.src=src;await im.decode();await document.fonts.load('40px Anton');await document.fonts.load('800 20px Montserrat');
 const W=im.width,H0=im.height,d=mk(W,H0,c=>c.drawImage(im,0,0)).getContext('2d').getImageData(0,0,W,H0).data;let a=W,b=0,e=H0,f=0;for(let y=0;y<H0;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(d[i]>200&&d[i+1]>80&&d[i+2]<90){a=Math.min(a,x);b=Math.max(b,x);e=Math.min(e,y);f=Math.max(f,y)}}
 const R=Math.min(b-a,f-e)/2,cx=(a+b)/2,cy=(e+f)/2;
 SQ=mk(400,400,c=>{c.fillStyle='#000';c.fillRect(0,0,400,400);c.imageSmoothingQuality='high';c.drawImage(im,0,0,400,400)});
 RD=mk(400,400,c=>{c.beginPath();c.arc(200,200,200,0,TAU);c.clip();c.drawImage(im,cx-R,cy-R,2*R,2*R,0,0,400,400)})};
let HANDLE;
function fx(cv,t,h,opaque,idx){const c=cv.getContext('2d'),im=c.getImageData(0,0,512,h),d=im.data;let a=512,b=0,e=h,f=0;
 const br=mk(512,h,g=>{const m=g.createImageData(512,h),q=m.data;for(let i=0;i<d.length;i+=4){const A=d[i+3];if(A>60){const x=(i/4)%512,y=(i/4)/512|0;if(x<a)a=x;if(x>b)b=x;if(y<e)e=y;if(y>f)f=y}const R=d[i],Gn=d[i+1],B=d[i+2],l=R*.5+Gn*.35+B*.15,v=Math.max(0,l-135)*2.1*A/255;if(v>0){q[i]=R;q[i+1]=Gn;q[i+2]=B;q[i+3]=v}}g.putImageData(m,0,0)});
 c.save();c.globalCompositeOperation='lighter';const mono=idx==14;c.filter='blur(5px)';c.globalAlpha=opaque?.14:.22;c.drawImage(br,0,0);c.filter='blur(13px)';c.globalAlpha=opaque?.08:.18;c.drawImage(br,0,0);c.restore();
 if(b<=a)return;const r=rnd(57+idx*13),ramp=P(t,.3,.9),n=opaque?0:9;c.save();c.globalCompositeOperation='destination-over';
 for(let i=0;i<n;i++){const bx=a+r()*(b-a),base=r()<.5?f-r()*14:e+r()*(f-e),sp=18+r()*34,life=(t*(.55+r()*.8)+r())%1,x=bx+Math.sin(life*5+i)*6+life*10,y=base-life*sp,al=Math.sin(life*Math.PI)*ramp,s=.7+r()*1.4;if(al<.05)continue;c.globalAlpha=al;c.shadowColor=mono?'#fff':O;c.shadowBlur=7;c.strokeStyle=mono?'#fff':r()<.5?G:'#ffd9a0';c.lineWidth=s;c.lineCap='round';c.beginPath();c.moveTo(x,y);c.lineTo(x-1.5,y+2+s*2);c.stroke()}
 // twinkles
 for(let i=0;i<0;i++){const x=a+r()*(b-a),y=r()<.5?e+4:f-4,k=Math.max(0,Math.sin(t*5+i*1.9))**6*ramp;if(k<.05)continue;c.globalAlpha=k;c.shadowColor=G;c.shadowBlur=10;c.fillStyle='#fff';const s=10*k;c.beginPath();c.moveTo(x-s,y);c.quadraticCurveTo(x,y,x,y-s);c.quadraticCurveTo(x,y,x+s,y);c.quadraticCurveTo(x,y,x,y+s);c.quadraticCurveTo(x,y,x-s,y);c.fill()}
 c.restore()}
window.meta=i=>[list[i][0],list[i][1]];
window.frame=(i,t)=>{const [h,,fn]=list[i];T=t;const c=mk(1024,h*2,x=>{X=x;x.scale(2,2);fn(t)});const o=mk(512,h,x=>{x.imageSmoothingQuality='high';x.drawImage(c,0,0,512,h)});fx(o,t,h,[0,3,8,14].includes(i),i);return o.toDataURL('image/png').split(',')[1]};
}
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
await p.setContent(`<style>@font-face{font-family:Anton;src:url(${font('anton/files/anton-latin-400-normal.woff2')})}@font-face{font-family:Montserrat;font-weight:800;src:url(${font('montserrat/files/montserrat-latin-800-normal.woff2')})}</style>`);
await p.evaluate('('+page_+')()');
await p.evaluate(([s,h])=>init(s,h),['data:image/jpeg;base64,'+fs.readFileSync(logoPath).toString('base64'),HANDLE]);
fs.mkdirSync('out3',{recursive:true});
for(let i=0;i<18;i++){if(only&&!only.split(',').includes(String(i+1)))continue;const [h,d]=await p.evaluate(i=>meta(i),i),n=String(i+1).padStart(2,'0'),dir='fr3/'+n;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const N=Math.floor(d*30+.01);for(let k=0;k<N;k++)fs.writeFileSync(`${dir}/${String(k).padStart(3,'0')}.png`,Buffer.from(await p.evaluate(([i,t])=>frame(i,t),[i,k/30]),'base64'));
 const {execFileSync:x}=require('child_process');const alpha=![1,4,9,15].includes(i+1),f=`out3/zerox_${n}.webm`;let br=Math.min(700,Math.floor(235*8/d));
 for(;;){const a=['-v','error','-y','-framerate','30','-i',dir+'/%03d.png','-c:v','libvpx-vp9','-pix_fmt',alpha?'yuva420p':'yuv420p','-b:v',br+'k','-auto-alt-ref','0','-deadline','good','-cpu-used','1','-row-mt','1','-an'];x('ffmpeg',[...a,'-pass','1','-passlogfile',dir+'/l','-f','null','-']);x('ffmpeg',[...a,'-pass','2','-passlogfile',dir+'/l',f]);if(fs.statSync(f).size<=255000)break;br=Math.floor(br*.85)}
 console.log(n,h,N,fs.statSync(f).size)}
await b.close()})();
