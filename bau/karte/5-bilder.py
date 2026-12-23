# Satellitenbild und Schattierung. Raster: 9000 x 6600, 1 Pixel = 1 Karteneinheit (rund 11 m)
import numpy as np,json,os
from PIL import Image,ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
s=[np.load(f"s{i}.npy",mmap_mode="r") for i in range(2)];h,w=s[0].shape[:2]
M=json.load(open("karte.json"))
im=Image.new("L",(w,h));d=ImageDraw.Draw(im)
for a in M["land"]:
  p=np.cumsum(np.array(a).reshape(-1,2),0)/4;r=[tuple(q) for q in p]
  flaeche=np.dot(p[:,0],np.roll(p[:,1],1))-np.dot(p[:,1],np.roll(p[:,0],1))
  d.polygon(r,fill=255 if flaeche>0 else 0)
L=np.array(im)>0;print("Land",L.mean())
# Szenen: Westen 20.09.2026, Osten 11.10.2026
A=np.array(s[0]);o=s[1];k=A.max(2)==0;A[k]=o[k];print("leer",(A.max(2)==0).mean())
kl=(slice(None,None,4),)*2
e=nd.distance_transform_edt(~L[kl])*4
def gross(a):return np.asarray(Image.fromarray(a.astype("float32")).resize((w,h),1))
# aufhellen und Farben etwas kräftiger, in Streifen wegen des Speichers
lut=(np.clip(np.arange(256)/255,0,1)**.72*1.12*255)
F=np.array([22,62,82],"float32")
f=np.clip((e-60)/260,0,1);f=gross(f*f*(3-2*f))
hell=nd.gaussian_filter(A[...,1][::8,::8].astype("float32"),1.5);hell=np.clip((lut[np.clip(hell,0,255).astype(int)]-78)/46,0,1)
t0=np.asarray(Image.fromarray(hell.astype("float32")).resize((w,h),1));kueste=gross(np.clip(1-(e-3)/10,0,1))
for y in range(0,h,600):
  q=slice(y,y+600);x=lut[A[q]].astype("float32");g=x.mean(2,keepdims=True);x=np.clip(g+(x-g)*1.18,0,255)
  t=np.maximum(np.maximum(t0[q],kueste[q]),np.clip((x[...,1]-105)/40,0,1))[...,None]
  x=x*t+F*(1-t);v=f[q][...,None];x=x*(1-v)+F*v;x[A[q].max(2)==0]=F;A[q]=x.clip(0,255).astype("uint8")
os.makedirs("karte",exist_ok=True)
I=Image.fromarray(A);I.resize((w//6,h//6),Image.LANCZOS).save("karte/sat.webp",quality=78,method=5)
T=1200;n=0
for ty in range(-(-h//T)):
  for tx in range(-(-w//T)):
    b=(tx*T,ty*T,min(w,tx*T+T),min(h,ty*T+T))
    if f[b[1]:b[3],b[0]:b[2]].min()>.97:continue
    I.crop(b).save(f"karte/s{tx}-{ty}.webp",quality=66,method=5);n+=1
print(n,"Kacheln")
gl=np.clip(1-e/75,0,1)**1.7;o=np.zeros(gl.shape+(4,),"uint8");o[...,:3]=255;o[...,3]=gl*165
Image.fromarray(o).resize((1500,1100),Image.LANCZOS).save("karte/ufer.webp",quality=40,alpha_quality=50,method=5)
x,y=5080,3180;I.crop((x,y,x+260,y+260)).resize((132,132),Image.LANCZOS).save("karte/mini.webp",quality=80)
H=nd.gaussian_filter(np.maximum(np.load("hoch.npy"),0),1.3);gy,gx=np.gradient(H,44.5);k=3.0
nx,ny=-gx*k,-gy*k;l=np.sqrt(nx**2+ny**2+1);v=np.array([-.5,-.6,.62]);v/=np.linalg.norm(v)
sh=(nx*v[0]+ny*v[1]+v[2])/l-v[2];Lk=np.asarray(im.resize((2250,1650),1))/255.
o=np.zeros((1650,2250,4),"uint8");dk=sh<0
o[...,:3]=np.where(dk[...,None],[20,50,50],[255,255,240]);o[...,3]=np.where(dk,np.clip(-sh*.62,0,.5),np.clip(sh,0,.45))*Lk*255
Image.fromarray(o).save("karte/relief.webp",quality=38,alpha_quality=40,method=5)
