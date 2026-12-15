"""Shared meshes, modelled in metres then scaled with the rest of the scene."""
import math, bpy
from math import sin,cos,pi

def prototype(kind,materials):
    verts,faces,slots=[],[],[]
    def add(m,*points):
        faces.append(list(range(len(verts),len(verts)+len(points))))
        verts.extend(points)
        slots.append(m)
    def trunk(m,r,h,z,dx=0,dy=0):
        for i in range(8):
            a,b=i*pi/4,(i+1)*pi/4
            add(m,(r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),
                (dx+r*cos(b)*.7,dy+r*sin(b)*.7,z+h),(dx+r*cos(a)*.7,dy+r*sin(a)*.7,z+h))
    if kind=='lamp':
        add('metal',(.95,-.21,7.81),(2,-.21,7.81),(2,.21,7.81),(.95,.21,7.81))
        trunk('metal',.095,7,0)
        trunk('bronze',.19,.8,0)
        trunk('metal',.08,.65,7,1.25)
        add('bulb',(.95,-.21,7.63),(.95,.21,7.63),(2,.21,7.63),(2,-.21,7.63))
        add('bulb',(.95,-.21,7.63),(2,-.21,7.63),(2,-.21,7.81),(.95,-.21,7.81))
        add('bulb',(.95,.21,7.63),(2,.21,7.63),(2,.21,7.81),(.95,.21,7.81))
    elif kind=='palm':
        trunk('bark',.24,6.4,0)
        for i in range(22):
            a=i*2.4
            def pt(t,w=0,dz=0):
                r=(3.5-i*.075)*t
                return r*cos(a)-w*sin(a),r*sin(a)+w*cos(a),6.35+t*(2.6+i*.065)-t*t*(4.35-i*.12)+dz
            for j in range(9):
                t=j/9
                w=.48*sin(pi*(t+.05))
                for side in (-1,1):
                    add('olive' if i%3 else 'leaf',pt(t),pt(t+.111),pt(t+.17,w*side,-w*.48),pt(t+.075,w*.94*side,-w*.48))
    else:
        trunk('bark',.26,4,0)
        for k in range(6):
            for i in range(9):
                def leaf(a,b):
                    t=a*2*pi/9
                    lat=b*pi/6-pi/2
                    r=(1 if k==5 else 1.55)*cos(lat)*(1+.13*sin(37*a+23*b))
                    return (r*cos(t)+cos(2.51*k)*(k!=5),r*sin(t)+sin(2.51*k)*(k!=5),4.5+1.65*sin(lat)+(k==5)*1.24)
                for j in range(6):
                    add('leaf' if (k+i)%4 else 'olive',leaf(i,j),leaf(i+1,j),leaf(i+1,j+1),leaf(i,j+1))
    mesh=bpy.data.meshes.new(kind)
    mesh.from_pydata(verts,[],faces)
    keys=sorted(set(slots))
    for m in keys:mesh.materials.append(materials[m])
    for poly,m in zip(mesh.polygons,slots):poly.material_index=keys.index(m)
    mesh.update()
    return mesh
