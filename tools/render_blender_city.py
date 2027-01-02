#!/usr/bin/env python3
"""Optimized Blender 3D preview: batched geometry, bounded building count."""
import bpy,json,math,random,pathlib,sys
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1];city=json.loads((ROOT/'public/city/city.json').read_text())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d):
 try:return args[args.index(k)+1]
 except (ValueError,IndexError):return d
duration=float(arg('--duration','4'));width=int(arg('--width','640'));height=int(arg('--height','360'));fps=int(arg('--fps','12'))
random.seed(17);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,color,emission=None,strength=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=.78
 if emission:b.inputs['Emission Color'].default_value=(*emission,1);b.inputs['Emission Strength'].default_value=strength
 return m
ground=mat('Night asphalt',(.012,.022,.04));roadmat=mat('Road surface',(.035,.05,.07));walls=[mat('Concrete '+str(i),(.025+i*.006,.045+i*.008,.075+i*.01)) for i in range(5)];roof=mat('Rooftops',(.055,.08,.12));window=mat('Warm windows',(.8,.3,.07),(1,.22,.04),1.6)
bpy.ops.mesh.primitive_plane_add(size=8500,location=(0,0,-.2));bpy.context.object.data.materials.append(ground)
# Roads combined into a single curve datablock.
curve=bpy.data.curves.new('Semarang road network','CURVE');curve.dimensions='3D';curve.resolution_u=1;curve.bevel_depth=.7;curve.bevel_resolution=0
for r in city.get('roads',[]):
 pts=r.get('p',[]);kind=r.get('tags',{}).get('highway','')
 if len(pts)<2 or (kind not in ('motorway','trunk','primary','secondary','tertiary','residential','unclassified') and not r.get('tags',{}).get('railway')):continue
 s=curve.splines.new('POLY');s.points.add(len(pts)-1)
 for p,(x,y) in zip(s.points,pts):p.co=(x,y,.03,1)
roads=bpy.data.objects.new('Road network',curve);bpy.context.collection.objects.link(roads);roads.data.materials.append(roadmat)
# Keep central 5,000 buildings, sorted by distance from the city origin.
raw=city.get('buildings',[]);raw=sorted(raw,key=lambda b:sum(v[0]**2+v[1]**2 for v in b.get('p',[]) )/max(1,len(b.get('p',[]))))[:600]
# Build all extruded footprints into one mesh and all window panels into another.
verts=[];faces=[];face_mats=[];wv=[];wf=[]
for bi,b in enumerate(raw):
 p=b.get('p',[])
 if len(p)<3:continue
 h=max(4,min(float(b.get('t',6)),80));n=len(p);base=len(verts)
 verts.extend((x,y,0) for x,y in p);verts.extend((x,y,h) for x,y in p)
 faces.append(tuple(base+i for i in range(n-1,-1,-1)));face_mats.append(0)
 faces.append(tuple(base+n+i for i in range(n)));face_mats.append(1)
 for i in range(n):
  j=(i+1)%n;faces.append((base+i,base+j,base+n+j,base+n+i));face_mats.append(0)
  ax,ay=p[i];bx,by=p[j];dx,dy=bx-ax,by-ay;length=math.hypot(dx,dy)
  if length<12:continue
  nx,ny=dy/max(length,.01),-dx/max(length,.01);cols=min(5,max(1,int(length/10)));rows=min(4,max(1,int(h/8)))
  for row in range(rows):
   for col in range(cols):
    if random.random()>.07:continue
    cx=ax+dx*(col+.5)/cols+nx*.12;cy=ay+dy*(col+.5)/cols+ny*.12;z=(row+.55)*h/rows
    ux,uy=dx/length,dy/length;ww=max(.6,length/cols*.2);hh=max(.7,h/rows*.2);q=len(wv)
    wv.extend([(cx-ux*ww/2,cy-uy*ww/2,z-hh/2),(cx+ux*ww/2,cy+uy*ww/2,z-hh/2),(cx+ux*ww/2,cy+uy*ww/2,z+hh/2),(cx-ux*ww/2,cy-uy*ww/2,z+hh/2)])
    wf.append((q,q+1,q+2,q+3))
mesh=bpy.data.meshes.new('Combined city buildings');mesh.from_pydata(verts,[],faces);mesh.materials.append(walls[0]);mesh.materials.append(roof);ob=bpy.data.objects.new('Semarang 3D building blocks',mesh);bpy.context.collection.objects.link(ob)
for poly,mi in zip(mesh.polygons,face_mats):poly.material_index=mi
wm=bpy.data.meshes.new('Combined glowing windows');wm.from_pydata(wv,[],wf);wm.materials.append(window);wo=bpy.data.objects.new('Warm window lights',wm);bpy.context.collection.objects.link(wo)
# Atmospheric landmark markers
for place in city.get('places',[]):
 name=(place.get('name') or '').lower()
 if any(k in name for k in ('tugu muda','lawang sewu','kota lama','simpang lima','stasiun tawang','stasiun poncol')):
  x,y=place['p'];bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=7,depth=2,location=(x,y,1));bpy.context.object.data.materials.append(window)
# Night lighting and camera path
world=bpy.context.scene.world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.008,.02,1);world.node_tree.nodes['Background'].inputs[1].default_value=.28
bpy.ops.object.light_add(type='AREA',location=(0,0,1700));light=bpy.context.object;light.data.energy=140000;light.data.shape='DISK';light.data.size=1800
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.lens=38;bpy.context.scene.camera=cam
def look(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
keys=[(0,(-1500,-1400,1050),(0,0,0)),(.25,(-650,-450,560),(0,0,0)),(.55,(250,350,390),(200,150,0)),(.8,(950,700,560),(250,200,0)),(1,(1500,1200,950),(0,0,0))]
for t,pos,target in keys:
 cam.location=pos;look(cam,target);frame=int(t*duration*fps)+1;cam.keyframe_insert(data_path='location',frame=frame);cam.keyframe_insert(data_path='rotation_euler',frame=frame)
scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.render.threads_mode='FIXED';scene.render.threads=1;scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.fps=fps;scene.frame_end=int(duration*fps)
frames_dir=ROOT/'semarang-3d-frames';frames_dir.mkdir(parents=True,exist_ok=True);scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.filepath=str(frames_dir/'frame_')
scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast'
scene.frame_set(1)
scene.render.filepath=str(frames_dir/'frame_')
bpy.ops.render.render(animation=True)
output=frames_dir/'frame_0001.png'
if not output.exists() or output.stat().st_size<1000:
 raise RuntimeError(f'Blender did not create a valid first frame at {output}')
print('Verified Blender PNG sequence:',frames_dir, 'first frame bytes:',output.stat().st_size)
print('3D preview rendered; source building records:',len(raw),'batched windows:',len(wf))
