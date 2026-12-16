"""Render the SUMO trace and three fixed-scale stop density panels."""
import json, math, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from .scenarios import OUT, ET
from city.prepare import load
from geometry import local

BG='#09172a'
WHITE='#f2f6ff'
MINT='#59eed2'
GOLD='#ffbc58'
RED='#ff5666'
credit='© OpenStreetMap contributors  ·  ODbL  ·  openstreetmap.org/copyright'


@lru_cache(None)
def font(size):
    return ImageFont.truetype('DejaVuSans.ttf',size)


def label(d,x,y,t,size=26,c=WHITE):
    d.text((x,y),t,font=font(size),fill=c)


def base(im,pt,scale):
    d=ImageDraw.Draw(im)
    n,w,_=load()
    for _,tags,ids in w.values():
        if 'building' in tags and len(ids)>3 and ids[0]==ids[-1]:
            poly=[pt(*local(*n[j][2:])) for j in ids]
            d.polygon(poly,'#182e44','#294258')
    net=ET.parse(OUT/'mall.net.xml')
    for lane in net.findall('edge/lane'):
        coords=[pt(*map(float,p.split(','))) for p in lane.get('shape').split()]
        d.line(coords,'#40536c',round(3.2*scale),joint='curve')
    return net


def heat(data):
    im=Image.new('RGB',(1920,1080),BG)
    d=ImageDraw.Draw(im)
    label(d,60,48,'FUJAIRAH MALL    /    SUMO    •    03B',28,MINT)
    label(d,55,100,'Where did simulated vehicles stop?',58)
    scale=1.75
    def pt(x,y):return round(300+(x+3960)*scale),round(310-(y+890)*scale)
    tile=Image.new('RGB',(600,620),'#0d2035')
    base(tile,pt,scale)
    colors=['#58c9ed','#fdd663','#ff974f','#ff445e']
    for i,(level,cells) in enumerate(data.items()):
        x=40+i*620
        panel=tile.copy()
        pen=ImageDraw.Draw(panel)
        for (a,b),count in cells:
            u,v=pt(a*5,b*5+5)
            pen.rectangle((u,v,u+8,v+8),colors[sum(count/6>=k for k in (30,120,300))])
        im.paste(panel,(x,270))
        label(d,x,202,f'{level} demand',34)
        label(d,x+20,284,'F19',20)
        label(d,x+20,522,'E89',20)
    label(d,45,915,'Stopped vehicle-seconds per 5 m cell   /   mean of three 15-minute runs',26)
    for i,t in enumerate(['<30','30–119','120–299','300+']):
        x=1120+188*i
        d.rectangle((x,919,x+24,943),colors[i])
        label(d,x+36,914,t,24)
    label(d,45,995,credit,22)
    label(d,1320,995,'Synthetic demand   •   North up',22,MINT)
    im.save(OUT/'queues.png')


def movie(frames):
    im=Image.new('RGB',(1920,1080),BG)
    scale=3.45
    def pt(x,y):return round(932+(x+3990)*scale),round(553-(y+886)*scale)
    net=base(im,pt,scale)
    d=ImageDraw.Draw(im)
    lights=[(pt(float(j.get('x')),float(j.get('y'))),int(t.get('offset')))
            for t in net.findall('tlLogic') for j in net.findall('junction') if j.get('id')==t.get('id')]
    assert len(lights)==4 and len(frames)==181
    d.rectangle((0,0,1920,110),BG)
    label(d,42,21,'Fujairah Mall   /   E89 × F19',43)
    label(d,1250,34,'HIGH DEMAND    •    SYNTHETIC    /    5×',28,MINT)
    label(d,380,235,'FUJAIRAH MALL',23)
    label(d,100,429,'E89',27)
    label(d,1120,152,'F19',27)
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
          '-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17',
          '-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'Fujairah_SUMO.mp4')],stdin=subprocess.PIPE) as proc:
        for k in range(540):
            j=k//3
            f=k%3/3
            t=450+k/6
            after={v[-1]:v for v in frames[j+1]}
            img=im.copy()
            pen=ImageDraw.Draw(img)
            count=0
            for v in frames[j]:
                x,y,a,s,key=v
                end=after.get(key,v)
                x+=f*(end[0]-x)
                y+=f*(end[1]-y)
                if key.startswith('tunnel') and -4000<x<-3916:continue
                u,b=pt(x,y)
                if not (5<u<1915 and 120<b<980):continue
                count+=s<0.1
                dx,dy=math.sin(math.radians(a)), -math.cos(math.radians(a))
                line=(u,b,u-14*dx,b-14*dy)
                pen.line(line,BG,9)
                pen.line(line,RED if s<0.1 else GOLD if key.startswith('tunnel') else MINT,6)
            for (x,y),offset in lights:
                phase=(t-offset)%90
                pen.ellipse((x-14,y-14,x+14,y+14),'#44ff72' if phase<36 else GOLD if phase<39 else RED,BG,4)
            pen.rectangle((0,986,1920,1080),BG)
            for x,title,c in [(40,'Surface',MINT),(215,'E89 bypass',GOLD),(440,'Stopped',RED)]:
                label(pen,x,1000,title,25,c)
            label(pen,40,1042,credit,19)
            label(pen,1110,1011,f'Stopped in view   {count:02}       Simulation   {t:.1f} s',30)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg failed')


if __name__=='__main__':
    frames,data=json.loads((OUT/'visual.json').read_text())
    heat(data)
    movie(frames)
