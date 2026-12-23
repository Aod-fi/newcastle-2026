# Vektordaten: 1 Einheit = 1/40000 Breitengrad ab (151.17, -32.60), Länge mit cos(33 Grad) gestaucht; y nach unten
import json,shapely,sys
from shapely.geometry import shape,box
from shapely.ops import unary_union,linemerge
from shapely.affinity import affine_transform
W,S,E,N=151.17,-33.26,152.2423,-32.60;BX=box(W-.01,S-.01,E+.01,N+.01);K=4e4;KX=33572
lad=lambda t:[(f["properties"],shape(f["geometry"])) for f in json.load(open(t+".json"))]
pr=lambda g:affine_transform(g,[KX,0,0,-K,-W*KX,N*K])
def fl(L):return [g for x in L for g in (x.geoms if hasattr(x,"geoms") else [x]) if g.geom_type=="Polygon"]
land=lad("land");use=lad("land_use");cov=lad("land_cover");wat=lad("water")
def verein(L,buf=1.5):
  # erst zuschneiden und grob vereinfachen, dann vereinen: sonst dauert es viele Minuten
  T=[]
  for g in L:
    if g.intersects(BX):
      g=pr(shapely.clip_by_rect(shapely.make_valid(g),*BX.bounds)).simplify(1.2)
      if g.area>8:T.append(shapely.make_valid(g))
  return unary_union(T).buffer(buf,quad_segs=2).buffer(-buf,quad_segs=2)
LAND=verein([g for p,g in land if p["subtype"]=="land" and "Polygon" in g.geom_type],1)
poly=lambda L:[g for g in L if "Polygon" in g.geom_type]
def enc(ps,tol,amin):
  out=[]
  for p in fl([ps.simplify(tol)]):
    if p.area<amin:continue
    for r in [p.exterior]+[i for i in p.interiors if shapely.Polygon(i).area>amin]:out.append(delta(r.coords[:-1]))
  return out
def delta(c):
  o=[];x=y=0
  for a,b in c:
    a,b=round(a),round(b)
    if o and a==x and b==y:continue
    o+=[a-x,b-y];x,y=a,b
  return o
import time;t0=time.time();print('land',flush=True)
import numpy as np
from rasterio.features import rasterize,shapes
from scipy import ndimage as nd
# Wald, Stadt und Grün über ein Raster (1 Pixel = 8 Einheiten): glatt, klein und schnell
RP=8
def maske(L):
  Q=[(q,1) for q in (pr(shapely.clip_by_rect(shapely.make_valid(g),*BX.bounds)) for g in L if g.intersects(BX)) if q.area>8]
  return rasterize(Q,out_shape=(26400//RP,36000//RP),transform=(RP,0,0,0,RP,0),dtype="uint8")
def flaeche(m,sig):
  m=(nd.gaussian_filter(m.astype("float32"),sig)>.5).astype("uint8")
  return unary_union([shape(g) for g,v in shapes(m,mask=m>0,transform=(RP,0,0,0,RP,0))]).intersection(LAND)
S1=maske(poly([g for p,g in use if p["class"] in("residential","commercial","retail","industrial")])+poly([g for p,g in cov if p["subtype"]=="urban"]))
W1=maske(poly([g for p,g in land if p["class"] in("wood","forest")])+poly([g for p,g in cov if p["subtype"] in("forest","mangrove")]))
stadt=flaeche(S1,1.5);wood=flaeche(W1&(1-(nd.gaussian_filter(S1.astype("float32"),1.5)>.5)),2)
gruen=flaeche(maske(poly([g for p,g in use if p["class"] in("park","golf_course","grass","garden")]+[g for p,g in use if p["subtype"]=="golf"])),1)
sand=verein(poly([g for p,g in land if p["class"] in("beach","sand")]),1)
see=verein(poly([g for p,g in wat if p["subtype"] in("reservoir","lake","pond","water","river","canal")]),1).intersection(LAND)
riff=verein(poly([g for p,g in land if p["class"]=="reef"]),1)
M=dict(land=enc(LAND,2,250),wood=enc(wood,11,15000),stadt=enc(stadt,10,12000),gruen=enc(gruen,7,6000),sand=enc(sand,2,150),see=enc(see,4,3500))
print('flaechen',time.time()-t0,flush=True)
seg=lad("segment");KL={"motorway":"r1","trunk":"r1","primary":"r1","secondary":"r2","tertiary":"r3","residential":"r4","unclassified":"r4","living_street":"r4","pedestrian":"r4"}
R={k:[] for k in("r1","r2","r3","r4")}
for p,g in seg:
  k=KL.get(p["class"])
  if k and p["subtype"]=="road" and g.intersects(BX):R[k].append(g.intersection(BX))
def linien(L,tol,lmin):
  m=linemerge([x for g in L for x in (g.geoms if hasattr(g,"geoms") else [g]) if x.geom_type=="LineString"])
  return [delta(pr(x).simplify(tol).coords) for x in m.geoms if pr(x).length>lmin]
for k in("r1","r2","r3"):M[k]=linien(R[k],2.2,12)
NETZ=linien(R["r4"],3,40)
z=lambda o:json.dumps(o,separators=(",",":"))
json.dump(M,open("karte.json","w"),separators=(",",":"));open("netz.js","w").write("window.NETZ="+z(NETZ))
for k,v in M.items():print(k,len(v),len(z(v)))
print("netz",len(NETZ),len(z(NETZ)))
