#!/usr/bin/env python3
import json,pathlib,time,urllib.parse,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1];RAW=ROOT/'data'/'raw';RAW.mkdir(parents=True,exist_ok=True)
BBOX='-7.0350,110.3850,-6.9550,110.4400'
queries={'buildings':f'[out:json][timeout:180];(way["building"]({BBOX});relation["building"]({BBOX}););out body geom;','roads':f'[out:json][timeout:180];(way["highway"]({BBOX});way["railway"]({BBOX});way["waterway"]({BBOX}););out body geom;','places':f'[out:json][timeout:180];(node["natural"]({BBOX});way["natural"]({BBOX});node["landuse"]({BBOX});way["landuse"]({BBOX});node["leisure"]({BBOX});way["leisure"]({BBOX}););out center body geom;'}
endpoints=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
for name,q in queries.items():
 data=None
 for endpoint in endpoints:
  try:
   req=urllib.request.Request(endpoint,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'SemarangNightCinema/0.2'})
   with urllib.request.urlopen(req,timeout=220) as response:data=json.load(response)
   break
  except Exception as exc:print(name,'endpoint gagal:',exc);time.sleep(2)
 if data is None:raise SystemExit('Gagal mengunduh '+name)
 (RAW/(name+'.json')).write_text(json.dumps(data),encoding='utf-8');print(name,len(data.get('elements',[])),'elemen')
print('Selesai. © OpenStreetMap contributors, ODbL.')