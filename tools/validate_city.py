#!/usr/bin/env python3
import json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];RAW=ROOT/'data'/'raw';OUT=ROOT/'public'/'city';errors=[]
for name in ('buildings','roads','places'):
 p=RAW/(name+'.json')
 if not p.exists():errors.append('File mentah tidak ditemukan: '+str(p))
 else:
  try:
   if not isinstance(json.loads(p.read_text()).get('elements'),list):errors.append(name+'.json tidak memiliki array elements')
  except Exception as e:errors.append('JSON rusak '+name+': '+str(e))
try:
 city=json.loads((OUT/'city.json').read_text());report=json.loads((OUT/'report.json').read_text())
 for k in ('buildings','roads','places'):
  if not isinstance(city.get(k),list):errors.append('city.json '+k+' harus array')
 if not city.get('buildings'):errors.append('Tidak ada bangunan valid')
 if report.get('buildings')!=len(city.get('buildings',[])):errors.append('Jumlah bangunan tidak cocok')
except Exception as e:errors.append('Hasil build belum tersedia atau rusak: '+str(e))
if errors:print('\\n'.join('[ERROR] '+e for e in errors));sys.exit(1)
print('[OK] Data kota lolos validasi dasar.')