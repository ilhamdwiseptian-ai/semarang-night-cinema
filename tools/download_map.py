#!/usr/bin/env python3
"""Download OSM in small tiles with retries to avoid Overpass 504 timeouts."""
import json,pathlib,time,urllib.parse,urllib.request,random
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'data'/'raw';RAW.mkdir(parents=True,exist_ok=True)
S,W,N,E=-7.0350,110.3850,-6.9550,110.4400
MLAT=(S+N)/2;MLON=(W+E)/2
TILES=[(S,W,MLAT,MLON),(S,MLON,MLAT,E),(MLAT,W,N,MLON),(MLAT,MLON,N,E)]
ENDPOINTS=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.nchc.org.tw/api/interpreter']
def query(layer,b):
 s,w,n,e=b;box=f'{s},{w},{n},{e}'
 if layer=='buildings':return f'[out:json][timeout:120];way["building"]({box});out body geom;'
 if layer=='roads':return f'[out:json][timeout:120];(way["highway"]({box});way["railway"]({box});way["waterway"]({box}););out body geom;'
 return f'[out:json][timeout:120];(node["natural"]({box});way["natural"]({box});node["landuse"]({box});way["landuse"]({box});node["leisure"]({box});way["leisure"]({box}););out center body geom;'
def fetch(layer,b,tile):
 q=query(layer,b);last=None
 for attempt in range(4):
  for endpoint in ENDPOINTS:
   try:
    req=urllib.request.Request(endpoint,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'SemarangNightCinema/0.3'})
    with urllib.request.urlopen(req,timeout=160) as response:return json.load(response).get('elements',[])
   except Exception as exc:
    last=exc;print(f'{layer} tile {tile+1} attempt {attempt+1}: {exc}',flush=True)
  time.sleep(3*(attempt+1)+random.random())
 raise RuntimeError(f'Could not download {layer} tile {tile+1}: {last}')
for layer in ('buildings','roads','places'):
 all_items={}
 for i,bbox in enumerate(TILES):
  items=fetch(layer,bbox,i)
  for item in items:all_items[item.get('id',json.dumps(item,sort_keys=True))]=item
  print(f'{layer}: tile {i+1}/4 downloaded ({len(items)} elements)',flush=True)
 (RAW/f'{layer}.json').write_text(json.dumps({'elements':list(all_items.values())}),encoding='utf-8')
 print(f'{layer}: {len(all_items)} unique elements saved',flush=True)
print('OSM download complete. © OpenStreetMap contributors, ODbL.')
