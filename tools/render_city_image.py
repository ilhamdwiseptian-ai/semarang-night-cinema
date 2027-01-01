#!/usr/bin/env python3
import json,pathlib
from PIL import Image,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'public/city/city.json').read_text())
S=2048; HALF=4200; SCALE=S/(HALF*2)
im=Image.new('RGB',(S,S),(5,9,18));d=ImageDraw.Draw(im)
def pt(p):return (int((p[0]+HALF)*SCALE),int((p[1]+HALF)*SCALE))
# Draw roads first, then building footprints.
for road in data.get('roads',[]):
 p=road.get('p',[])
 if len(p)>1:
  tags=road.get('tags',{});kind=tags.get('highway','')
  color=(35,43,57) if kind in ('primary','trunk','secondary') else (19,27,39)
  d.line([pt(v) for v in p],fill=color,width=3 if kind in ('primary','trunk') else 1)
for b in data.get('buildings',[]):
 p=b.get('p',[])
 if len(p)>=3:
  d.polygon([pt(v) for v in p],fill=(22,31,45),outline=(35,47,62))
out=ROOT/'public/city/city-preview.png';im.save(out,optimize=True)
print('Created',out,'from',len(data.get('buildings',[])),'buildings')
