#!/usr/bin/env python3
# Real geometry city fly-through rendered by Blender (not a 2D map zoom).
import bpy, json, math, random, pathlib, sys
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
city=json.loads((ROOT/'public/city/city.json').read_text())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(name,default):
 try:return args[args.index(name)+1]
 except (ValueError,IndexError):return default
duration=float(arg('--duration','8'));width=int(arg('--width','960'));height=int(arg('--height','540'));fps=int(arg('--fps','24'))
random.seed(17)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,camera_data if False else []):
 pass
def mat(name,color,metal=0,rough=.8,emission=None,strength=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if emission:
  bs.inputs['Emission Color'].default_value=(*emission,1);bs.inputs['Emission Strength'].default_value=strength
 return m
groundmat=mat('Midnight asphalt',(0.012,.02,.035),.18,.95)
roadmat=mat('Road graphite',(.035,.052,.075),.05,.9)
buildingmats=[mat('Building night '+str(i),(.018+i*.003,.035+i*.004,.06+i*.005),.12,.78) for i in range(5)]
roofmat=mat('Roof blue steel',(.045,.07,.11),.2,.75)
windowmat=mat('Warm window glow',(1,.36,.075),.05,.3,(1,.22,.035),2.2)
roadlight=mat('Road amber',(.8,.38,.09),0,.3,(1,.25,.045),1.8)
# Ground
bpy.ops.mesh.primitive_plane_add(size=9000,location=(0,0,-.18));bpy.context.object.name='Semarang ground';bpy.context.object.data.materials.append(groundmat)
# Roads as raised bevelled curves
for ri,r in enumerate(city.get('roads',[])):
 pts=r.get('p',[])
 if len(pts)<2:continue
 tags=r.get('tags',{});kind=tags.get('highway','')
 if kind not in ('motorway','trunk','primary','secondary','tertiary','residential','unclassified') and not tags.get('railway'):continue
 curve=bpy.data.curves.new('Road curve','CURVE');curve.dimensions='3D';curve.resolution_u=1;curve.bevel_depth=1.4 if kind in ('primary','trunk','motorway') else .65;curve.bevel_resolution=1
 spline=curve.splines.new('POLY');spline.points.add(len(pts)-1)
 for point,(x,y) in zip(spline.points,pts):point.co=(x,y,.015,1)
 ob=bpy.data.objects.new('Road '+str(ri),curve);bpy.context.collection.objects.link(ob);ob.data.materials.append(roadmat)
# Extruded building volumes with lit windows on visible walls.
buildings=city.get('buildings',[])
for bi,b in enumerate(buildings):
 poly=b.get('p',[])
 if len(poly)<3:continue
 h=max(4,min(float(b.get('t',6)),100));n=len(poly)
 verts=[(x,y,0) for x,y in poly]+[(x,y,h) for x,y in poly]
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
 for i in range(n):j=(i+1)%n;faces.append((i,j,n+j,n+i))
 mesh=bpy.data.meshes.new('Building mesh');mesh.from_pydata(verts,[],faces);mesh.materials.append(buildingmats[bi%len(buildingmats)]);mesh.materials.append(roofmat)
 ob=bpy.data.objects.new('Building volume '+str(bi),mesh);bpy.context.collection.objects.link(ob);ob.data.polygons[1].material_index=1
 # Sparse emissive window panels on each facade, keeping object count moderate.
 for i in range(n):
  a=Vector((poly[i][0],poly[i][1],0));bb=Vector((poly[(i+1)%n][0],poly[(i+1)%n][1],0));edge=bb-a;length=edge.length
  if length<8:continue
  normal=Vector((edge.y,-edge.x,0)).normalized()
  rows=min(5,max(1,int(h/5)));cols=min(7,max(1,int(length/5)))
  for row in range(rows):
   for col in range(cols):
    if random.random()>.23:continue
    center=a+edge*((col+.5)/cols)+Vector((0,0,(row+.55)*h/rows))+normal*.08
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    win=bpy.context.object;win.name='Warm window';win.dimensions=(max(.35,length/cols*.22),.12,max(.4,h/rows*.25));win.rotation_euler[2]=math.atan2(edge.y,edge.x);win.data.materials.append(windowmat)
# Landmark markers and simple architectural silhouettes at mapped named places
landmarks=[]
for place in city.get('places',[]):
 name=(place.get('name') or '').strip();low=name.lower()
 if not name or not any(k in low for k in ('tugu muda','lawang sewu','kota lama','simpang lima','stasiun tawang','stasiun poncol')):continue
 x,y=place['p'];landmarks.append((name,x,y))
 # lit beacon pin and plinth to make the actual mapped landmark easy to locate
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=5,depth=1,location=(x,y,.5));bpy.context.object.data.materials.append(roadlight)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=3,location=(x,y,14));bpy.context.object.data.materials.append(windowmat)
# Lighting
world=bpy.context.scene.world;world.color=(.006,.009,.02)
world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.008,.02,1);world.node_tree.nodes['Background'].inputs[1].default_value=.22
bpy.ops.object.light_add(type='AREA',location=(0,0,1800));key=bpy.context.object;key.data.energy=180000;key.data.shape='DISK';key.data.size=1800;key.rotation_euler=(0,0,0)
# Camera, true perspective, smooth fly-through above and between building blocks
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.lens=42;bpy.context.scene.camera=cam
def look_at(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
# choose mapped path across central city extent
keys=[(0,(-1800,-1800,1250),(0,0,0)),(.22,(-850,-500,620),(0,0,0)),(.48,(350,550,470),(450,250,0)),(.72,(1250,800,700),(450,250,0)),(1,(1900,1500,1250),(0,0,0))]
for t,pos,target in keys:
 frame=int(t*duration*fps)+1;cam.location=pos;look_at(cam,target);cam.keyframe_insert(data_path='location',frame=frame);cam.keyframe_insert(data_path='rotation_euler',frame=frame)
if cam.animation_data and cam.animation_data.action:
 for fc in cam.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='BEZIER'
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.eevee.taa_render_samples=16
scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100;scene.render.fps=fps;scene.frame_end=int(duration*fps)
scene.render.image_settings.file_format='FFMPEG';scene.render.ffmpeg.format='MPEG4';scene.render.ffmpeg.codec='H264';scene.render.ffmpeg.constant_rate_factor='MEDIUM';scene.render.ffmpeg.ffmpeg_preset='GOOD';scene.render.filepath=str(ROOT/'semarang-3d-preview.mp4')
scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.camera.data.dof.use_dof=False
scene.render.film_transparent=False
bpy.ops.render.render(animation=True)
print('Rendered actual Blender 3D fly-through:',len(buildings),'building meshes and',len(landmarks),'landmark markers')
