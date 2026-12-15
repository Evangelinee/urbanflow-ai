"""Batched architectural trim, road paint and placement of reusable props."""
import math, random
import shapely as s
from pathlib import Path


def dress(layers,mesh,buildings,street,land,lines):
    rng=random.Random(2407)
    props=[]
    def face(mat,pts):
        v,f=layers.setdefault(mat,[[],[]])
        f.append(list(range(len(v),len(v)+len(pts))))
        v.extend(pts)

    def box(mat,x,y,z,w,d,h,ux=1,uy=0):
        a=[(x+i*w*ux-j*d*uy,y+i*w*uy+j*d*ux,z)
           for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        b=[(u,v,z+h) for u,v,_ in a]
        face(mat,b)
        for i in range(4):
            face(mat,[a[i-1],a[i],b[i],b[i-1]])

    for poly,h,wid,src in buildings:
        p=poly.representative_point()
        near=abs(p.x+160)<150 and -320<p.y<320
        n=max(1,round(h/3.2))
        floor=h/n
        ring=poly.exterior.coords
        for (x,y),(xx,yy) in zip(ring,ring[1:]):
            length=math.hypot(xx-x,yy-y)
            if length<.5:continue
            u,v=(xx-x)/length,(yy-y)/length
            def trim(mat,c,z,w,depth,height,offset=0):
                box(mat,x+c*u+offset*v,y+c*v-offset*u,z,w,depth,height,u,v)
            trim('cream',length/2,h-.13,length,.32,.55)
            bays=int(length/3.05)
            if not bays:continue
            pitch=length/bays
            for k in range(n):
                if near or k%3==0:
                    trim('cream',length/2,k*floor+.02,length,.48,.17)
                for j in range(bays):
                    c=(j+.5)*pitch
                    z=k*floor+(.24 if k==0 else .8)
                    wh=floor-(.75 if k==0 else 1.38)
                    w=pitch*(.79 if k==0 else .6)
                    m=rng.choice(['lit','honey','glass','glass','glass','blueglass','blueglass'])
                    if near:
                        trim('bronze',c,z-.09,w+.19,.22,wh+.18,.06)
                        trim('cream',c,z-.13,w+.32,.48,.13,.14)
                        trim('bronze',c,z,.065,.07,wh,.215)
                    edge=.182 if near else .04
                    a,b=c-w/2,c+w/2
                    face(m,[(x+t*u+edge*v,y+t*v-edge*u,Z) for t,Z in
                            [(a,z),(b,z),(b,z+wh),(a,z+wh)]])
                    if near and k==0:
                        trim('awning',c,wh+.42,pitch*.96,1.25,.19,.55)
                    if near and n>3 and j%3==1 and k:
                        trim('cream',c,z-.74,w+.5,1.15,.17,.48)
                        trim('blueglass',c,z-.57,w+.43,.06,.8,1.02)
                        trim('bronze',c,z+.23,w+.46,.09,.07,1.02)
        if poly.contains(p.buffer(3)):
            box('concrete',p.x,p.y,h,4,3,2.3)
            box('cream',p.x,p.y,h+2.3,4.3,3.3,.2)
        for _ in range(min(12,int(poly.area/95))):
            a,b,c,d=poly.bounds
            x,y=rng.uniform(a,c),rng.uniform(b,d)
            if poly.contains(s.Point(x,y).buffer(1.25)) and p.distance(s.Point(x,y))>4:
                box('metal',x,y,h,1.75,1,.95)
                box('bronze',x,y,h+.95,1.22,.77,.05)
                for j in range(6):box('metal',x-.5+j*.2,y,h+1,.06,.77,.035)

    footprint=s.union_all([b[0] for b in buildings])
    walk=street.buffer(2.35,quad_segs=2).intersection(land).difference(street).difference(footprint)
    mesh('walk',walk,.27,.025)
    curb=street.buffer(.32,quad_segs=2).intersection(walk)
    mesh('cream',curb,.29)
    mesh('ochre',street.difference(street.buffer(-.20)),.135)
    free=land.difference(street.buffer(.55)).difference(footprint.buffer(1))
    s.prepare(free)
    for line,w,count,main in lines:
        for part in s.get_parts(line.intersection(land)):
            if part.length<2:continue
            def position(t,offset):
                a=part.interpolate(max(0,t-.35))
                b=part.interpolate(t+.35)
                L=max(.0001,a.distance(b))
                u,v=(b.x-a.x)/L,(b.y-a.y)/L
                p=part.interpolate(t)
                return p.x-v*offset,p.y+u*offset,u,v
            for i in range(1,count):
                for t in range(4,int(part.length)-2,7):
                    x,y,u,v=position(t,w*(i/count-.5))
                    if street.boundary.distance(s.Point(x,y))<w*.65:
                        box('paint',x,y,.14,3,.15,.012,u,v)
            for t in range(5,int(part.length),14 if main else 24):
                for side in [-1,1]:
                    x,y,u,v=position(t,side*(w/2+1.22))
                    if free.contains(s.Point(x,y)):
                        lamp=(t-5)%(42 if main else 72)==0
                        props.append(('lamp' if lamp else 'palm' if main else 'tree',
                                      x,y,1 if lamp else rng.uniform(.72,1.25),math.atan2(-side*u,side*v)))
    # Sparse planted areas, with clearance from the mapped road and building edges.
    garden=free.buffer(-5)
    s.prepare(garden)
    for _ in range(1450):
        x,y=rng.uniform(-550,550),rng.uniform(-640,640)
        if garden.contains(s.Point(x,y)):
            props.append(('tree',x,y,rng.uniform(.6,1.42),rng.random()*6))
    grid=[[int(x) for x in line.split(',')] for line in Path('data/ridges.csv').read_text().splitlines()]
    # A separate scaled relief behind the western edge. True grid spacing is 150 m.
    verts=[(-620+(-25000+150*j+1800)*.095,(-12500+150*i)*.18,z*.21-33)
           for i,row in enumerate(grid) for j,z in enumerate(row)]
    width=len(grid[0])
    faces=[[k,k+1,k+1+width,k+width] for k in range(len(verts)-width) if (k+1)%width]
    layers['ridge']=[verts,faces]
    return props
