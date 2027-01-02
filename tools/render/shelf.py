import bpy,sys,math,json,numpy as np,time
from mathutils import Vector
a=dict(x.split('=') for x in sys.argv[1:]); SC=a.get('scene','hero'); SPP=int(a.get('spp',48)); W=int(a.get('w',585)); OUT=a['out']
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=bpy.data.collections; L=S.collection
def mat(n,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=1,coat=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
    if emit:I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    for q,v in k.items():I[q.replace('_',' ')].default_value=v
    return m
def walnut(n,axis):
    m=mat(n,rough=.38,coat=.25);N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord');
    def nz(sc,det,dist,loc=0):
        mp=N.new('ShaderNodeMapping');s=[sc]*3;s[axis]=sc*.055;mp.inputs['Scale'].default_value=s;mp.inputs['Location'].default_value=(loc,loc*.7,loc*1.3)
        t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1;t.inputs['Detail'].default_value=det;t.inputs['Distortion'].default_value=dist;t.inputs['Roughness'].default_value=.62
        K.new(tc.outputs['Object'],mp.inputs[0]);K.new(mp.outputs[0],t.inputs[0]);return t
    A=nz(13,6,1.6);B=nz(210,3,.3,3);D=nz(2.2,2,.5,9)
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.3;e[0].color=(.030,.012,.006,1);e[1].position=.72;e[1].color=(.205,.108,.058,1)
    for p,c in((.43,(.085,.035,.016,1)),(.5,(.108,.054,.029,1)),(.55,(.098,.041,.019,1)),(.63,(.155,.08,.042,1))):x=e.new(p);x.color=c
    K.new(A.outputs[0],r.inputs[0])
    r2=N.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=.36;r2.color_ramp.elements[0].color=(.45,.42,.4,1);r2.color_ramp.elements[1].position=.52;K.new(B.outputs[0],r2.inputs[0])
    r3=N.new('ShaderNodeValToRGB');r3.color_ramp.elements[0].position=.3;r3.color_ramp.elements[0].color=(.65,.62,.6,1);r3.color_ramp.elements[1].position=.7;r3.color_ramp.elements[1].color=(1.25,1.18,1.1,1);K.new(D.outputs[0],r3.inputs[0])
    def mul(p,q):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;K.new(p,x.inputs[6]);K.new(q,x.inputs[7]);return x.outputs[2]
    K.new(mul(mul(r.outputs[0],r2.outputs[0]),r3.outputs[0]),b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.002;K.new(B.outputs[0],bp.inputs['Height']);K.new(bp.outputs[0],b.inputs['Normal']);return m
WX,WZ=walnut('wx',0),walnut('wz',2)
LED=mat('led',emit=(1,.73,.46),es=float(a.get('led',24))); LED2=mat('led2',emit=(1,.62,.32),es=14);BLK=mat('blk',(.012,.012,.013),.35); MET=mat('met',(.75,.73,.7),.22,1); BRASS=mat('brass',(.78,.53,.24),.25,1)
def link(o,m,bev=0):
    o.data.materials.clear();o.data.materials.append(m)
    if bev:x=o.modifiers.new('b','BEVEL');x.width=bev;x.segments=3
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,scale=True);return link(o,m,bev)
# scaffale a 9 box visto di fronte: piano frontale esatto in px su 350x391, cosi le copertine HTML combaciano
k=.00334;DEP=.34;X=lambda p:(p-175)*k;Z=lambda p:(195.5-p)*k
back=walnut('bk',0)
for x in(0,113.33,226.67,340):box(X(x),X(x+10),0,DEP,Z(391),Z(0),WZ,.0012)
for c in range(3):
    x0,x1=X(10+113.333*c),X(113.333*(c+1))
    box(x0,x1,0,DEP,Z(10),Z(0),WX,.0012)
    for r in range(3):
        y=10+127*r;box(x0,x1,0.001,DEP,Z(y+127),Z(y+103),WX,.0012)
        box(x0+.004,x1-.004,DEP-.075,DEP-.066,Z(y)-.007,Z(y)-.001,LED,0)     # LED
        box(x0,x1,DEP-.088,DEP-.082,Z(y)-.016,Z(y),WX,.0006)                 # listello che lo nasconde
box(X(0),X(350),DEP,DEP+.01,Z(391),Z(0),back,0)
def area(loc,size,power,col,rot,sy):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size;l.shape='RECTANGLE';l.size_y=sy;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;L.objects.link(o)
area((-1.2,-1.8,1.5),1.2,float(a.get('key',22)),(1,.95,.88),(math.radians(58),0,math.radians(-34)),1.6)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.02,.024,1)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);L.objects.link(co);S.camera=co;co.location=(0,-4,0);co.rotation_euler=(math.pi/2,0,0)
cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=24*4/(391*k)
S.render.resolution_x=W;S.render.resolution_y=round(W*391/350)
S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(a.get('exp',.5))
S.render.filepath=OUT;bpy.ops.render.render(write_still=True)
