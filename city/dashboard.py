"""Offline SVG dashboard reusing the waterfront viewer shell and controls."""
import html,base64
from .style import *
from .export import ROOT

def dashboard(layers,stats):
    center=view()
    def pos(x,y):return (6300+x-center[0],6300-y+center[1])
    def path(g):
        if g.geom_type=='Polygon':return ''.join(path(r)+'Z' for r in [g.exterior,*g.interiors])
        if hasattr(g,'geoms'):return ''.join(path(q) for q in g.geoms)
        return 'M'+' '.join('%.2f,%.2f'%pos(x,y) for x,y in g.coords)
    data=split(layers)
    b=base64.b64encode(Path('city/standard.png').read_bytes()).decode()
    groups=[f'<g id="osm"><image width="12600" height="12600" xlink:href="data:image/png;base64,{b}"/></g>']
    menu=['<label><input type="checkbox" data-key="osm"><b style="background:white"></b>OSM Standard</label>']
    default=['land','water','coastline','buildings','trunk','primary','secondary','tertiary','service','residential','unclassified','parking','roundabouts','boundary','candidates','landmarks']
    for k in ORDER:
        col=COL[k];name=NAMES[k]
        check='checked' if k in default else ''
        menu.append(f'<label><input type="checkbox" data-key="{k}" {check}><b style="background:{col}"></b>{name}</label>')
        groups.append(f'<g id="{k}" stroke="{col}" fill="none" fill-rule="evenodd" stroke-linejoin="round">')
        for g,p in data[k]:
            attrs={a:v for a,v in p.items() if a not in ['node_ids','members','tags','interpretation'] and v not in [[],None]}
            attrs.update(p.get('tags',{}))
            info=name+' · '+' · '.join(f'{a} = {v:.2f}' if isinstance(v,float) else f'{a} = {v}' for a,v in attrs.items())
            if k=='candidates' and not p['roadside']:continue
            extra=f' data-m="{p["distance_m"]}"' if k=='candidates' else ''
            groups.append(f'<g data-info="{html.escape(info,quote=True)}"{extra}>')
            if g.geom_type=='Point':
                x,y=pos(g.x,g.y);r={'landmarks':50,'places':45,'candidates':39,'signals':30,'t_junctions':18,'four_way':22}.get(k,24)
                groups.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{col}" stroke="#091625" stroke-width="5"/>')
            else:
                fill=col if k in ('land','water','buildings','parking') else 'none'
                width={'boundary':26,'trunk':22,'primary':18,'secondary':13,'coastline':20,'tertiary':10,'service':5,'roundabouts':22,'previous':25,'buildings':2}.get(k,7)
                groups.append(f'<path d="{path(g)}" fill="{fill}" fill-opacity="{.66 if k in ("buildings","parking") else 1}" stroke-width="{width}"/>')
            groups.append('</g>')
        groups.append('</g>')
    shell=Path('annotation/viewer.html').read_text()
    shell=shell.replace('Fujairah waterfront','Fujairah City').replace('1.408 km²','65.054 km²')
    shell=shell[:shell.index('<div id="layers">')]+'''<div id="info" aria-live="polite">Click a feature for its tags and source ID.</div>
    <select id="threshold" aria-label="Parking distance">'''+''.join(f'<option value="{n}" {"selected" if n==CFG["default_m"] else ""}>{n} metres</option>' for n in CFG['thresholds_m'])+'''</select> <strong id="total"></strong>
    <p>Red dots are roadside junctions outside parking polygons, within the selected distance. Proximity alone does not establish a conflict.</p>
    <div id="layers">%%MENU%%</div><p>Place polygon 872858707 · Version 14<br>Blue T nodes and green four-arm nodes are inferred from shared road IDs and angles. Links use their parent road colour.</p>'''+shell[shell.index('</aside>'):]
    shell=shell.replace('cx=550,cy=640','cx=6300,cy=6300').replace('cx=550;cy=640','cx=6300;cy=6300').replace('1170/z','12600/z').replace('1350/z','12600/z').replace('[500,250','[5000,2000,1000,500,250').replace('Math.min(z*mult,35)','Math.min(z*mult,75)')
    shell=shell.replace("b.dataset.key!=='osm'",json.dumps(default)+".includes(b.dataset.key)")
    shell=shell.replace('</style>','''#info{max-height:140px;overflow:auto} select{background:#263f57;color:white;padding:6px;border:0;border-radius:4px}
    #total{color:#fa8791}g[data-info]:hover>path{stroke-width:12}#boundary path{pointer-events:stroke}
    </style>''')
    shell=shell.replace('</script>',"""function filter(){
    let visible=0;
    for(const el of document.querySelectorAll('[data-m]')){
       const show=+el.dataset.m<=+$('threshold').value;
       el.style.display=show?'':'none'; if(show)visible++}
    $('total').textContent=visible+' sites';}
    $('threshold').onchange=filter;filter();
    const radii=new Map([...map.querySelectorAll('circle')].map(c=>[c,+c.getAttribute('r')]));
    new MutationObserver(()=>{for (const [c,r] of radii){c.setAttribute('r',r/Math.pow(z,.77));c.setAttribute('stroke-width',5/Math.pow(z,.77))}}).observe(map,{attributes:true,attributeFilter:['viewBox']});
    </script>""")
    (ROOT/'interactive/Fujairah_City.html').write_text(shell.replace('%%MENU%%',''.join(menu)).replace('%%GEO%%',''.join(groups)))
