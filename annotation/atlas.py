"""Six static plates and a standalone SVG viewer. Run python -m annotation.atlas."""
import base64,html,json
from pathlib import Path
import cairosvg
from .layers import OUT,build,export

C={'boundary':'#63F69D','coastline':'#36E5F8','buildings':'#D6E1E9','major':'#FFCE61',
   'primary':'#FFCE61','secondary':'#C7A0FF','tertiary':'#AB7CFF','residential':'#ABB5C3',
   'service':'#808D9E','unclassified':'#96A5B7','parking':'#FF993E','roundabouts':'#FFF7D0',
   't_junctions':'#9ADFFF','candidates':'#FF495F','land':'#223445','water':'#083E57','osm':'#F8F9FA'}
N={'boundary':'Study boundary','coastline':'Mapped coastline','buildings':'Building footprints','major':'Trunk and trunk links',
   'primary':'Primary','secondary':'Secondary','tertiary':'Tertiary','residential':'Residential',
   'service':'Service','unclassified':'Unclassified','parking':'Mapped parking','roundabouts':'Roundabouts',
   't_junctions':'T-junctions · inferred','candidates':'Review sites · inferred','land':'Land','water':'Water','osm':'OSM Standard'}
roads=['service','unclassified','residential','tertiary','secondary','primary','major']
allkeys=['osm','water','land','buildings','parking']+roads+['coastline','roundabouts','t_junctions','candidates','boundary']
names=['01_OSM_Boundary','02_Coastline','03_Buildings','04_Road_Hierarchy','05_Junctions_Parking','06_Combined']
def text(x,y,t,size=28,c='#ECF4FA',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{c}" font-family="DejaVu Sans" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}">{html.escape(str(t))}</text>'

def path(g):
    if g.geom_type=='Polygon':return ''.join(path(r)+'Z' for r in [g.exterior,*g.interiors])
    if hasattr(g,'geoms'):return ''.join(path(q) for q in g.geoms)
    return 'M'+' '.join(f'{x+550:.2f},{640-y:.2f}' for x,y in g.coords)

def dot(x,y,r,c,stroke='#081424',sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'

def feature(g,p,k,i):
    c=C[k]
    if k=='t_junctions':return dot(g.x+550,640-g.y,4.6,c)
    if k=='candidates':return dot(g.x+550,640-g.y,9,c,'#340F22',1.6)+dot(g.x+550,640-g.y,3.3,'#fff','none')
    d=path(g)
    def ink(col,w,fill='none',op=1):
        return f'<path d="{d}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" fill="{fill}" fill-rule="evenodd" fill-opacity="{op}"/>'
    if k in ('land','water'):return ink('none',0,c)
    if k=='boundary':return ink('#052521',10)+ink(c,5)
    if k=='coastline':return ink('#0B2437',7)+ink(c,3.6)
    if k=='buildings':
        if i==3:return ink(c,1.65,'#8C9EAE',.38)
        return ink('#8C9EAE' if i==6 else '#435566',.85,'#B7C4D1',.37 if i==6 else .12)
    if k=='parking':return ink(c,2.1,c,.62)
    if k=='roundabouts':return ink('#061523',6)+ink(c,3.2)
    w={'major':5,'primary':5,'secondary':4.4,'tertiary':3.6,'residential':2.45,'service':1.65,'unclassified':2.2}[k]
    if i in (2,3):return ink('#35495B',w*.67)
    if i==5:return ink('#8292A3',w*.83)
    return ink('#142436',w+1.6)+ink(c,w)

def groups(layers,i):
    data={k:[] for k in allkeys}
    for k,items in layers.items():
        for g,p in items:
            key=k
            if k=='roads':
                key=p['highway'].removesuffix('_link')
                if key=='trunk':key='major'
            data[key].append((g,p))
    result={}
    for k in allkeys:
        if i==1 and k not in ('osm','boundary'):continue
        if k=='osm':
            if i not in (0,1):continue
            b=base64.b64encode(Path('annotation/osm_standard.png').read_bytes()).decode()
            result[k]=f'<image width="1100" height="1280" xlink:href="data:image/png;base64,{b}"/>'
            continue
        if i in (2,3,4) and k in ['roundabouts','parking','t_junctions','candidates']:continue
        if i==2 and k in ['buildings',*roads]:continue
        if i==4 and k=='buildings':continue
        items=[]
        for g,p in data[k]:
            body=feature(g,p,k,i or 6)
            if i==0:
                info=' · '.join(f'{a} = {b}' for a,b in p.items() if b is not None)
                body=f'<g data-info="{html.escape(info,quote=True)}">{body}</g>'
            items.append(body)
        result[k]=''.join(items)
    return result

def legend(k,y,label,val):
    c=C[k]
    if k in ('candidates','t_junctions'):icon=dot(102,y-9,10,c)
    elif k=='roundabouts':icon=dot(102,y-9,13,'none',c,4)
    elif k in ('parking','buildings','boundary','water','land','osm'):
        icon=f'<rect x="83" y="{y-23}" width="39" height="27" rx="3" fill="{c}" fill-opacity=".36" stroke="{c}" stroke-width="3"/>'
    else:icon=f'<path d="M82 {y-10}h42" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
    return icon+text(150,y,label,27)+text(762,y,val,27,'#C0D3E3',700,'end')

def plate(i,l,m):
    r=m['road_ways']; n=m['counts']
    focus=[
    ('Study area','Fujairah waterfront','1.408','km²','A coastal sample of Fujairah city.','The green line marks the project crop.'),
    ('Land & water','The harbour edge',f"{m['coast_m']/1000:.3f}",'km','The traced shoreline includes harbour arms.','The rectangle closes the land and water areas.'),
    ('Built form','Building outlines',str(n['buildings']),'footprints','Closed OSM building ways inside the crop.','Gaps can reflect incomplete mapping.'),
    ('Road network','Street hierarchy',str(n['roads']),'road ways','One street can consist of several OSM ways.','Gold shows trunk roads and their links here.'),
    ('Junctions','Parking proximity',str(n['candidates']),'review sites','Red marks T nodes within 25 m of parking.','These are screening results, not crash reports.'),
    ('Fujairah','Combined layers',str(n['candidates']),'review sites','Red marks T nodes within 25 m of parking.','No traffic incidents or violations are inferred.')][i-1]
    title,sub,value,units,note,note2=focus
    base=('boundary','Study area','1.10 × 1.28 km')
    shore=('coastline','Coastline',f"{m['coast_m']:,} m")
    bld=('buildings','Building footprints',n['buildings'])
    major=('major','Trunk + links',r['trunk']+r['trunk_link'])
    purple=('tertiary','Secondary + tertiary',r['secondary']+r['tertiary'])
    grey=('residential','Other local roads',r['service']+r['residential']+r['unclassified'])
    park=('parking','Parking polygons',n['parking'])
    rnd=('roundabouts','Roundabouts',n['roundabouts'])
    tj=('t_junctions','T-junctions · inferred',n['t_junctions'])
    warn=('candidates','Review sites · inferred',n['candidates'])
    rows=[
    [base,('osm','OpenStreetMap','Standard')],
    [base,shore,('land','Land','62.48%'),('water','Water','37.52%')],
    [base,bld,shore,('residential','Roads','context')],
    [base,major,('primary','Primary',r['primary'])]+[(k,N[k],r[k]) for k in ['secondary','tertiary','residential','service','unclassified']],
    [base,shore,('residential','Road centrelines',n['roads']),park,rnd,tj,warn],
    [base,shore,bld,major,purple,grey,park,rnd,tj,warn]][i-1]
    surf='#0A1422'; mint='#63F69D'; muted='#A6BCD0'
    a=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2200" height="1580">',f'<rect width="2200" height="1580" fill="{surf}"/>']
    a+=[text(80,100,'URBANFLOW  /  AI',31,mint,700),text(762,100,f'0{i}   /   06',25,muted,700,'end'),
        '<path d="M80 141H762 M80 570H762 M80 1295H762 M80 1472H2120" stroke="#304254" stroke-width="2"/>',
        text(80,265,title,79,'#F3F7FD',700),text(82,330,sub,40,muted),text(77,486,value,107,mint,700),
        text(760,480,units,37,'#E0EAF4',400,'end'),text(82,627,'MAP KEY',22,muted,700)]
    for j,(k,label,val) in enumerate(rows):a.append(legend(k,697+j*61,label,val))
    if i in (1,2,3):
        extra={1:['CENTRE  /  WGS 84','25.1305° N    56.3561° E','CORNICHE ROAD','AL GURFA ROAD','AL NAKHEEL ROAD'],
               2:['PROJECTED AREA','879,681 m²  land','528,319 m²  water'],
               3:['HEIGHT SOURCES','31  tagged floor counts','163  building type estimates']}[i]
        for j,line in enumerate(extra):a.append(text(82,1000+j*52,line,23 if j==0 else 27,muted if j==0 else '#D2E1EF',700 if j==0 else 400))
    a+=[text(82,1362,note,25),text(82,1410,note2,25,muted)]
    a.append('<g transform="translate(895 57) scale(1.10)">')
    a.extend(groups(l,i).values())
    if i>1:
        a.append(text(902,302,'GULF OF OMAN',19,'#7CC8D9',700,'middle'))
        a.append('<path d="M840 320h124" stroke="#44849B" stroke-width="1.5"/>')
    if i==4:
        # Label three long corridors using the names preserved in OSM.
        for road,x,y,angle in [('Al Gurfa Road',384,628,-90),('Corniche Road',533,409,-90),('Al Nakheel Road',160,155,-2)]:
            if road in m['road_names']:
                a.append(f'<g transform="translate({x} {y}) rotate({angle})"><rect x="-92" y="-18" width="184" height="32" rx="5" fill="#0A1422" fill-opacity=".9"/>'+text(0,5,road,17,'#F0F5FA',700,'middle')+'</g>')
    a.extend(['</g>',text(2148,89,'N',23,'white',700,'middle'),'<path d="M2148 102l-13 40 13-8 13 8Z" fill="#DCEAF4"/>',
        text(80,1535,'FUJAIRAH   /   UAE      •      UTM 40N',22,muted,700),
        text(745,1535,'© OpenStreetMap contributors  ·  openstreetmap.org/copyright',22,'#DCE8F4'),
        '<path d="M1830 1535v-10h275v10 M1967.5 1525v10" stroke="#E8EFF8" fill="none" stroke-width="4"/>',
        text(1830,1512,'0',20),text(2105,1512,'250 m',20,'#ECF4FA',400,'end'),'</svg>'])
    cairosvg.svg2png(bytestring=''.join(a).encode(),write_to=str(OUT/(names[i-1]+'.png')))

def main():
    layers,m=build()
    export(layers,m)
    for i in range(1,7):plate(i,layers,m)
    print(json.dumps(m,indent=2))
    if Path('annotation/viewer.html').exists():
        template=Path('annotation/viewer.html').read_text()
        geo=groups(layers,0)
        menu=''.join(f'<label><input type="checkbox" data-key="{k}" {"checked" if k!="osm" else ""}><b style="background:{C[k]}"></b>{N[k]}</label>' for k in geo)
        content=''.join(f'<g id="{k}">{v}</g>' for k,v in geo.items())
        (OUT/'Fujairah_Interactive.html').write_text(template.replace('%%MENU%%',menu).replace('%%GEO%%',content))

if __name__=='__main__':main()
