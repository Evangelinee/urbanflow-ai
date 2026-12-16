"""Projected cartography at print resolution. All points use measured local metres."""
from functools import lru_cache
from .style import *
from .reference import Image,ImageDraw,ImageFont,MAPS
from .export import ROOT
from PIL import ImageColor
from shapely.affinity import translate
FILES=['','Standard','Comparison','Coast','Footprints','Roads','Junctions','Parking','Review_sites','Combined','Mall_E89']
BG='#091625';INK='#F0F7FE';MUTED='#A9BFD4';MINT=COL['boundary']
@lru_cache(None)
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)

def plates(layers,stats):
    data=split(layers)
    routes=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','service']
    count=stats['counts']; near=stats['roadside']; D=CFG['default_m']
    cards={
    2:('Study areas','46.2×','area ratio',['boundary','previous','coastline'],['City polygon    65.054 km²','Previous tile    1.408 km²','Overlap            0.801 km²'],['The earlier rectangle included','harbour water beyond the','mapped settlement edge.']),
    3:('Coastline',f"{stats['coast_km']:.2f}",'km inside the city',['coastline','boundary','water','land'],['Land     64.005 km²','Water     1.048 km²'],['Only shoreline inside the city','polygon is highlighted. Water','includes mapped inland areas.']),
    4:('Built form',f"{count['buildings']:,}",'building features',['buildings','boundary','coastline'],['Mapped footprints','OSM ways and relations'],['Open space can also reflect','gaps in building coverage.']),
    5:('Road network',f"{stats['total_km']:.2f}",'km of centrelines',['motorway','trunk','primary','secondary','tertiary','residential','service','unclassified'],['3,951 ways   /   8,584 segments'],['Links share the parent colour.','Divided roads count each','mapped carriageway.']),
    6:('Junctions','3,528','T and four-arm nodes',['roundabouts','mini_roundabouts','t_junctions','four_way','signals','crossings'],['Road connectivity','and approach angles'],['T and four-arm counts refer','to nodes. A divided road may','have several at one crossing.']),
    7:('Parking','175','parking polygons',['parking','parking_aisles','service','boundary'],['Mapped areas and access'],['No occupancy information.','Private and public areas may','both appear on this map.']),
    8:('Site screening',str(near[str(D)]),f'roadside nodes at {D} m',['candidates','parking','boundary'],[f"{d} m     /     {v} nodes" for d,v in near.items()],['Outside parking polygons,','with a non-service road.','No observed incidents.']),
    9:('Fujairah City','65.054','km² of mapped city',['boundary','coastline','buildings','trunk','secondary','service','parking','roundabouts','candidates'],['Combined geography'],['Gold includes primary roads.','Red shows review sites at 25 m.','No observed incidents.']),
    10:('Fujairah Mall','E89','Al Sharqi Road × F19',['buildings','trunk','primary','service','parking','parking_aisles','crossings','signals','candidates'],['Intersection detail'],['Roads crossing on the map','need a shared node to count','as connected.'])}
    def draw(i,portrait):
        title,val,unit,legend,details,notes=cards[i]
        W,H=(2160,2700) if portrait else (3840,2880)
        img=Image.new('RGB',(W,H),BG)
        d=ImageDraw.Draw(img)
        def label(x,y,t,size=44,c=INK,bold=False,anchor='la'):
            d.text((x,y),str(t),font=font(size,bold),fill=c,anchor=anchor)
        def line(coords,c,w):d.line(coords,c,width=w,joint='curve')
        def dot(x,y,r,c,edge=BG,sw=2):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=sw)
        cx,cy=view()
        mx,my,scale=(1080,1335,.181) if portrait else (2350,1415,.231)
        if i==10:cx,cy,scale=-4000,-878,(3.35 if portrait else 4.55)
        def xp(x,y):return (mx+(x-cx)*scale,my-(y-cy)*scale)
        bounds=s.box(cx-(mx-(0 if portrait else 1000))/scale,cy-((2380 if portrait else 2720)-my)/scale,cx+(W-mx)/scale,cy+(my-(280 if portrait else 0))/scale)
        def geom(g,k,c,width,fill=None):
            if g.is_empty:return
            if hasattr(g,'geoms'):
                for piece in g.geoms:geom(piece,k,c,width,fill)
            elif g.geom_type=='Polygon':
                coords=[xp(*p) for p in g.exterior.coords]
                if fill:d.polygon(coords,fill=fill)
                if width:line(coords,c,width)
                for ring in g.interiors:
                    d.polygon([xp(*p) for p in ring.coords],fill=COL['water'] if k=='land' else COL['land'])
            elif g.geom_type=='Point':
                x,y=xp(g.x,g.y)
                dot(x,y,width,c,BG,2 if width>5 else 1)
            else:line([xp(*p) for p in g.coords],c,width)
        if i==10:
            d.rectangle((0 if portrait else 1000,270 if portrait else 10,W,2380 if portrait else 2710),fill=COL['land'])
        for k in ORDER:
            if k in ['places','landmarks']:continue
            if k=='previous' and i!=2:continue
            if k=='buildings' and i not in (2,4,7,8,9,10):continue
            if k=='parking' and i not in (7,8,9,10):continue
            if k=='parking_aisles' and i not in (7,10):continue
            if k in ('t_junctions','four_way','mini_roundabouts') and i!=6:continue
            if k in ('crossings','signals','crossing_ways') and i not in (6,10):continue
            if k=='roundabouts' and i not in (6,9):continue
            if k=='candidates' and i not in (8,9,10):continue
            c=COL[k];width=3;fill=None
            if k in ['land','water']:fill=c;width=0
            elif k=='boundary':width=7
            elif k=='previous':width=10
            elif k=='coastline':width=8 if i==3 else 4
            elif k=='buildings':
                c='#DAE5EF' if i in (4,10) else '#A2B3C6';fill='#8598AB' if i in (4,10) else '#516479';width=2 if i in (4,10) else 1
            elif k in routes:
                width={'motorway':9,'trunk':6,'primary':5,'secondary':4,'tertiary':3,'unclassified':2,'service':2,'residential':2}[k]
                if i not in [5,9,10]:
                    c='#394B5A' if i not in [7,8] else '#536678';width=max(1,width//2)
                    if i==7 and k=='service':c='#9CAFC3';width=3
                if i==10:width=int(width*3.3)
            elif k=='parking':width=3;fill='#BC622B' if i==10 else '#F18C37'
            elif k=='parking_aisles':width=4 if i==10 else 2;c='#E1E5F0'
            elif k in ('roundabouts','crossing_ways'):width=5 if k=='roundabouts' else 3
            elif k in ('candidates','signals','mini_roundabouts','crossings','t_junctions','four_way'):
                width={'candidates':9 if i==8 else 7,'signals':9,'mini_roundabouts':10,'crossings':5,'t_junctions':4,'four_way':6}[k]*(2 if i==10 else 1)
            if portrait and i!=10:width=max(1,round(width*.84)) if width else 0
            for g,p in data[k]:
                if k=='candidates' and (not p['roadside'] or p['distance_m']>D):continue
                if i==10:
                    if not bounds.intersects(g):continue
                    g=g.intersection(bounds)
                geom(g,k,c,width,fill)
        def chip(x,y,t,sz=34):
            x,y=xp(x,y)
            size=round(sz*.88) if portrait else sz
            w=font(size,True).getlength(t)/2
            d.rounded_rectangle((x-w-13,y-size*.8,x+w+13,y+size*.8),8,fill=BG)
            label(x,y,t,size,INK,True,'mm')
        if i==10:
            chip(-4100,-760,'Fujairah Mall',42)
            chip(-3840,-893,'E89',39)
            chip(-3960,-1050,'F19',39)
        elif i in (2,3,5,9):
            for pt,p in data['places']:
                name=p['tags'].get('name:en')
                if name in ['Madhab','Al Gurfaa','Al Faseel','Sakamkam','Ishwais'] and i!=3:chip(pt.x,pt.y,name)
            if i==2:
                x,y=xp(670,0)
                label(x,y,'PREVIOUS',28,COL['previous'],True)
                label(x,y+40,'TILE',28,COL['previous'],True)
            if i!=2:chip(1390,1080,'Gulf of Oman',29)
        if portrait:
            d.rectangle((0,0,W,265),fill=BG)
            d.rectangle((0,2390,W,H),fill=BG)
            label(77,43,f'URBANFLOW  /  AI     •     FUJAIRAH     /     {i:02}',37,MINT,True)
            label(72,112,title,89,INK,True)
            label(W-70,112,val,85,MINT,True,'ra')
            label(W-70,213,unit,34,MUTED,False,'ra')
            for j,k in enumerate(legend):
                x=72+404*(j%5);y=2440+(j//5)*74
                dot(x+11,y+17,12,COL[k])
                label(x+38,y,NAMES[k] if k!='trunk' else ('Major roads' if i==9 else 'Trunk'),31,INK,True)
            label(70,2622,'© OpenStreetMap contributors  ·  openstreetmap.org/copyright',29,MUTED)
        else:
            d.rectangle((0,0,998,H),fill=BG)
            label(92,90,'URBANFLOW  /  AI',46,MINT,True)
            label(920,90,f'{i:02}    /    10',40,MUTED,True,'ra')
            line([(94,197),(915,197)],'#35485C',3)
            label(88,315,title,94,INK,True)
            label(88,546,val,150,MINT,True)
            label(94,754,unit,52,INK)
            for j,t in enumerate(details):label(94,885+j*59,t,39,MUTED)
            label(95,1130,'MAP KEY',34,MINT,True)
            for j,k in enumerate(legend):
                y=1259+j*96
                if k in ['signals','crossings','t_junctions','four_way','candidates','mini_roundabouts']:dot(124,y,15,COL[k])
                elif k=='roundabouts':dot(124,y,19,BG,COL[k],6)
                else:line([(93,y),(158,y)],COL[k],12)
                name=NAMES[k]
                if i==9:name={'trunk':'Major roads','secondary':'Secondary / tertiary','service':'Local roads'}.get(k,name)
                label(197,y,name,40,INK,False,'lm')
                num=len(data[k])
                if i==9 and k in routes:num=None
                if k in ['water','land','coastline','boundary','previous']:num=None
                if k=='candidates':num=near[str(D)]
                if i==10:num=None
                if num is not None:label(908,y,f'{num:,}',40,MUTED,True,'rm')
            for j,t in enumerate(notes):label(93,2320+j*62,t,40,MUTED)
            d.rectangle((0,2720,W,H),fill=BG)
            line([(92,2730),(W-92,2730)],'#35485C',3)
            label(94,2770,'FUJAIRAH   /   UAE       •       UTM 40N',35,MUTED,True)
            label(1320,2770,'© OpenStreetMap contributors  ·  openstreetmap.org/copyright',35,MUTED)
        x=W-92 if not portrait else W-73;y=125 if not portrait else 355
        label(x,y,'N',43,INK,True,'mm')
        d.polygon([(x,y+40),(x-23,y+113),(x,y+100),(x+23,y+113)],fill=INK)
        length=100 if i==10 else 2000
        x2=W-115;y2=2820 if not portrait else 2658
        if portrait:length=50 if i==10 else 1000
        x1=x2-length*scale
        line([(x1,y2-13),(x1,y2),(x2,y2),(x2,y2-13)],INK,5)
        label(x1,y2-22,'0',31,INK,False,'lb')
        label(x2,y2-22,f'{length} m' if length<1000 else f'{length//1000} km',31,INK,False,'rb')
        if portrait:img=img.resize((1080,1350),Image.Resampling.LANCZOS)
        dest=ROOT/'screenshots' if portrait else MAPS
        img.save(dest/f'{i:02}_{FILES[i]}.png')

    for i in [2,3,4,5,6,7,8,9,10]:
        draw(i,False)
        if i in (2,5,8,9,10):draw(i,True)

