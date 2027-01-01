#!/usr/bin/env python3
import json,math,pathlib,zlib
ROOT=pathlib.Path(__file__).resolve().parents[1];RAW=ROOT/'data'/'raw';OUT=ROOT/'public'/'city';OUT.mkdir(parents=True,exist_ok=True)
LAT0,LON0=-6.9842,110.4090;KX,KZ=111320*math.cos(math.radians(LAT0)),110574
def stable(n):return zlib.crc32(str(n).encode())/2**32
def elements(name):
 p=RAW/(name+'.json');return json.loads(p.read_text(encoding='utf-8')).get('elements',[]) if p.exists() else []
def coords(geom):return [[round((p['lon']-LON0)*KX,2),round(-(p['lat']-LAT0)*KZ,2)] for p in geom if 'lon'in p and 'lat'in p]
buildings=[];real=0
for item in elements('buildings'):
 pts=coords(item.get('geometry')or[])
 if len(pts)<4:continue
 if pts[0]==pts[-1]:pts=pts[:-1]
 tags=item.get('tags',{});height=None
 try:
  raw=tags.get('height','').replace('m','').strip()
  if raw:height=float(raw)
 except ValueError:pass
 levels=tags.get('building:levels','')
 if height is None and str(levels).replace('.','',1).isdigit() and float(levels)>0:height=float(levels)*3.5+.6
 if height is not None:real+=1
 else:height=3.2+stable(item.get('id',len(buildings)))*5
 buildings.append({'id':item.get('id'),'p':pts,'t':round(max(3,min(height,180)),1)})
roads=[]
for item in elements('roads'):
 pts=coords(item.get('geometry')or[])
 if len(pts)>1:roads.append({'id':item.get('id'),'p':pts,'tags':item.get('tags',{})})
places=[]
for item in elements('places'):
 tags=item.get('tags',{});center=item.get('center',{});lat=item.get('lat',center.get('lat'));lon=item.get('lon',center.get('lon'))
 if lat is not None and lon is not None:places.append({'id':item.get('id'),'p':coords([{'lat':lat,'lon':lon}])[0],'name':tags.get('name',''),'tags':tags})
city={'origin':{'lat':LAT0,'lon':LON0},'buildings':buildings,'roads':roads,'places':places}
(OUT/'city.json').write_text(json.dumps(city),encoding='utf-8');report={'buildings':len(buildings),'buildings_with_real_height_or_levels':real,'roads_and_rail_segments':len(roads),'places':len(places),'origin':city['origin']}
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))