import bpy,sys,math,json,numpy as np,time
from mathutils import Vector
sys.path.insert(0,__import__('os').path.dirname(__file__))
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
LED=mat('led',emit=(1,.66,.36),es=float(a.get('led',24))); LED2=mat('led2',emit=(1,.62,.32),es=14);BLK=mat('blk',(.012,.012,.013),.35); MET=mat('met',(.75,.73,.7),.22,1); BRASS=mat('brass',(.78,.53,.24),.25,1)
def link(o,m,bev=0):
    o.data.materials.clear();o.data.materials.append(m)
    if bev:x=o.modifiers.new('b','BEVEL');x.width=bev;x.segments=3
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,scale=True);return link(o,m,bev)
def cyl(x,y,z,r,h,m,rot=(0,0,0),bev=.001,v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),rotation=rot,vertices=v);o=bpy.context.object;link(o,m,bev)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def lathe(x,y,z,prof,m,n=96): # profilo (raggio, profondita) asse -y
    me=bpy.data.meshes.new('l');V=[];F=[]
    for r,d in prof:
        for i in range(n):t=2*math.pi*i/n;V.append((x+r*math.cos(t),y+d,z+r*math.sin(t)))
    for j in range(len(prof)-1):
        for i in range(n):k=(i+1)%n;F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new('l',me);L.objects.link(o);o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
def area(loc,size,power,col,rot,sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;L.objects.link(o);return o
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);L.objects.link(co);S.camera=co;co.rotation_euler=(math.pi/2,0,0)
cam.sensor_width=36;cam.lens=36*3/1.4;cam.dof.use_dof=True;cam.dof.aperture_fstop=3.2
def view(zc,camz,Hm,asp):
    co.location=(0,-3,camz);S.render.resolution_x=W;S.render.resolution_y=round(W*asp)
    cam.shift_y=(zc-camz)/1.4 ; cam.sensor_fit='HORIZONTAL'
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.02,.012,.008,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.5
warm=(1,.74,.5)
def niche(z0,z1,back=.3):
    box(-.9,.9,back,back+.02,z0-.02,z1+.02,WX,0)
    box(-.72,.72,.03,.045,z1-.022,z1-.002,WX,.001)       # labbro che nasconde la striscia
    box(-.68,.68,.05,.058,z1-.012,z1-.004,LED,0)          # LED alto
    box(-.68,.68,back-.016,back-.010,z0+.001,z0+.005,LED2,0);box(-.69,.69,back-.034,back-.030,z0,z0+.014,WX,.001)
if SC=='shelf':
    # vano .40 + bordo .09
    zt,zb=.40,0
    box(-.9,.9,0,.3,zt,zt+.1,WX);box(-.9,.9,0,.3,zb-.09,zb,WX,.003);niche(zb,zt)
    for s in(-1,1):box(min(s*.69,s*.8),max(s*.69,s*.8),-.004,.3,-.3,.6,WZ)
    asp=.47/1.4; view(-.09+.235,.2,0,asp); cam.dof.focus_distance=3.1
    area((0,-2.2,1.9),1.6,45,warm,(math.radians(50),0,0))
else:
    ARM=float(a.get('arm',-1)); FR=a.get('dance')
    box(-.9,.9,0,.3,1.165,1.3,WX);box(-.9,.9,0,.3,.735,.785,WX,.003);niche(.785,1.165)
    for s in(-1,1):box(min(s*.69,s*.8),max(s*.69,s*.8),-.004,.3,-.1,1.4,WZ)
    # parete e specchio
    box(-.9,.9,.10,.12,-.1,.75,WX,0)
    fx0,fx1,fz0,fz1=-.43,.43,.075,.70
    mir=mat('mir',(.80,.74,.68),.012,1);box(fx0,fx1,.055,.06,fz0,fz1,mir,0)
    f=.014
    for b in((fx0-f,fx1+f,fz1,fz1+f),(fx0-f,fx1+f,fz0-f,fz0),(fx0-f,fx0,fz0,fz1),(fx1,fx1+f,fz0,fz1)):box(b[0],b[1],.03,.075,b[2],b[3],BRASS,.0015)
    for b in((fx0,fx1,fz1+.006,fz1+.011),(fx0,fx1,fz0-.011,fz0-.006),(fx0-.011,fx0-.006,fz0,fz1),(fx1+.006,fx1+.011,fz0,fz1)):box(b[0],b[1],.082,.088,b[2],b[3],LED,0)
    # piano
    box(-.95,.95,-.45,.12,-.055,0,WX,.004)
    # casse a tromba
    grille=mat('cone',(.045,.04,.037),.6)
    for s in(-1,1):
        x=s*.565;box(x-.118,x+.118,-.17,.05,.006,.60,WZ,.004);yf=-.17
        cab=bpy.context.object;bf=box(x-.104,x+.104,yf-.002,yf+.004,.02,.586,mat('baf',(.03,.022,.018),.55),0)
        for zc,rr in((.165,.1),(.43,.087)):
            ct=cyl(x,yf,zc,rr,.16,BLK,(math.pi/2,0,0),bev=0);ct.hide_render=True
            for q in(cab,bf):
                bm=q.modifiers.new('k','BOOLEAN');bm.object=ct;bm.operation='DIFFERENCE';bm.solver='EXACT'
        lathe(x,yf-.004,.165,[(.100,0),(.098,-.006),(.092,-.006),(.088,.0),(.080,-.004),(.074,.004),(.03,.035),(.028,.022),(.016,.014),(0,.012)],grille)
        lathe(x,yf-.005,.165,[(.101,.002),(.101,-.004),(.095,-.006),(.093,-.003)],MET)
        lathe(x,yf-.004,.43,[(.088,0),(.086,-.008),(.078,-.006),(.05,.02),(.028,.045),(.018,.06),(0,.062)],WZ)
        lathe(x,yf-.005,.43,[(.03,.045),(.026,.04),(.02,.05),(0,.046)],BRASS)
        cyl(x,yf-.004,.30,.006,.006,BRASS,(math.pi/2,0,0))
    # giradischi
    tx,ty=-.165,-.20
    box(tx-.235,tx+.235,ty-.18,ty+.18,.02,.075,WX,.006);box(tx-.229,tx+.229,ty-.174,ty+.174,.0745,.079,BLK,.001)
    for i in(-1,1):
        for j in(-1,1):cyl(tx+i*.2,ty+j*.145,.01,.022,.02,MET)
    px,py=tx-.05,ty;cyl(px,py,.088,.153,.016,MET,bev=.002,v=160);cyl(px,py,.0975,.150,.003,BLK,bev=.0005,v=160)
    vin=mat('vin',(.006,.006,.007),.22,Anisotropic=.9,Specular_IOR_Level=.7);N=vin.node_tree.nodes;K=vin.node_tree.links
    tc=N.new('ShaderNodeTexCoord');le=N.new('ShaderNodeVectorMath');le.operation='LENGTH';K.new(tc.outputs['Object'],le.inputs[0])
    wv=N.new('ShaderNodeMath');wv.operation='MULTIPLY';wv.inputs[1].default_value=2600;K.new(le.outputs['Value'],wv.inputs[0]);sn=N.new('ShaderNodeMath');sn.operation='SINE';K.new(wv.outputs[0],sn.inputs[0])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.0006;K.new(sn.outputs[0],bp.inputs['Height']);K.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
    tg=N.new('ShaderNodeTangent');tg.direction_type='RADIAL';tg.axis='Z';K.new(tg.outputs[0],N['Principled BSDF'].inputs['Tangent'])
    ZV=.1008;cyl(px,py,.0999,.1505,.0018,vin,bev=.0004,v=192)
    cyl(px,py,ZV+.0003,.0505,.0006,mat('lab',(.55,.5,.42),.6),bev=0);cyl(px,py,.106,.0035,.014,MET)
    # braccio: perno a destra in fondo
    ax,ay=tx+.168,ty+.095;cyl(ax,ay,.092,.030,.028,BLK);cyl(ax,ay,.118,.014,.04,MET)
    D=Vector((px-ax,py-ay)).length;AL=.232
    R=.168 if ARM<0 else .146-(.146-.060)*ARM
    th=math.acos((AL*AL+D*D-R*R)/(2*AL*D));ang=math.atan2(py-ay,px-ax)+th
    dv=Vector((math.cos(ang),math.sin(ang)));zA=.134;zT=.112 if ARM>=0 else .122
    def rod(p,q,r,m):
        p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(p+q)/2,vertices=32);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();link(o,m)
        for f_ in o.data.polygons:f_.use_smooth=True
        return o
    tip=(ax+dv.x*AL,ay+dv.y*AL,zT);rod((ax-dv.x*.055,ay-dv.y*.055,zA+.003),tip,.0042,MET);rod((ax-dv.x*.07,ay-dv.y*.07,zA+.004),(ax-dv.x*.04,ay-dv.y*.04,zA+.003),.0145,MET)
    h=box(-.019,.019,-.009,.009,-.006,.006,BLK,.002);h.location=tip;h.rotation_euler=(0,0,ang);
    if ARM>=0:rod((tip[0],tip[1],zT-.004),(tip[0],tip[1],ZV),.0015,MET)
    for i in(0,1):cyl(tx-.205+i*.026,ty-.155,.082,.009,.006,MET)
    # ampli a valvole
    bx,by=.262,-.16;box(bx-.15,bx+.15,by-.12,by+.12,.012,.082,mat('amp',(.035,.032,.03),.3,.9),.004);box(bx-.15,bx+.15,by-.126,by-.12,.012,.082,mat('fp',(.62,.45,.24),.3,1),.002)
    for i in(-1,1):cyl(bx+i*.112,by-.136,.046,.018,.022,BLK,(math.pi/2,0,0))
    vu=mat('vu',(.9,.7,.4),.4,emit=(1,.66,.28),es=2.2)
    for i in(-1,1):box(bx+i*.037-.031,bx+i*.037+.031,by-.129,by-.126,.026,.068,vu,.001);rod((bx+i*.037,by-.1305,.03),(bx+i*.037+.012*i,by-.1305,.06),.0007,BLK)
    gl=mat('gl',(1,1,1),.0,Transmission_Weight=1,IOR=1.2);fil=mat('fil',emit=(1,.33,.06),es=40)
    for i in range(4):
        x=bx-.105+i*.05;cyl(x,by-.04,.092,.017,.02,BLK);g=cyl(x,by-.04,.137,.016,.07,gl,bev=.008);cyl(x,by-.04,.13,.0045,.036,fil);cyl(x,by-.04,.168,.009,.004,MET)
    box(bx+.088,bx+.142,by-.02,by+.09,.082,.16,BLK,.005);box(bx-.13,bx+.07,by+.02,by+.09,.082,.14,BLK,.005)
    # ---- sala alle spalle della camera, vista solo nello specchio
    FZ=-1.98
    fl=mat('floor',(.05,.03,.022),.16,coat=.4);box(-6,6,-13,-3.3,FZ-.05,FZ,fl,0)
    wall=mat('wall',(.07,.028,.022),.8);box(-6,6,-13.1,-13,FZ,2.5,wall,0)
    for i in range(-9,10):box(i*.42-.03,i*.42+.03,-13,-12.94,FZ,1.5,WZ,0)
    for i,cx in enumerate((-2.5,-1.6,-.95,-.2,.45,1.2,1.75,2.6)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=(cx*1.15,-11.4+.9*(i%2),-.80+.13*(i%3)));link(bpy.context.object,mat('glo',emit=(1,.55,.22),es=16))
    for q in(-3.4,-1.7,0,1.7,3.4):
        u=area((q,-12.6,FZ+.05),.25,11,(1,.40,.18),(math.radians(170),0,0),.15);u.visible_glossy=False;u.visible_camera=False;u.data.energy=5
    def spot(loc,tgt,p,col,ang_=45,bl=.6,r=.12):
        l=bpy.data.lights.new('s','SPOT');l.energy=p;l.color=col;l.spot_size=math.radians(ang_);l.spot_blend=bl;l.shadow_soft_size=r;o=bpy.data.objects.new('s',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();L.objects.link(o)
    spot((-2.6,-11.5,2.1),(.2,-7.5,FZ+.5),2000,(1,.42,.2),32,.5);spot((2.4,-11.8,2.2),(-.3,-7.3,FZ+.5),1900,(1,.64,.36),32,.5);spot((0,-12.2,2.3),(0,-7,FZ),1700,(.95,.28,.34),34,.5);spot((1.8,-5,1.7),(-.5,-8,FZ+.9),6,(1,.72,.52),60)
    spot((-.6,-9,2.3),(-.6,-8.2,FZ),220,(1,.6,.35),50)
    from people import dancer
    hz=float(a.get('haze',.011))
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-8.4,.2));o=bpy.context.object;o.scale=(8,8.4,4.2);vm=bpy.data.materials.new('v');vm.use_nodes=True;n=vm.node_tree.nodes;n.clear();oo=n.new('ShaderNodeOutputMaterial');vs=n.new('ShaderNodeVolumePrincipled');vs.inputs['Density'].default_value=hz;vs.inputs['Anisotropy'].default_value=.45;vm.node_tree.links.new(vs.outputs[0],oo.inputs['Volume']);o.data.materials.append(vm)
    sk=mat('sk',(.42,.22,.14),.5);ha=mat('ha',(.02,.012,.01),.45);sh=mat('sh',(.02,.02,.02),.3)
    DN=[(-1.0,-6.7,.3,1,1,.0,1.68,(.25,.03,.03)),(-.28,-7.9,-.5,0,0,.3,1.80,(.05,.055,.07)),(.42,-6.9,2.6,2,1,.55,1.70,(.30,.22,.14)),(1.12,-7.5,-.9,1,0,.75,1.82,(.22,.17,.12)),(-1.75,-9.0,.8,0,1,.4,1.69,(.04,.05,.04)),(.15,-9.9,.2,2,0,.1,1.78,(.03,.03,.035)),(1.9,-9.6,-.4,0,1,.9,1.66,(.3,.1,.06)),(-.9,-10.2,0,3,0,.6,1.8,(.06,.03,.03))]
    live=[]
    def pose(t):
        global live
        for o in live:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
        live=[]
        for i,(x,y,r,st,fe,ph,H,cl) in enumerate(DN):
            cm=bpy.data.materials.get(f'c{i}') or mat(f'c{i}',cl,.6,Sheen_Weight=.3)
            for nme,v,fc in dancer((t+ph)%1,st,fe,H):
                me=bpy.data.meshes.new('d');me.from_pydata(v.tolist(),[],fc.tolist());me.update()
                for p in me.polygons:p.use_smooth=True
                o=bpy.data.objects.new('d',me);o.location=(x*1.08,y-1.25,FZ);o.rotation_euler=(0,0,r);me.materials.append({'skin':sk,'cloth':cm,'hair':ha,'shoe':sh}[nme]);L.objects.link(o);live.append(o)
    pose(0)
    asp=400/390; view(-.232+1.4*asp/2,.95,0,asp); cam.dof.focus_distance=2.85
    area((-.9,-2.0,2.3),.9,42,warm,(math.radians(42),0,math.radians(-22)));area((-.05,-.75,1.9),.2,9,(1,.75,.5),(math.radians(18),0,0))
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SPP;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transparent_max_bounces=8;c.volume_bounces=0;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False;c.use_adaptive_sampling=True
S.render.threads_mode='AUTO';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(a.get('exp',0.3));S.render.image_settings.file_format='PNG'
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view as w
    q=w(S,co,Vector(p));return [round(q.x,5),round(1-q.y,5)]
bpy.context.view_layer.update()
if SC=='hero':
    r=.0505;G={'label':[proj((px+i*r,py+j*r,ZV+.0006)) for i,j in((-1,1),(1,1),(1,-1),(-1,-1))],'mirror':[proj((fx0,.055,fz1)),proj((fx1,.055,fz0))],'nicheFloor':[proj((-.69,.12,.785)),proj((.69,.12,.785+.315))],'tt':[proj((tx-.26,ty+.2,.2)),proj((tx+.26,ty-.2,0))]}
else: G={'floor':[proj((-.69,.12,0)),proj((.69,.12,.315))],'edge':[proj((-.69,0,0)),proj((.69,0,-.09))]}
json.dump(G,open(OUT+'.json','w'));print(G)
def border(x0,y0,x1,y1):
    R=S.render;R.use_border=True;R.use_crop_to_border=True;R.border_min_x=x0;R.border_max_x=x1;R.border_min_y=1-y1;R.border_max_y=1-y0
t0=time.time()
if SC=='hero' and FR:
    i0,i1,n=map(int,FR.split(','));m=G['mirror'];border(m[0][0],m[0][1],m[1][0],m[1][1])
    for i in range(i0,i1):pose(i/n);S.render.filepath=f'{OUT}_{i:03d}.png';bpy.ops.render.render(write_still=True)
else:
    if 'crop' in a:border(*map(float,a['crop'].split(',')))
    S.render.filepath=OUT+'.png';bpy.ops.render.render(write_still=True)
print('TIME',round(time.time()-t0,1))
