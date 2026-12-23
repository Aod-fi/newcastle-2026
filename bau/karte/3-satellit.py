import rasterio,numpy as np,json
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.windows import from_bounds as wb
from rasterio.transform import from_bounds
from concurrent.futures import ThreadPoolExecutor as T
W,S,E,N=151.17,-33.26,151.17+9000/8393,-32.60
w,h=9000,6600;tr=from_bounds(W,S,E,N,w,h)
def f(a):
  t,l,d,s=a;m=str(int(d[4:6]))
  with rasterio.open(f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/56/{t}/{d[:4]}/{m}/{s}_56{l}_{d}_0_L2A/TCI.tif") as r:
    b=transform_bounds(4326,r.crs,W,S,E,N);b=(max(b[0],r.bounds.left),max(b[1],r.bounds.bottom),min(b[2],r.bounds.right),min(b[3],r.bounds.top))
    win=wb(*b,r.transform).round_offsets().round_lengths();a=r.read(window=win);o=np.zeros((3,h,w),'uint8')
    reproject(a,o,src_transform=r.window_transform(win),src_crs=r.crs,dst_transform=tr,dst_crs=4326,resampling=Resampling.cubic,src_nodata=0,dst_nodata=0);return o.transpose(1,2,0)
L=[("H/LJ","HLJ","20260920","S2B"),("H/MJ","HMJ","20261011","S2C")]
with T(2) as ex:
  for i,o in enumerate(ex.map(f,L)):np.save(f"s{i}.npy",o);print(i,(o.sum(2)==0).mean())
