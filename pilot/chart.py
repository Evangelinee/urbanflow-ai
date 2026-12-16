"""Summarise vehicle-weighted waiting time across the three simulation seeds."""
from PIL import Image, ImageFont, ImageDraw


def draw(results, path):
    im=Image.new('RGB',(1920,1080),'#09182a')
    d=ImageDraw.Draw(im)
    def text(x,y,msg,size,color='#edf5ff'):
        d.text((x,y),msg,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=color)
    text(94,63,'URBANFLOW AI    /    FUJAIRAH MALL     •     SUMO PILOT',29,'#63dfd2')
    text(90,130,'How long did simulated vehicles wait?',73)
    text(94,239,'Mean stopped time per trip in seconds   /   3 seeds   /   15 minutes of synthetic arrivals per run',32)
    for i,name in enumerate(dict.fromkeys(r[2] for r in results)):
        rows=[r for r in results if r[2]==name]
        count=sum(r[3] for r in rows)
        value=sum(r[3]*r[5] for r in rows)/count
        print(name,count,round(value,2))
        y=350+i*92
        color=['#66deef','#ffbf60','#b8a3ff'][i//2]
        label,side=name.split('_')
        text(95,y,label.title()+'  '+side,34,color)
        text(365,y,f'{count} trips',31)
        d.rectangle((600,y+5,1640,y+37),fill='#203449')
        if value:
            d.rectangle((600,y+5,600+value*52,y+37),fill=color)
        text(1680,y,f'{value:.1f} s',32)
    text(94,947,'Assumed signal timing and traffic volumes. Only straight-through movements are modelled.',29)
    text(94,1000,'Road geometry © OpenStreetMap contributors  ·  ODbL  ·  openstreetmap.org/copyright',24,'#a9bfd6')
    im.save(path)
