"""Reference sheet. Retain the cached Standard map at its native display size."""
from .extent import *
from PIL import Image,ImageDraw,ImageFont
MAPS=Path('outputs/maps')
def reference():
    MAPS.mkdir(exist_ok=True,parents=True)
    im=Image.new('RGB',(2160,1500),'#0A1626')
    base=Image.open('city/standard.png').convert('RGB')
    im.paste(base,(710,40))
    dr=ImageDraw.Draw(im)
    g,meta=verify()
    a,b,c,d=g.bounds
    pts=[(1410+(x-(a+c)/2)/9,740-(y-(b+d)/2)/9) for x,y in g.exterior.coords]
    for color,width in [('#0E4338',9),('#36FA8A',5)]:dr.line(pts,color,width,joint='curve')
    def label(x,y,value,size,bold=False,colour='#ECF6FF'):
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
        dr.text((x,y),value,fill=colour,font=f)
    green='#65F4A1'
    label(62,78,'URBANFLOW  /  AI      01',32,True,green)
    label(60,212,'Fujairah City',78,True)
    label(64,330,'Mapped settlement extent',36)
    label(60,512,f"{meta['area_km2']:.3f} km²",74,True,green)
    label(64,628,f"{meta['perimeter_km']:.3f} km perimeter",34)
    dr.line((64,824,140,824),green,7)
    label(164,801,'OSM way 872858707',34,True)
    for j,t in enumerate(['Version 14  /  place=city','The green line follows the mapped','place. It does not establish a legal','municipal boundary.']):label(64,889+j*53,t,30)
    label(63,1205,'N ↑      UTM 40N',29,True)
    dr.line((64,1342,64,1328,397,1328,397,1342),green,4)
    label(64,1351,'0',26)
    label(330,1351,'3 km',26)
    label(710,1451,'© OpenStreetMap contributors  •  Standard cartography  •  openstreetmap.org/copyright',25)
    im.save(MAPS/'01_Standard.png')
if __name__=='__main__':reference()
