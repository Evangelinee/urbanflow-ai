"""Label native Cycles frames without resampling. Preserve credit in PNG metadata too."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,PngImagePlugin

SHOTS={1:'City_Overview',76:'Neighbourhood',150:'Street_Closeup'}
CREDIT='© OpenStreetMap contributors  ·  ODbL 1.0     /     Terrain © Mapzen · SRTM'

def export(folder):
    folder=Path(folder)
    report=[]
    for frame,name in SHOTS.items():
        with Image.open(folder/f'{frame:04}.png') as im:
            assert im.size==(1920,1080)
            label=ImageDraw.Draw(im)
            font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
            label.text((28,1036),CREDIT,fill='#e5e9ef',font=font,stroke_width=1,stroke_fill='#111929')
            meta=PngImagePlugin.PngInfo()
            meta.add_text('Copyright',CREDIT)
            meta.add_text('Source','https://www.openstreetmap.org/copyright | https://github.com/tilezen/joerd/blob/master/docs/attribution.md')
            im.save(folder/(name+'.png'),pnginfo=meta)
        metric=folder/f'{frame:04}.json'
        if metric.exists():
            report.append(dict(view=name,**json.loads(metric.read_text())))
    (folder/'metrics.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    import sys
    export(sys.argv[1])
