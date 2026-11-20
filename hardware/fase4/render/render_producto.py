"""Renders de comunicacion; geometria nominal, no archivos de fabricacion."""
import sys,math
from pathlib import Path
import bpy
from mathutils import Vector
from cad.blender import load
HERE=Path(__file__).resolve().parent
shot=sys.argv[1] if len(sys.argv)>1 else 'cerrado'
final='--final' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
model=load(HERE/(shot+'.glb'))
scene.render.resolution_x=1600 if final else 1100
scene.render.resolution_y=1100 if final else 760
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=16 if final else 8
scene.cycles.use_denoising=True
scene.render.compositor_device='CPU'
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.8,.84,.9,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
center=model.center.copy()
# Use a more overhead view for seeing into the case.
direction=Vector((1,-1.45,1.45 if shot=='abierto' else 1.05)).normalized()
if shot in ('pcb_propuesta','clip_propuesta'): direction=Vector((.6,-1.25,1.8)).normalized()
if shot=='capas': direction=Vector((1,-1.7,1.45)).normalized()
aim=bpy.data.objects.new('aim',None); aim.location=center
scene.collection.objects.link(aim)
cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
cam.data.type='ORTHO'; cam.data.ortho_scale=max(model.size.x*1.65,model.size.y*1.4,model.size.z*1.7)
if shot=='capas': cam.data.ortho_scale *= 1.3
cam.location=center+direction*.35
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
scene.collection.objects.link(cam); scene.camera=cam
for name,d,power,size in [('key',(1,-1,2),12,.2),('fill',(-2,-1,1),6,.25),('rim',(0,2,2),10,.15)]:
    lamp=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'))
    lamp.location=center+Vector(d).normalized()*.24
    lamp.data.energy=power*(.24**2); lamp.data.shape='DISK'; lamp.data.size=size
    lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
    scene.collection.objects.link(lamp)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0065))
floor=bpy.context.object
mat=bpy.data.materials.new('Fondo'); mat.diffuse_color=(.83,.86,.9,1); floor.data.materials.append(mat)
# Typography is illustrative branding, placed on the lid for the closed view only.
if shot=='cerrado':
    bpy.ops.object.text_add(location=(-.018,-.004,.0221))
    t=bpy.context.object; t.name='SIDAM_marca'; t.data.body='SIDAM'; t.data.size=.008; t.data.extrude=.00003
    tm=bpy.data.materials.new('Marca_amarilla'); tm.diffuse_color=(1,.72,.015,1); t.data.materials.append(tm)
if shot=='pcb_propuesta':
    def label(body,pos,size,rotation=0):
        bpy.ops.object.text_add(location=pos)
        t=bpy.context.object; t.data.body=body; t.data.size=size; t.rotation_euler.z=rotation
        m=bpy.data.materials.get('Serigrafia') or bpy.data.materials.new('Serigrafia')
        m.diffuse_color=(.95,.97,1,1); t.data.materials.append(m)
    label('SIDAM - PROPUESTA',(-.018,.013,.00163),.0014)
    for k,name in enumerate(('VCC','GND','SCL','SDA','XDA','XCL','AD0','INT')):
        label(name,((14+(k-3.5)*2.54)*.001,-.0047,.00323),.00075,math.pi/2)
scene.render.filepath=str(HERE/(shot+('_final' if final else '_borrador')+'.png'))
print('RENDER',shot,'CPU',scene.cycles.samples,flush=True)
bpy.ops.render.render(write_still=True)
