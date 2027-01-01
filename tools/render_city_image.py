#!/usr/bin/env python3
import json,pathlib,math,zlib
from PIL import Image,ImageDraw,ImageFilter
ROOT=pathlib.Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'public/city/city.json').read_text())
W,H=2560,1440
im=Image.new('RGB',(W,H),(4,8,17));d=ImageDraw.Draw(im)
SX,SY=.205,.102;CX,CY=W/2,H/2+90
def project(x,z,h=0):
 return (int(CX+(x-z)*SX),int(CY+(x+z)*SY-h*.68))
def line(points,fill,width=1):
 if len(points)>1:d.line(points,fill=fill,width=width,joint='curve')
# Road network, projected onto the city plane.
for road in data.get('roads',[]):
 p=road.get('p',[])
 if len(p)<2:continue
 tags=road.get('tags',{});kind=tags.get('highway','')
 if kind in ('motorway','trunk','primary','secondary'):color=(43,56,76);width=5
 elif tags.get('railway'):color=(85,76,63);width=3
 else:color=(17,28,43);width=2
 line([project(x,z) for x,z in p],color,width)
# Buildings are sorted back-to-front and extruded into roof + two side faces.
items=[]
for b in data.get('buildings',[]):
 p=b.get('p',[])
 if len(p)<3:continue
 mx=sum(v[0] for v in p)/len(p);mz=sum(v[1] for v in p)/len(p)
 if abs(mx)>3400 or abs(mz)>3400:continue
 items.append((mx+mz,b,mx,mz))
items.sort(key=lambda q:q[0])
for _,b,mx,mz in items:
 p=b['p'];height=max(3,min(float(b.get('t',5)),150))
 base=[project(x,z,0) for x,z in p]
 roof=[project(x,z,height) for x,z in p]
 seed=zlib.crc32(str(b.get('id','')).encode())
 k=seed%22
 top=(27+k,39+k,58+k);side1=(12+k//2,22+k//2,37+k//2);side2=(17+k//2,29+k//2,45+k//2)
 # Select two visible polygon edges for vertical walls.
 d.polygon([base[0],base[1],roof[1],roof[0]],fill=side1)
 d.polygon([base[1],base[2],roof[2],roof[1]],fill=side2)
 d.polygon(roof,fill=top,outline=(48,65,87))
# Landmarks from named OSM place records, with simple map labels.
for place in data.get('places',[]):
 name=(place.get('name') or '').strip()
 if not name:continue
 low=name.lower()
 if not any(k in low for k in ('tugu muda','lawang sewu','kota lama','simpang lima','stasiun tawang','stasiun poncol')):continue
 x,z=place['p'];px,py=project(x,z,35)
 d.ellipse((px-7,py-7,px+7,py+7),fill=(255,184,100),outline=(255,238,202),width=2)
 d.line((px,py-10,px,py-42),fill=(255,184,100),width=2)
 d.rounded_rectangle((px+10,py-65,px+330,py-27),radius=8,fill=(7,14,27),outline=(126,105,79),width=1)
 d.text((px+22,py-57),name[:28].upper(),fill=(242,222,190))
# Atmospheric glows and vignette.
glow=Image.new('RGBA',(W,H),(0,0,0,0));gd=ImageDraw.Draw(glow)
for x,y,r in [(W*.52,H*.47,260),(W*.30,H*.55,170),(W*.73,H*.43,190)]:
 gd.ellipse((x-r,y-r,x+r,y+r),fill=(30,72,125,25))
im=Image.alpha_composite(im.convert('RGBA'),glow.filter(ImageFilter.GaussianBlur(75))).convert('RGB')
v=Image.new('L',(W,H),0);vd=ImageDraw.Draw(v);vd.ellipse((-W*.2,-H*.3,W*1.2,H*1.3),fill=180);v=v.filter(ImageFilter.GaussianBlur(180))
shade=Image.new('RGB',(W,H),(1,3,9));im=Image.composite(im,shade,v)
out=ROOT/'public/city/city-preview.png';im.save(out,optimize=True)
print('Created pseudo-3D isometric city:',len(items),'buildings')
