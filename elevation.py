"""Sample a westward context grid in the same UTM frame as the diorama."""
import gzip, sys, urllib.request
import numpy as np
from geometry import UTM,X,Y
from pathlib import Path

URL='https://s3.amazonaws.com/elevation-tiles-prod/skadi/N25/N25E056.hgt.gz'
if __name__=='__main__':
    raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(URL,timeout=90).read()
    raster=np.frombuffer(gzip.decompress(raw),dtype='>i2').reshape(3601,3601)
    x,y=np.meshgrid(np.arange(-25000,-1800,150),np.arange(-12500,16500,150))
    lon,lat=UTM.transform(x+X,y+Y,direction='INVERSE')
    z=raster[np.rint((26-lat)*3600).astype(int),np.rint((lon-56)*3600).astype(int)]
    assert z.min()>-100
    np.savetxt('data/ridges.csv',z,fmt='%d',delimiter=',')
