"""Orthographic 3D renderer. All traffic comes from SUMO FCD snapshots."""
import math, subprocess, sys
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pilot.compare import ROOT,ET
from city.prepare import load
from geometry import local
cv.setNumThreads(3)
nodes,ways,_=load()
origin=np.array([-3959,-889])
def coords(ids):
    return np.array([local(*nodes[i][2:]) for i in ids])-origin
buildings=[]
roads=[]
for i,(_,tags,ids) in ways.items():
    if not ids or np.linalg.norm(np.array(local(*nodes[ids[0]][2:]))-origin)>850:continue
    p=coords(ids)
    if 'building' in tags and len(ids)>3 and ids[0]==ids[-1]:
        buildings.append((p,float(tags['height']) if tags.get('height','').isdigit() else 6+i%9))
    if tags.get('highway') in ['service','residential','trunk_link','primary_link','secondary','unclassified']:
        roads.append(p)

def scene(key):
    path=ROOT/key
    net=ET.parse(path/'mall.net.xml')
    lanes=[np.array([list(map(float,q.split(','))) for q in lane.get('shape').split()])-origin for lane in net.findall('edge/lane')]
    signals=[(np.array([float(j.get('x')),float(j.get('y'))])-origin,int(t.get('offset'))) for t in net.findall('tlLogic') for j in net.findall('junction') if j.get('id')==t.get('id')]
    frames={}
    for _,s in ET.iterparse(path/'trace.xml'):
        if s.tag!='timestep':continue
        t=float(s.get('time'))
        if 360<=t<=540:
            frames[t]={v.get('id'):np.array([float(v.get('x'))+3959,float(v.get('y'))+889,float(v.get('angle')),float(v.get('speed'))]) for v in s}
        s.clear()
        if t>540:break
    return lanes,signals,frames,int(key.split('-')[0])

def render(data,t,angle,zoom,focus=(0,0),tilt=.72):
    lanes,signals,frames,cycle=data
    im=np.full((1080,1920,3),(39,26,15),np.uint8)
    c,s=math.cos(angle),math.sin(angle)
    mat=zoom*np.array([[c,s*tilt],[s,-c*tilt]])
    off=np.array([960,540])-np.array(focus)@mat
    dz=zoom*math.sqrt(1-tilt**2)
    def project(p,h=0):
        return np.int32(p@mat+off-[0,h*dz])
    def line(q,color,w=1):
        cv.polylines(im,[q],False,color,max(1,int(w)),cv.LINE_AA)
    def poly(q,color):
        cv.fillPoly(im,[q],color,lineType=cv.LINE_AA)
    for p in roads:line(project(p),(62,47,32),zoom*5)
    for w,col in [(4.2,(138,116,80)),(3.8,(76,61,45)),(3.02,(54,43,32))]:
        for p in lanes:line(project(p),col,w*zoom)
    # Recess the tunnel and keep the surface visually continuous.
    poly(project(np.array([[-41,-9],[42,-9],[42,6],[-41,6]])),(42,30,18))
    for p in lanes:
        if abs(p[:,0]).max()<23:line(project(p),(65,53,40),zoom*3.25)
    for left,right in [(-460,-58),(65,450)]:
        for x in range(left,right,26):
            for y in [-26,25]:
                pos=np.array([x,y])
                at=tuple(project(pos,4))
                line(np.array([project(pos),at]),(95,106,118),zoom*.18)
                cv.circle(im,at,max(2,int(.45*zoom)),(89,202,255),-1,cv.LINE_AA)
    for p in lanes:
        if len(p)<2:continue
        for first,last in zip(p,p[1:]):
            dist=np.linalg.norm(last-first)
            if dist<13:continue
            vec=(last-first)/dist
            shift=np.array([-vec[1],vec[0]])*1.48
            for k in range(1,int(dist)-3,9):
                line(project(first+shift+np.array([vec*k,vec*(k+3)])),(144,145,133),zoom*.14)
    tm=math.floor(t*2)/2
    cars=[]
    for key,v in frames[tm].items():
        x,y,a,speed=v
        end=frames[tm+.5].get(key,v)
        f=(t-tm)*2
        x+=f*(end[0]-x); y+=f*(end[1]-y)
        a=math.radians(a+f*((end[2]-a+180)%360-180))
        if key.startswith('tunnel') and -41<x<42:continue
        u,b=project(np.array([x,y]))
        if not (-70<u<1990 and -70<b<1150):continue
        cars.append((x,y,a,speed))
    if cars:
        x,y,a,speed=np.array(cars).T
        forward=np.stack([np.sin(a),np.cos(a)],1)
        right=np.stack([np.cos(a),-np.sin(a)],1)
        def carpts(points,z):
            return project(np.stack([np.stack([x,y],1)+forward*l+right*r for l,r in points],1),z)
        bodies=carpts([(0,-.94),(0,.94),(-4.6,.94),(-4.6,-.94)],.8)
        roofs=carpts([(-1,-.8),(-1,.8),(-3.75,.8),(-3.75,-.8)],1.35)
        lamps=carpts([(0,-.72),(0,.72),(-4.6,-.72),(-4.6,.72)],.9)
        for i,(body,roof,lights) in enumerate(zip(bodies,roofs,lamps)):
            poly(body+[2,4],(20,15,10))
            poly(body,(241,216,164) if speed[i]>.1 else (87,107,246))
            poly(roof,(96,65,35))
            line(lights[:2],(187,247,255),zoom*.35)
            line(lights[2:],(47,56,255),zoom*.42)
    for pos,offset in signals:
        phase=(t-offset)%cycle
        col=(128,255,50) if phase<cycle/2-9 else (40,204,255) if phase<cycle/2-6 else (65,52,255)
        at=tuple(project(pos,4))
        cv.circle(im,at,max(7,int(zoom*1.3)),(15,10,8),-1,cv.LINE_AA)
        cv.circle(im,at,max(5,int(zoom*.9)),col,-1,cv.LINE_AA)
    for p,h in sorted(buildings,key=lambda r:project(r[0].mean(0))[1]):
        base,top=project(p),project(p,h)
        if base[:,0].max()<0 or base[:,0].min()>1920 or top[:,1].min()>1080 or base[:,1].max()<0:continue
        for i in sorted(range(len(p)-1),key=lambda i:base[i:i+2,1].mean()):
            q=np.array([base[i],base[i+1],top[i+1],top[i]])
            poly(q,(74,62,46) if base[i+1,0]>base[i,0] else (86,75,61))
            for j in range(2,int(h),4):
                line(project(p[i:i+2],j),(93,181,248),zoom*.24)
        poly(top,(128,121,104))
        line(top,(186,201,204),zoom*.45)
        line(np.int32(.964*top+.036*top.mean(0)),(87,88,77),zoom*.32)
    light=cv.resize(cv.GaussianBlur(cv.resize(cv.subtract(im,(110,110,115,0)),(480,270)),(0,0),2),(1920,1080))
    return cv.addWeighted(im,1,light,1.6,0)

credit='© OpenStreetMap contributors  /  ODbL  •  openstreetmap.org/copyright'
def overlay(canvas,xy,txt,size,col=(235,239,242)):
    f=ImageFont.truetype('DejaVuSans.ttf',size)
    p=Image.new('L',(int(f.getlength(txt))+6,int(size*1.45)))
    ImageDraw.Draw(p).text((1,0),txt,font=f,fill=255)
    a=np.array(p)[:,:,None]/255
    x,y=xy
    region=canvas[y:y+p.height,x:x+p.width]
    region[:]=region*(1-a)+np.array(col[::-1])*a

def main():
    a,b,c=[scene(key) for key in ['90-2','60-2','90-3']]
    for name,data,args in [('Mall',a,(475,.32,4,(-44,15))),('Signal',b,(453,-.54,9,(32,7))),('Approach',c,(474,.21,7,(-85,-4)))]:
        im=render(data,*args)
        overlay(im,(32,1030),credit,19)
        cv.imwrite(str(ROOT/(name+'.png')),im)
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'Crossing.mp4')],stdin=subprocess.PIPE)
    for k in range(720):
        section=k//180
        u=k%180/180
        f=.5-.5*math.cos(math.pi*u)
        if section==0:
            im=render(a,450+30*u,.12+.29*f,3.3+2*f,(-60+45*f,18-10*f),.77-.16*f)
            title,sub='Four signals. One underpass.','90 s cycle    /    Two eastbound approach lanes'
        elif section==1:
            im=render(c,450+30*u,-.25+.45*f,7.1,(-123+80*f,-15),.65)
            title,sub='What if we added a lane?','Mean wait rose from 8.60 to 8.82 s    /    90 s cycle'
        elif section==2:
            im=render(b,450+30*u,-.55+.3*f,10-3*f,(50-45*f,7),.68)
            title,sub='What if we changed the timing?','Mean wait fell to 8.01 s    /    60 s cycle, original lanes'
        else:
            im=np.empty((1080,1920,3),np.uint8)
            for i,v in enumerate([a,b]):
                im[:,i*960:(i+1)*960]=render(v,450+30*u,.09,5.6,(0,0),.85)[:,480:1440]
            im[:,958:962]=(140,128,106)
            title,sub='Shorter waits. Fewer completed trips.','15 min completions across three runs    /    5,714 trips per layout after clearance'
        im[:105]=im[:105]*.18+np.array([24,14,7])
        im[870:]=im[870:]*.12+np.array([24,14,7])
        overlay(im,(50,32),'E89 × F19      /      SUMO     •     SYNTHETIC DEMAND      /      5×',26,(109,230,222))
        overlay(im,(1520,32),'01   02   03   04'.split()[section]+'    /    04',26)
        if section==3:
            for x,txt in [(50,'90 s    /    5,162 trips'),(1010,'60 s    /    5,106 trips')]:
                cv.rectangle(im,(x-10,124),(x+390,180),(34,20,10),-1)
                overlay(im,(x,130),txt,32)
        overlay(im,(50,884),title,52)
        overlay(im,(50,959),sub,32,(255,207,125))
        overlay(im,(50,1030),credit,19)
        im[1075:,:int((k+1)*1920/720)]=(184,221,84)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':main()
