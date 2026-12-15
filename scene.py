"""Executed only by Blender's bundled Python."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

directory = Path(sys.argv[sys.argv.index('--')+1])
data = json.loads((directory/'scene.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = data['samples']
import time, resource
sys.path.insert(0,str(Path(__file__).resolve().parent))
from props import prototype
scene.cycles.max_bounces=2
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.042
scene.cycles.adaptive_min_samples=min(8,data['samples'])
scene.cycles.sample_clamp_indirect=.85
scene.cycles.sample_clamp_direct=4
scene.cycles.use_fast_gi=True
scene.cycles.ao_bounces=1
scene.render.resolution_x,scene.render.resolution_y=data['size']
scene.render.resolution_percentage=100
scene.render.use_motion_blur=False
scene.render.filter_size=1.12
scene.render.fps=30
scene.frame_end=150
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.world=bpy.data.worlds.new('Twilight')
scene.world.color=(.085,.134,.24)
scene.world.light_settings.distance=.055
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.unit_settings.scale_length=100
scene.world.cycles.sampling_method='NONE'
scene.world.use_nodes=True
world=scene.world.node_tree
tex=world.nodes.new("ShaderNodeTexCoord")
sep=world.nodes.new("ShaderNodeSeparateXYZ")
world.links.new(tex.outputs["Normal"],sep.inputs[0])
ramp=world.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color=(.135,.188,.29,1)
ramp.color_ramp.elements[1].color=(.006,.015,.058,1)
ramp.color_ramp.elements[1].position=.41
world.links.new(sep.outputs["Z"],ramp.inputs[0])
world.links.new(ramp.outputs[0],world.nodes["Background"].inputs[0])
palette={
'plinth':'091428','water':'135068','ground':'61594f','surf':'b6ad8c',
'stone0':'ddcbb6','stone1':'b9b5ad','stone2':'e6d9bf','roads':'343946',
'cream':'eddfc9','metal':'adb2b3','bronze':'52443a','glass':'1e3547',
'blueglass':'3a6275','lit':'ffd098','honey':'ff974b','ochre':'edb547',
'walk':'938575','paint':'fff5df','leaf':'21483d','olive':'597042',
'bark':'583928','bulb':'ffba62','backdrop':'071329','ridge':'293956',
'gold':'d69848','concrete':'94877b','awning':'244458'}
# Bake a scalar falloff in site metres instead of sampling hundreds of tiny sources.
import numpy as np
power=np.zeros((2560,2200),np.float32)
dy,dx=np.mgrid[-60:61,-60:61]
kernel=(1+(dx*dx+dy*dy)/210)**-1.7
for kind,x,y,scale,a in data['props']:
    if kind!='lamp':continue
    i,j=round((x+550+2*math.cos(a))*2),round((y+640+2*math.sin(a))*2)
    x0,y0,x1,y1=max(0,i-60),max(0,j-60),min(2200,i+61),min(2560,j+61)
    power[y0:y1,x0:x1]+=kernel[y0-j+60:y1-j+60,x0-i+60:x1-i+60]
texture=bpy.data.images.new('Street pools',2200,2560,float_buffer=True)
texture.colorspace_settings.name='Non-Color'
rgba=np.ones((2560,2200,4),np.float32)
rgba[:,:,:3]=power[:,:,None]
texture.pixels.foreach_set(rgba.ravel())
texture.update()
del rgba,power

materials={}
for key,hexcode in palette.items():
    rgb=tuple((v/255)**2.2 for v in bytes.fromhex(hexcode))
    mat=bpy.data.materials.new(key)
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get('Principled BSDF')
    inp=shader.inputs
    inp['Base Color'].default_value=(*rgb,1)
    inp['Roughness'].default_value={'water':.19,'glass':.18,'blueglass':.24,'metal':.38,'gold':.26}.get(key,.65)
    if key in ('glass','blueglass','water','gold','metal'):
        inp['Metallic'].default_value=.7 if key!='water' else .32
    if key in ('lit','honey','bulb','gold'):
        inp['Emission Color'].default_value=(*rgb,1)
        inp['Emission Strength'].default_value={'lit':2.2,'honey':2.9,'bulb':22,'gold':.65}[key]
        mat.cycles.emission_sampling='NONE'
    if key in ('water','ground','walk','roads','ridge'):
        noise=tree.nodes.new('ShaderNodeTexNoise')
        coord=tree.nodes.new('ShaderNodeTexCoord')
        tree.links.new(coord.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value={'water':15,'roads':420,'walk':120,'ground':3,'ridge':2}[key]
        noise.inputs['Detail'].default_value=3
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.28
        bump.inputs['Distance'].default_value={'water':.012,'roads':.00009,'walk':.0003}.get(key,.016)
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],inp['Normal'])
    if key in ('roads','walk','paint','ochre','ground'):
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=texture
        coord=tree.nodes.new('ShaderNodeTexCoord')
        transform=tree.nodes.new('ShaderNodeVectorMath')
        transform.operation='MULTIPLY_ADD'
        transform.inputs[1].default_value=(1/11,1/12.8,0)
        transform.inputs[2].default_value=(.5,.5,0)
        tree.links.new(coord.outputs['Object'],transform.inputs[0])
        tree.links.new(transform.outputs[0],tex.inputs[0])
        inp['Emission Color'].default_value=(.205,.086,.026,1)
        tree.links.new(tex.outputs[0],inp['Emission Strength'])
        mat.cycles.emission_sampling='NONE'
    if key=='backdrop':
        inp['Specular IOR Level'].default_value=0
        inp['Emission Color'].default_value=(.009,.021,.049,1)
        inp['Emission Strength'].default_value=.75
        mat.cycles.emission_sampling='NONE'
    if key in ('lit','honey','bulb','gold'):
        rays=tree.nodes.new('ShaderNodeLightPath')
        mask=tree.nodes.new('ShaderNodeMath')
        mask.operation='MULTIPLY'
        mask.inputs[1].default_value=inp['Emission Strength'].default_value
        tree.links.new(rays.outputs['Is Camera Ray'],mask.inputs[0])
        tree.links.new(mask.outputs[0],inp['Emission Strength'])
    if key=='water':
        inp['Emission Color'].default_value=(.007,.055,.079,1)
        # Long, broken dusk highlights. Surface normals modulate a reflected sky band.
        reflection=tree.nodes.new('ShaderNodeVectorMath')
        reflection.operation='REFLECT'
        incoming=tree.nodes.new('ShaderNodeNewGeometry')
        tree.links.new(incoming.outputs['Incoming'],reflection.inputs[0])
        tree.links.new(bump.outputs[0],reflection.inputs[1])
        axis=tree.nodes.new('ShaderNodeSeparateXYZ')
        tree.links.new(reflection.outputs[0],axis.inputs[0])
        band=tree.nodes.new('ShaderNodeMapRange')
        band.inputs[1].default_value=-.62
        band.inputs[2].default_value=.12
        tree.links.new(axis.outputs['Y'],band.inputs[0])
        dusk=tree.nodes.new('ShaderNodeValToRGB')
        ramp=dusk.color_ramp
        ramp.elements[0].color=(.013,.049,.094,1)
        ramp.elements[1].color=(.009,.042,.086,1)
        ramp.elements.new(.32).color=(.028,.17,.27,1)
        ramp.elements.new(.43).color=(.28,.33,.37,1)
        ramp.elements.new(.48).color=(.93,.57,.30,1)
        ramp.elements.new(.53).color=(.16,.30,.35,1)
        ramp.elements.new(.64).color=(.028,.15,.21,1)
        tree.links.new(band.outputs[0],dusk.inputs[0])
        tree.links.new(dusk.outputs[0],inp['Emission Color'])
        inp['Emission Strength'].default_value=.52

        mat.cycles.emission_sampling='NONE'
    materials[key]=mat

def link(name,block):
    obj=bpy.data.objects.new(name,block)
    scene.collection.objects.link(obj)
    return obj

for name,(verts,faces) in data.pop('layers').items():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x*.01,y*.01,z*.01) for x,y,z in verts],[],faces)
    mesh.update()
    if name=='ridge':
        for face in mesh.polygons:face.use_smooth=True
    mesh.materials.append(materials[name])
    link(name,mesh)
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.66))
bpy.context.object.data.materials.append(materials['backdrop'])
shared={k:prototype(k,materials) for k in ('tree','palm','lamp')}
for kind,x,y,scale,a in data['props']:
    obj=link(kind,shared[kind])
    obj.scale=(scale*.01,)*3
    obj.location=(x*.01,y*.01,.0027)
    obj.rotation_euler.z=a
sun=link('Sunset',bpy.data.lights.new('Key','SUN'))
sun.data.energy=2.45
sun.data.angle=.14
sun.data.color=(1,.71,.43)
sun.rotation_euler=(.74,-.98,-.7)
cam=link('Dolly',bpy.data.cameras.new('Lens'))
scene.camera=cam
cam.data.dof.use_dof=False
cam.data.clip_start=.0006
cam.data.clip_end=350
cam.data.type='PERSP'
# Camera and aim in site metres. Each segment eases in and out at its anchors.
shots=[(1,(1860,-760,1150),(-15,0,5),35),
       (76,(105,-97,112),(-162,50,13),48),
       (150,(-166,-48,3.4),(-181,53,19),32)]
for f in range(1,151):
    a,b=shots[:2] if f<=76 else shots[1:]
    t=(f-a[0])/(b[0]-a[0])
    t=t*t*(3-2*t)
    cam.location=Vector(a[1]).lerp(Vector(b[1]),t)*.01
    aim=Vector(a[2]).lerp(Vector(b[2]),t)*.01
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=a[3]*(1-t)+b[3]*t
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
def metrics():
    tri={m:sum(len(p.vertices)-2 for p in m.polygons) for m in bpy.data.meshes}
    return dict(objects=len(scene.objects),meshes=len(tri),
                vertices=sum(len(m.vertices) for m in tri),triangles=sum(tri.values()),
                instanced_triangles=sum(tri[m]*m.users for m in tri))

stats=metrics()
installed=False
for f in sorted(json.loads((directory/'pending.json').read_text())):
    camera_frame=1+round((f-1)*149/59) if data.get("fps")==12 else f
    if camera_frame>=110 and not installed:
        from closeup import install
        install(scene,materials,shared)
        installed=True
        stats=metrics()
    scene.frame_set(camera_frame)
    tmp=directory/'working.png'
    scene.render.filepath=str(tmp)
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    tmp.replace(directory/f'{f:04}.png')
    stats.update(frame=f,seconds=round(time.monotonic()-start,2),peak_rss_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
    (directory/f'{f:04}.json').write_text(json.dumps(stats))
