"""Draw the physical network once per segment, in projected metres."""
from PIL import Image, ImageDraw, ImageFont
from .extent import extent, local


def draw(rows, core, folder, flags):
    clip, _ = extent()
    x,y,X,Y = clip.bounds
    scale = min(1390/(X-x),1440/(Y-y))
    def pt(a,b):
        return round(780+(a-(x+X)/2)*scale),round(810-(b-(y+Y)/2)*scale)
    im = Image.new('RGB',(2400,1620),'#091729')
    d = ImageDraw.Draw(im)
    outline = [pt(*p) for p in clip.exterior.coords]
    d.polygon(outline,fill='#112941')
    blue, gold, green = '#61dbea','#ffb556','#85e5ad'
    for inside in (False,True):
        for i,r in enumerate(rows):
            if (i in core)==inside:
                d.line([pt(*local(*r[4:6])),pt(*local(*r[6:8]))],blue if inside else gold,2)
    d.line(outline,green,3)
    for pos in flags:
        a,b=pt(*pos)
        d.ellipse((a-11,b-11,a+11,b+11),fill='#ff5067',outline='white',width=2)
    def label(a,b,t,size,color='white'):
        d.text((a,b),t,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=color)
    label(1550,160,'URBANFLOW AI   /   02',32,green)
    label(1550,245,'Fujairah City',86)
    label(1550,365,'Road connectivity',52)
    label(1550,530,f'{len(core)/len(rows):.1%}',115,blue)
    label(1550,690,'of directed edges in the largest',35)
    label(1550,745,'mutually reachable group',35)
    for i,(color,t) in enumerate([(blue,'At least one direction in group'),(gold,'Other road segments'),('#ff5067','Unmatched in-city rules'),(green,'OSM city study area')]):
        a=900+80*i
        d.ellipse((1559,a+9,1581,a+31),fill=color)
        label(1610,a,t,32)
    d.line((1550,1350,1550+1000*scale,1350),'white',6)
    label(1550,1370,'1 km    /    North up',30)
    label(1550,1490,'© OpenStreetMap contributors · ODbL',27)
    label(1550,1530,'openstreetmap.org/copyright',25)
    im.save(folder/'connectivity.png')
