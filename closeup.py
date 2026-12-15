"""Extra botanical and surface LOD used during the final approach."""
from math import pi,cos,sin
import bpy,random


def foliage(kind,materials):
    rng=random.Random(13)
    verts,faces,indices=[],[],[]
    def add(m,*points):
        faces.append(list(range(len(verts),len(verts)+len(points))))
        verts.extend(points)
        indices.append(m)
    def stem(x,y,z,r,z2,r2,m=0):
        for i in range(10):
            a,b=i*pi/5,(i+1)*pi/5
            add(m,(x+r*cos(a),y+r*sin(a),z),(x+r*cos(b),y+r*sin(b),z),
                (x+r2*cos(b),y+r2*sin(b),z2),(x+r2*cos(a),y+r2*sin(a),z2))
    for j in range(42 if kind=='palm' else 26):
        r=.214-.0014*j+.00085*max(0,j-29)**2
        stem(0,0,j*.152,r,j*.152+.152,r+.022)
    if kind=='palm':
        for i in range(31):
            a=i*2.4
            def pt(t,w=0,dz=0):
                radius=(3.65-i*.069)*t
                return radius*cos(a)-w*sin(a),radius*sin(a)+w*cos(a),6.35+t*(2.5+i*.051)-t*t*(4.7-i*.113)+dz
            for j in range(27):
                t=j/27
                w=.49*sin(pi*(t+.024))**.62
                add(1,pt(t,-.022),pt(t,.022),pt(t+.039,.018),pt(t+.039,-.018))
                for side in (-1,1):
                    reach=w*rng.uniform(.76,1.13)
                    add(rng.choice([1,1,2,3]),pt(t),pt(t+.034),pt(t+.13,reach*side,-reach*.77),pt(t+.076,.62*reach*side,-reach*.23))
        for j in range(14):
            a=j*2.4
            stem(.2*cos(a),.2*sin(a),6.1,.08,6.4,.135)
    else:
        for k in range(130):
            a=rng.uniform(0,6.28)
            r=2*rng.random()**.5
            x,y,z=r*cos(a),r*sin(a),4.3+rng.uniform(-1,1)*(2.5-r*.6)
            for j in range(16):
                t=2.4*j
                q=rng.uniform(-1,1)
                u,v=x+.6*cos(t),y+.6*sin(t)
                add(rng.choice([1,1,2,3]),(x,y,z),(u-.21*sin(t),v+.21*cos(t),z+q*.53),
                    (u+.24*cos(t),v+.24*sin(t),z+q*.7-.13),(u+.21*sin(t),v-.21*cos(t),z+q*.53))
    mesh=bpy.data.meshes.new('Close '+kind)
    mesh.from_pydata(verts,[],faces)
    for key in ['bark','leaf','olive','sage']:mesh.materials.append(materials[key])
    for p,m in zip(mesh.polygons,indices):p.material_index=m
    mesh.update()
    return mesh


def install(scene,materials,shared):
    sage=materials['olive'].copy()
    sage.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.18,.26,.076,1)
    materials['sage']=sage
    for kind in ('palm','tree'):
        instances=[obj for obj in scene.objects if obj.data==shared[kind]
                   and abs(obj.location.x+1.66)<.72 and -.8<obj.location.y<1.32]
        detailed=foliage(kind,materials)
        for obj in instances:obj.data=detailed
    # Use the world normal for the horizon only on primary rays.
    world=scene.world.node_tree
    nodes=world.nodes
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.64,.37,.24,1)
    ramp.color_ramp.elements[1].position=.41
    ramp.color_ramp.elements[1].color=(.008,.025,.084,1)
    ramp.color_ramp.elements.new(.13).color=(.11,.19,.32,1)
    absolute=nodes.new('ShaderNodeMath')
    absolute.operation='ABSOLUTE'
    world.links.new(nodes.get('Separate XYZ').outputs[2],absolute.inputs[0])
    world.links.new(absolute.outputs[0],ramp.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB')
    world.links.new(nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
    target=nodes['Background'].inputs[0]
    world.links.new(target.links[0].from_socket,mix.inputs[1])
    world.links.new(ramp.outputs[0],mix.inputs[2])
    world.links.new(mix.outputs[0],target)
    for key in ('roads','walk','lit','honey','bark'):
        tree=materials[key].node_tree
        nodes=tree.nodes
        coord=nodes.new('ShaderNodeTexCoord')
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value={'roads':640,'walk':210,'bark':16}.get(key,85)
        tree.links.new(coord.outputs['Object'],noise.inputs[0])
        inp=nodes['Principled BSDF'].inputs
        port=inp['Emission Color' if key in ('lit','honey') else 'Base Color']
        tone=nodes.new('ShaderNodeValToRGB')
        tone.color_ramp.elements[0].position=.26
        tone.color_ramp.elements[0].color=tuple(c*.18 for c in port.default_value[:3])+(1,)
        tone.color_ramp.elements[1].position=.72
        tone.color_ramp.elements[1].color=tuple(c*1.32 for c in port.default_value[:3])+(1,)
        tree.links.new(noise.outputs['Fac'],tone.inputs[0])
        tree.links.new(tone.outputs[0],port)
