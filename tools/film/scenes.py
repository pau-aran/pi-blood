"""The 3D shots, for Blender's Python module.

    python scenes.py stairs|study|crypt WIDTH SAMPLES FRAMES [DIR]

FRAMES counts at 24 a second, as 0:120:2 or 20,110. With DIR, frames that exist are skipped.
"""
import bpy, sys, math, time, random, numpy as np
from mathutils import Vector
name, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/')
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context
def srgb(h): 
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4) for x in v)+(1,)
def mat(h,r=.5,metal=0,emit=0,sss=0,coat=0,bump=0,scale=60):
    m=bpy.data.materials.new(h); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']
    c=srgb(h); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.08,.02,.01)
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if bump:
        t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; k=n.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump
        k.inputs['Distance'].default_value=.02; n.links.new(t.outputs[0],k.inputs['Height']); n.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def img_mat(arr,r=.9,rep=1,bump=0):
    h,w,_=arr.shape; im=bpy.data.images.new('t',w,h); a=np.ones((h,w,4),np.float32); a[...,:3]=arr[::-1]; im.pixels.foreach_set(a.ravel()); im.update()
    m=mat('ffffff',r,bump=bump,scale=400); n=m.node_tree; t=n.nodes.new('ShaderNodeTexImage'); t.image=im
    co=n.nodes.new('ShaderNodeTexCoord'); mp=n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(rep,rep,rep) if not isinstance(rep,tuple) else rep
    n.links.new(co.outputs['UV'],mp.inputs[0]); n.links.new(mp.outputs[0],t.inputs[0]); n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color']); return m
import bmesh
def _ob(me,m,loc=(0,0,0)):
    o=bpy.data.objects.new('o',me); S.collection.objects.link(o); o.location=loc; me.materials.append(m); return o
_cache={}
def _unit(kind):
    if kind not in _cache:
        b=bmesh.new()
        if kind=='ball': bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=16,radius=1)
        me=bpy.data.meshes.new(kind); b.to_mesh(me); b.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; _cache[kind]=me
    return _cache[kind].copy()
def box(x,y,z,sx,sy,sz,m,bev=.008):
    v=[(a*sx/2,b*sy/2,c*sz/2) for a in (-1,1) for b in (-1,1) for c in (-1,1)]; me=bpy.data.meshes.new('b')
    me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.uv_layers.new(); o=_ob(me,m,(x,y,z))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(sx,sy,sz)*.4); b.segments=3
    return o
def ball(x,y,z,r,m,s=(1,1,1)): o=_ob(_unit('ball'),m,(x,y,z)); o.scale=tuple(r*k for k in s); return o
def tube(a,b,r,m,r2=None,n=28):
    a,b=Vector(a),Vector(b); d=b-a; r2=r if r2 is None else r2; L=d.length; q=[2*math.pi*i/n for i in range(n)]
    me=bpy.data.meshes.new('t'); me.from_pydata([(r*math.cos(t),r*math.sin(t),0) for t in q]+[(r2*math.cos(t),r2*math.sin(t),L) for t in q],[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))])
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    o=_ob(me,m,a); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def ring(x,y,z,R,r,m,rot=(0,math.pi/2,0)):
    bpy.ops.mesh.primitive_torus_add(location=(x,y,z),rotation=rot,major_radius=R,minor_radius=r,major_segments=48); o=C.object; o.data.materials.append(m); return o
def area(loc,to,sx,sy,p,h='ffd9a8'):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=srgb(h)[:3]; o=bpy.data.objects.new('a',l); S.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def cam(loc,to,lens,fst=0,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; S.camera=o
    if fst: c.dof.use_dof=True; c.dof.aperture_fstop=fst; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
def text(s,loc,size,m,ex=.03,rot=(math.pi/2,0,0),font='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',al='CENTER',bev=.004):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ex; c.bevel_depth=bev; c.align_x=al; c.font=bpy.data.fonts.load(font); o=bpy.data.objects.new('t',c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
from mathutils import noise as N, Matrix
T0=time.time()
def aged(a,b,r=.7,scale=3,bump=.5,coat=0,fine=45,metal=0,crk=.22):
    """Two-tone worn surface: stains, pits and fine grain in colour, roughness and relief."""
    m=mat(a,r,metal,coat=coat); n=m.node_tree; L=n.links; B=n.nodes['Principled BSDF']; co=n.nodes.new('ShaderNodeTexCoord'); geo=n.nodes.new('ShaderNodeNewGeometry')
    def noi(s,d=8,ro=.62): t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=d; t.inputs['Roughness'].default_value=ro; L.new(geo.outputs['Position'],t.inputs['Vector']); return t.outputs[0]
    big,mid,fi=noi(scale),noi(scale*5),noi(fine,4)
    v=n.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale*.9
    wv=n.nodes.new('ShaderNodeVectorMath'); wv.operation='ADD'; L.new(geo.outputs['Position'],wv.inputs[0]); nz=n.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale*2; L.new(geo.outputs['Position'],nz.inputs['Vector']); L.new(nz.outputs[1],wv.inputs[1]); L.new(wv.outputs[0],v.inputs['Vector'])
    ra=n.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.36; ra.color_ramp.elements[1].position=.62; ra.color_ramp.elements[0].color=srgb(b); ra.color_ramp.elements[1].color=srgb(a); L.new(big,ra.inputs[0]); L.new(ra.outputs[0],B.inputs['Base Color'])
    crack=n.nodes.new('ShaderNodeMapRange'); crack.inputs[1].default_value=0; crack.inputs[2].default_value=.007; L.new(v.outputs[0],crack.inputs[0])
    def ma(op,x,y): k=n.nodes.new('ShaderNodeMath'); k.operation=op; [L.new(q,k.inputs[i]) if not isinstance(q,(int,float)) else setattr(k.inputs[i],'default_value',q) for i,q in enumerate((x,y))]; return k.outputs[0]
    hh=ma('ADD',ma('ADD',ma('MULTIPLY',big,1.0),ma('MULTIPLY',mid,.5)),ma('ADD',ma('MULTIPLY',fi,.12),ma('MULTIPLY',crack.outputs[0],crk)))
    k=n.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.05; L.new(hh,k.inputs['Height']); L.new(k.outputs[0],B.inputs['Normal'])
    L.new(ma('ADD',r-.22,ma('MULTIPLY',mid,.44)),B.inputs['Roughness']); return m
def lathe(pts,x,y,z,m,s=1,seg=40):
    me=bpy.data.meshes.new('l'); vs=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),h) for r,h in pts for i in range(seg)]
    fs=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(pts)-1) for i in range(seg)]; me.from_pydata(vs,[],fs); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('l',me); S.collection.objects.link(o); o.location=(x,y,z); o.scale=(s,)*3; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; return o
def dup(o,x,y,z): c=o.copy(); S.collection.objects.link(c); c.location=(x,y,z); return c
wax,flame,iron=mat('e8d9b8',.45,sss=.5),mat('ffb45a',.5,emit=45),aged('2a2826','0c0b0b',.45,9,.3,metal=.8)
def candle(x,y,z,h=.2,r=.022,light=0):
    lathe([(0,0),(r*1.7,0),(r*1.5,.008),(r*1.08,.02),(r,.05),(r,h-.01),(r*1.06,h),(r*.7,h-.006),(0,h-.012)],x,y,z,wax,seg=20)
    for i in range(5): a=random.random()*6.28; q=random.uniform(.25,.8)*h; tube((x+r*math.cos(a),y+r*math.sin(a),z+h-.004),(x+r*1.02*math.cos(a),y+r*1.02*math.sin(a),z+h-q),r*.16,wax,r*.24); ball(x+r*1.02*math.cos(a),y+r*1.02*math.sin(a),z+h-q,r*.26,wax)
    tube((x,y,z+h-.012),(x+.002,y,z+h+.012),.0018,mat('0a0a0a',.9)); lathe([(0,0),(.007,.008),(.0095,.018),(.006,.036),(.002,.052),(0,.06)],x,y,z+h+.006,flame,seg=14).visible_shadow=False
    if light: l=bpy.data.lights.new('p','POINT'); l.energy=light; l.color=srgb('ff9a48')[:3]; l.shadow_soft_size=.012; o=bpy.data.objects.new('p',l); S.collection.objects.link(o); o.location=(x,y,z+h+.05)
def spot(loc,to,p,h,ang=60,rad=.01,blend=.3):
    l=bpy.data.lights.new('s','SPOT'); l.energy=p; l.color=srgb(h)[:3]; l.spot_size=math.radians(ang); l.spot_blend=blend; l.shadow_soft_size=rad; o=bpy.data.objects.new('s',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def vpi(x,y,z,h,yaw=0,arms='up',cape=True,col='9a0812'):
    """The Count: a small, soft pi with fangs, brows and a high-collared cape."""
    m=mat(col,.42,sss=.10,coat=.22,bump=.12,scale=70); ps=[]; al={'up':[((-.38,0,.80),(-.54,-.10,.98)),((.38,0,.82),(.54,-.10,1.0))],'down':[((-.38,0,.80),(-.50,-.06,.62)),((.38,0,.82),(.50,-.06,.64))]}[arms]
    segs=[((-.38,0,.79),(-.15,0,.835),.150),((-.15,0,.835),(.15,0,.835),.158),((.15,0,.835),(.40,0,.80),.150),((-.17,0,.76),(-.185,0,.42),.135),((-.185,0,.42),(-.21,0,.13),.125),((.17,0,.76),(.185,0,.42),.135),((.185,0,.42),(.21,0,.13),.125),((-.21,0,.10),(-.22,-.10,.085),.115),((.21,0,.10),(.22,-.10,.085),.115)]+[(a,b,.066) for a,b in al]
    for a,b,r in segs: ps+=[tube(a,b,r,m),ball(*a,r,m),ball(*b,r,m)]
    for a,b in al:
        for k in (-1,0,1): e=(b[0]+k*.045,b[1]-.03,b[2]+(.07 if arms=='up' else -.05)); ps+=[tube(b,e,.03,m),ball(*e,.03,m)]
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in ps]; C.view_layer.objects.active=ps[0]; bpy.ops.object.join(); o=C.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.011; r.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.iterations=16; s.factor=.6
    bk,wh=mat('070506',.06,coat=1),mat('f6efe0',.25,sss=.2); kids=[o]
    for q in (-1,1):
        kids+=[ball(q*.125,-.138,.865,.036,bk,(1,.55,1.2)),ball(q*.125+.012,-.160,.882,.0095,mat('ffffff',.2,emit=3))]; kids+=[tube((q*.175,-.146,.945),(q*.085,-.158,.918),.009,bk)]
        kids.append(tube((q*.035,-.160,.788),(q*.035,-.166,.748),.012,wh,.0015))
    kids.append(tube((-.062,-.158,.790),(.062,-.158,.790),.0085,bk))
    if cape:
        out,inn=aged('0d0b10','050406',.6,14,.25,fine=160),mat('7c0712',.35,coat=.2,bump=.15,scale=90); n,k=150,60; vs=[]
        for j in range(k):
            t=j/(k-1)
            for i in range(n):
                u=i/(n-1)*2-1; a=u*1.95; R=.30+.20*t**1.3; fold=.030*t**.6*math.sin(u*31+1.5*t)+.012*t*math.sin(u*67); zz=.80-t*.785; vs.append(((R*1.22+fold)*math.sin(a),(R*.62+fold)*math.cos(a)+.03,zz+.012*math.sin(u*31)*t))
        def sheet(vs,k):
            me=bpy.data.meshes.new('c'); me.from_pydata(vs,[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)]); me.materials.append(out); me.materials.append(inn); [setattr(p,'use_smooth',True) for p in me.polygons]
            c=bpy.data.objects.new('c',me); S.collection.objects.link(c); so=c.modifiers.new('s','SOLIDIFY'); so.thickness=.014; so.material_offset=1; so.offset=0; return c
        kids.append(sheet(vs,k)); vs=[]
        for j in range(24):
            t=j/23
            for i in range(n):
                u=i/(n-1)*2-1; a=u*1.9; R=.30+.13*t; vs.append((R*1.25*math.sin(a),R*.66*math.cos(a)+.03,.79+t*(.25+.09*abs(u)**3)))
        kids.append(sheet(vs,24)); kids.append(ball(0,-.165,.70,.026,mat('ffb02a',.2,1)))
    root=bpy.data.objects.new('v',None); S.collection.objects.link(root)
    for q in kids: q.parent=root
    root.location=(x,y,z); root.scale=(h,)*3; root.rotation_euler=(0,0,yaw); return root
def shade_card(Lp,target,H,t):
    """Off-camera cut-out between lamp and wall: the shadow the film is about."""
    me=mat('000000',1); parts=[]; Lp,target=Vector(Lp),Vector(target); c=Lp+(target-Lp)*t; s=H*t
    # The wall runs along X, so a cut-out parallel to it is projected without distortion.
    def P(x,z): return c+Vector((x*s,0,z*s))
    def limb(ch):
        for (x,z,r),(x2,z2,r2) in zip(ch,ch[1:]): parts.append(tube(P(x,z),P(x2,z2),r*s,me,r2*s)); parts.append(ball(*P(x2,z2),r2*s,me))
    for i in range(24): u=-.36+.72*i/23; parts.append(ball(*P(u,.30+.035*math.sin(i/23*math.pi)),.082*s,me))
    limb([(-.17,.30,.07),(-.18,0,.058),(-.21,-.5,.062)]); limb([(.17,.30,.07),(.18,0,.058),(.22,-.5,.062)])
    def hand(x,z,d,up):
        for a,l in ((-.62,.20),(-.28,.27),(.05,.29),(.36,.25),(.95,.15)):
            g=up+a*d; k=(x+math.cos(g)*l*.55,z+math.sin(g)*l*.55); g2=g-.55*d; limb([(x,z,.022),(k[0],k[1],.015),(k[0]+math.cos(g2)*l*.62,k[1]+math.sin(g2)*l*.62,.002)])
    i0=len(parts); limb([(.36,.31,.055),(.62,.36,.032),(.74,.60,.026)]); hand(.74,.60,1,1.0); i1=len(parts); limb([(-.36,.31,.055),(-.58,.20,.032),(-.52,-.04,.026)]); hand(-.52,-.04,-1,-1.5)
    for o in parts: o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
    return grp(parts[i0:i1],P(.36,.31)),grp(parts[i1:],P(-.36,.31)),grp(parts[:i0],P(0,0))
def grp(objs,piv):
    e=bpy.data.objects.new('g',None); S.collection.objects.link(e); e.location=piv; C.view_layer.update()
    for o in objs: o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-Vector(piv))
    return e
def web(o,u,v,R,n=6,rings=7):
    """A sagging cobweb between directions u and v from corner o."""
    m=mat('b9bcc4',.6); o,u,v=Vector(o),Vector(u),Vector(v); P=lambda i,k:o+(u*math.cos(i/n*math.pi/2)+v*math.sin(i/n*math.pi/2))*R*k*(1+.12*math.sin(i*2.3))
    for i in range(n+1): tube(o,P(i,1),.0012,m,n=6)
    for j in range(1,rings+1):
        for i in range(n):
            a,b=P(i,j/rings*.95),P(i+1,j/rings*.95); c=(a+b)/2+(o-(a+b)/2)*.10; tube(a,c,.0009,m,n=5); tube(c,b,.0009,m,n=5)
def chain(x,y,z0,z1,m,r=.035):
    z=z0;i=0
    while z>z1: q=ring(x,y,z,r,.009,m,(math.pi/2,0,math.pi/2*(i%2))); q.scale=(1,1.5,1); z-=r*2.35; i+=1
def bat(x,y,z,s):
    m=mat('050405',.8); w=[(0,.12),(.10,.05),(.22,.20),(.42,.24),(.60,.05),(.45,.02),(.40,-.10),(.28,-.02),(.20,-.13),(.10,-.04),(0,-.16)]; v=[(a*s,0,b*s) for a,b in w]+[(-a*s,0,b*s) for a,b in w[1:-1][::-1]]
    me=bpy.data.meshes.new('bat'); me.from_pydata(v,[],[tuple(range(len(v)))]); o=_ob(me,m,(x,y,z)); return o
stone=aged('8c8375','3a352f',.8,2.2,.8); dstone=aged('57514a','1c1a18',.6,2.6,.8); wd=aged('3c1d10','120805',.38,5,.16,.35,140); gold=aged('a87a2c','3c260c',.38,12,.3,metal=.9)
vol=0; expo=0
if name=='stairs':
    pl=aged('a39e8c','77735f',.85,.8,.6,crk=.04); box(1,.10,2.6,12,.2,5.4,pl,0); 
    for i in range(16):
        for j in range(9): o=box(-4.6+i*.62+(j%2)*.31,-2.5+j*.62-1.8,-.03+random.uniform(-.004,.004),.605,.605,.06,dstone if (i+j)%2 else stone,.012)
    X0,run,rise,n=-.35,.30,.185,15
    for i in range(n):
        x=X0+i*run; z=(i+1)*rise; box(x+run/2,-.62,z/2,run,1.24,z,dstone,0); box(x+run/2-.02,-.62,z,run+.05,1.30,.05,stone,.012); box(x+run/2-.015,-.62,z+.029,run+.03,.62,.012,aged('6e0e14','2a0507',.95,20,.3,fine=300),.004); box(x-.022,-.62,z-rise/2+.02,.012,.62,rise-.03,aged('6e0e14','2a0507',.95,20,.3,fine=300),.003); tube((x-.026,-.95,z-rise+.045),(x-.026,-.29,z-rise+.045),.008,gold)
    bal=[(0,0),(.045,0),(.045,.05),(.028,.065),(.036,.09),(.02,.12),(.026,.17),(.043,.26),(.040,.33),(.022,.45),(.017,.55),(.03,.57),(.03,.59),(.018,.61),(.024,.67),(.042,.69),(.042,.74),(0,.74)]
    b0=None
    for i in range(n*2): 
        x=X0+.08+i*run/2; z=(i//2+1)*rise+.02; b0=lathe(bal,x,-1.20,z,wd) if b0 is None else dup(b0,x,-1.20,z)
    a=Vector((X0,-1.20,rise+.80)); e=a+Vector((n*run,0,n*rise)); 
    for dz,r in ((0,.05),(-.045,.034)): tube(a+Vector((0,0,dz)),e+Vector((0,0,dz)),r,wd)
    box(X0-.12,-1.20,.55,.19,.19,1.1,wd,.02); box(X0-.12,-1.20,1.12,.25,.25,.05,wd,.012); box(X0-.12,-1.20,.09,.25,.25,.18,wd,.015); lathe([(0,0),(.05,0),(.04,.03),(.085,.08),(.10,.13),(.085,.18),(.04,.22),(.03,.25),(.012,.29),(0,.30)],X0-.12,-1.20,1.14,wd)
    for z in (.3,.75): box(X0-.12,-1.302,z,.11,.02,.32,wd,.012)
    # stringer panels, dado and frames
    for i in range(n):
        x=X0+i*run; z=(i+1)*rise
        if i>1: box(x+run/2,-1.255,(z-.12)/2+.05,run-.07,.04,z-.24,wd,.012); box(x+run/2,-1.285,(z-.12)/2+.05,run-.15,.03,z-.34,wd,.012)
        lathe([(0,0),(.05,.0),(.04,.02),(.02,.03),(0,.035)],x+run/2,-1.30,z-.10,gold).rotation_euler=(math.pi/2,0,0)
    for i in range(7): box(-4.6+i*.64,-.03,.52,.56,.05,.86,wd,.02); box(-4.6+i*.64,-.065,.52,.42,.03,.70,wd,.02)
    box(-2.6,-.05,1.02,4.4,.10,.07,wd,.015); box(-2.6,-.04,.06,4.4,.09,.14,wd,.012)
    for x,z,w,h in ((-2.35,2.15,.74,.98),(4.9,4.4,.3,.3)):
        for q,l in ((.075,.06),(.045,.09),(.015,.055)):
            for sx in (-1,1): box(x+sx*(w/2+q),-.03-l/2,z,.032,l,h+2*q,gold,.01); box(x,-.03-l/2,z+sx*(h/2+q),w+2*q,l,.032,gold,.01)
        for sx in (-1,1):
            for sz in (-1,1): ball(x+sx*(w/2+.05),-.10,z+sz*(h/2+.05),.05,gold,(1,.6,1))
        box(x,-.02,z,w,.03,h,aged('2b1c12','0b0705',.35,5,.2,.6),0); text('π',(x,-.03,z-.27*h/.98),.95*h/.98,gold,.02,bev=.012); ring(x,-.035,z-.02,.30*w/.74,.012,gold,(math.pi/2,0,0))
    # sconce and a dropped candlestick that makes the shadow
    Lp=(-5.0,-5.6,.50); spot(Lp,(.7,0,1.9),3300,'ffc890',62,.02,.45); key=S.collection.objects[-1]; SH=shade_card(Lp,(.95,0,2.62),1.95,.36)
    # long-case clock stopped at 3:14
    cx=-3.35; box(cx,-.20,.22,.62,.40,.44,wd,.02); box(cx,-.18,1.02,.44,.30,1.18,wd,.015); box(cx,-.345,1.02,.28,.02,.92,aged('120a07','050302',.12,5,.1,.8),.004); box(cx,-.20,1.90,.60,.38,.60,wd,.02); box(cx,-.20,2.23,.68,.44,.07,wd,.015)
    for q in (-1,1): lathe([(0,0),(.03,0),(.02,.03),(.022,.45),(.03,.5),(0,.5)],cx+q*.26,-.40,1.64,gold,seg=20); lathe([(0,0),(.035,0),(.02,.03),(.05,.08),(.03,.13),(0,.17)],cx+q*.26,-.30,2.26,gold,seg=24)
    bpy.ops.mesh.primitive_cylinder_add(radius=.205,depth=.02,location=(cx,-.40,1.90),rotation=(math.pi/2,0,0),vertices=64); C.object.data.materials.append(aged('d8c9a0','8f7a4a',.5,9,.1)); ring(cx,-.412,1.90,.21,.014,gold,(math.pi/2,0,0)); hb=mat('0b0808',.4)
    for i in range(60): a=i*math.pi/30; k=.03 if i%5==0 else .012; tube((cx+.19*math.sin(a),-.413,1.9+.19*math.cos(a)),(cx+(.19-k)*math.sin(a),-.413,1.9+(.19-k)*math.cos(a)),.0035 if i%5==0 else .0015,hb,n=6)
    for a,l,q in ((math.radians(97),.105,.007),(math.radians(84),.155,.0045)): tube((cx,-.42,1.9),(cx+l*math.sin(a),-.42,1.9+l*math.cos(a)),q,hb,.002)
    tube((cx,-.362,1.45),(cx,-.362,.82),.006,gold); ball(cx,-.365,.78,.06,gold,(1,.3,1)); [tube((cx+q*.08,-.362,1.45),(cx+q*.08,-.362,1.15-.12*q),.018,gold) for q in (-1,1)]
    # runner on the floor with a fringe
    ru=aged('5e0c12','1d0406',.95,16,.4,fine=260); box(-1.7,-1.9,.008,2.7,1.15,.016,ru,.004); [box(-1.7,-1.9+q*.50,.013,2.7,.03,.012,gold,.003) for q in (-1,1)]; [text('π',(-2.85+i*.29,-2.44,.0195),.10,gold,.001,(0,0,0),bev=0) for i in range(9)]
    for q in (-1,1):
        for i in range(70): tube((-1.7+q*1.35,-2.46+i*.0163,.008),(-1.7+q*(1.42+random.uniform(0,.02)),-2.46+i*.0163+random.uniform(-.008,.008),.004),.0035,mat('b59a62',.9) if i==0 else S.objects[-1].data.materials[0],n=5)
    web((-.47,-1.20,1.0),(1,0,.35),(0,0,-1),.42); web((-2.0,-.06,2.6),(1,0,0),(0,0,-1),.30); web((-3.05,-.10,2.2),(1,0,0),(0,0,-1),.38)
    HERO=vpi(-1.45,-1.75,.016,.72,yaw=-.30,arms='up'); lathe([(0,0),(.09,0),(.095,.012),(.05,.02),(.016,.035),(.014,.09),(.024,.10),(.024,.125),(0,.125)],-2.25,-2.1,0,gold); candle(-2.25,-2.1,.12,.13,.017,5)
    for i in range(70): 
        r=.004+.016*random.random()**3; ball(random.uniform(-3.2,1.2),random.uniform(-3,-.1),r*.5,r,stone,(1,1.2,.7))
    area((-4.2,-1.2,3.6),(-1.2,-1.3,.4),.5,1.4,26,'7fa0ff'); area((4.6,-4.2,2.6),(1.8,-1.2,.8),.5,1.2,60,'5a78d8'); cam((-.75,-6.9,1.12),(.15,0,1.70),31,0); expo=.1
elif name=='crypt':
    random.seed(12); bl=[box(0,50+i,0,.58,.34,.285,stone if i%3 else dstone,.022) for i in range(5)]
    for o in bl:
        t=o.modifiers.new('d','SUBSURF'); t.subdivision_type='SIMPLE'; t.levels=t.render_levels=3; tx=bpy.data.textures.new('c','CLOUDS'); tx.noise_scale=.13; dd=o.modifiers.new('n','DISPLACE'); dd.texture=tx; dd.strength=.035; dd.texture_coords='GLOBAL' if False else 'LOCAL'
    dg=C.evaluated_depsgraph_get()
    for o in bl:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; [setattr(p,'use_smooth',True) for p in me.polygons]
    def wall(y,x0,x1,z0,z1,hole=None):
        for r in range(int((z1-z0)/.30)):
            for c in range(int((x1-x0)/.6)+1):
                x=x0+c*.6+(r%2)*.3; z=z0+.15+r*.30
                if hole and hole(x,z): continue
                o=dup(random.choice(bl),x,y+random.uniform(-.03,.03),z); o.rotation_euler=(random.uniform(-.015,.015),random.uniform(-.012,.012),random.uniform(-.02,.02)+math.pi*random.randint(0,1))
    win=lambda x,z:(abs(x)<.62 and 2.0<z<3.5) or (z>=3.5 and x*x+(z-3.5)**2<.42)
    wall(4.2,-4.8,4.8,0,5.4,win); box(0,4.5,2.6,.05,.05,3.6,iron,0); [box(0,4.35,z,1.4,.05,.05,iron,0) for z in (2.35,2.85,3.35,3.85)]; [box(x,4.35,3,.04,.05,2.6,iron,0) for x in (-.38,0,.38)]
    for i in range(13):
        a=math.pi*i/12; o=box(.80*math.cos(a),4.0,3.5+.80*math.sin(a),.24,.34,.19,stone,.02); o.rotation_euler=(0,-a,0)
    for s in (-1,1):
        for r in range(17):
            for c in range(12):
                o=dup(random.choice(bl),s*4.1+random.uniform(-.03,.03),-2.9+c*.6+(r%2)*.3,.15+r*.3); o.rotation_euler=(0,0,math.pi/2+random.uniform(-.02,.02))
        for y in (2.9,.7):
            x=s*2.35; lathe([(0,0),(.36,0),(.36,.10),(.31,.13),(.34,.19),(.30,.25),(.235,.29),(.225,.4),(.225,2.35),(.25,2.38),(.25,2.43),(.23,2.46),(.29,2.62),(.37,2.70),(.37,2.80),(0,2.80)],x,y,0,stone,seg=56); box(x,y,.03,.8,.8,.10,dstone,.02)
            for i in range(12):
                a=i*math.pi/6; tube((x+.222*math.cos(a),y+.222*math.sin(a),.32),(x+.222*math.cos(a),y+.222*math.sin(a),2.36),.030,stone)
            for i in range(15):
                a=math.pi*i/14; o=box(s*2.35-s*2.35+2.35*math.cos(a),y,2.85+1.75*math.sin(a),.50,.42,.30,stone,.03); o.rotation_euler=(0,-math.atan2(1.75*math.sin(a),2.35*math.cos(a)),0)
    for i in range(17):
        for j in range(15): o=box(-4.6+i*.58+(j%2)*.29,-3.6+j*.55,-.04+random.uniform(-.012,.008),.565,.535,.10,dstone,.02); o.rotation_euler=(random.uniform(-.012,.012),random.uniform(-.012,.012),0)
    # sarcophagus on two steps
    box(0,1.3,.10,3.3,2.0,.18,stone,.025); box(0,1.3,.27,2.9,1.6,.17,dstone,.025); T=.36
    for y in (.83,1.77): box(0,y,T+.36,2.3,.12,.72,stone,.02)
    for x in (-1.12,1.12): box(x,1.3,T+.36,.12,.94,.72,stone,.02)
    for z,w,dp in ((T+.05,2.44,.06),(T+.68,2.44,.07)): box(0,.80,z,w,dp*2,.09,stone,.018)
    for i in range(5):
        x=-.88+i*.44; box(x,.768,T+.36,.36,.035,.46,dstone,.015); text('π',(x,.752,T+.25),.38,stone,.022,bev=.007)
        bpy.ops.mesh.primitive_torus_add(location=(x,.755,T+.36),rotation=(math.pi/2,0,0),major_radius=.165,minor_radius=.013,major_segments=48); C.object.data.materials.append(stone)
    for x in (-1.12,-.66,-.22,.22,.66,1.12): tube((x,.752,T+.12),(x,.752,T+.62),.028,stone); ball(x,.75,T+.62,.04,stone); ball(x,.75,T+.12,.04,stone)
    LID=lid=box(.95,1.78,T+.60,2.42,.13,1.16,stone,.03); lid.rotation_euler=(-.42,.10,-.16)
    box(0,1.3,T+.12,2.1,.8,.05,mat('7a0610',.6,bump=.4,scale=14),.02)
    RED=area((0,1.3,T+.2),(0,1.3,4),1.8,.6,75,'ff1424'); HERO=vpi(-.12,1.20,T+.36,1.10,yaw=.10,arms='up')
    for x,y,k in ((-1.75,.15,7),(1.8,.05,8),(-2.9,-.6,6),(3.0,-.9,5)):
        for i in range(k):
            a=random.random()*6.28; d=random.uniform(.03,.34); candle(x+d*math.cos(a),y+d*math.sin(a),.02,random.uniform(.07,.34),random.uniform(.018,.032),3.2 if i<2 else 0)
    for s in (-1,1):
        x,y=s*1.33,.62; lathe([(0,0),(.16,0),(.16,.02),(.05,.05),(.02,.10),(.018,.5),(.035,.53),(.018,.56),(.015,1.05),(.03,1.08),(0,1.10)],x,y,.0,iron); 
        for k in (-1,0,1): tube((x,y,.98),(x+k*.17,y,1.10+.06*(k==0)),.011,iron); lathe([(0,0),(.045,.01),(.05,.03),(0,.02)],x+k*.17,y,1.10+.06*(k==0),iron); candle(x+k*.17,y,1.12+.06*(k==0),.17,.017,2.6 if k==0 else 0)
    for i in range(130):
        x,y=random.uniform(-3.8,3.8),random.uniform(-2.4,3.8); r=.01+.05*random.random()**4; 
        if abs(x)<1.7 and .3<y<2.3: continue
        ball(x,y,.012+r*.4,r,stone,(1,random.uniform(.7,1.3),.7))
    spot((.9,9.5,8.6),(-.1,.7,.5),78000,'9dbcff',20,.05,.1); spot((-1.9,-2.6,1.7),(-.1,1.2,1.4),130,'ffc48a',26,.05,.6); area((-3.6,-1.5,3.6),(0,2.2,1),.7,.7,30,'5f7fd0'); area((3.5,3.4,3.0),(0,1.2,1),.5,1.2,14,'6f92ff'); area((0,2.6,4.6),(0,4.2,2),2.5,.4,26,'5f7fd0')
    chain(-1.55,2.6,5,2.35,iron); chain(1.62,2.4,5,2.7,iron); chain(-3.0,1.2,5,2.0,iron); web((-2.12,2.6,2.75),(1,0,0),(0,0,-1),.7); web((2.1,.45,2.72),(-1,0,0),(0,0,-1),.8); web((-1.2,.72,1.06),(1,0,0),(0,0,-1),.24); web((1.2,.72,1.06),(-1,0,0),(0,0,-1),.3)
    BATS=[bat(random.uniform(-.5,.5),3.6+i*.05,3.1+random.uniform(-.4,.7),random.uniform(.10,.2)) for i in range(6)]
    vol=.026; cam((-.55,-3.15,.86),(.02,1.3,1.42),29,0); expo=.7
elif name=='study':
    random.seed(5); leather=[aged(p,q,.5,9,.35,.15,120) for p,q in (('5a1216','1c0406'),('2a3524','0b0f0a'),('4a2c14','160b05'),('23263a','090a12'),('6b5630','221a0c'))]; page=aged('d9caa2','8f7a4a',.85,14,.3,fine=200)
    box(0,.35,-.06,3.6,1.7,.12,wd,.025); box(0,-.50,-.10,3.6,.05,.20,wd,.012); [box(-1.4+i*.7,-.535,-.10,.56,.03,.13,wd,.012) for i in range(5)]; [ball(-1.4+i*.7,-.565,-.10,.022,gold) for i in range(5)]
    # bookcase in the dark, three shelves of worn spines
    box(0,1.95,1.2,5.2,.06,3.2,wd,0)
    for z in (.05,.68,1.31,1.94): box(0,1.72,z,5.2,.42,.045,wd,.01); box(0,1.50,z,5.2,.03,.065,wd,.012)
    for x in (-2.0,-.68,.68,2.0): box(x,1.70,1.2,.07,.46,3.2,wd,.015); [tube((x+q*.018,1.462,-.1),(x+q*.018,1.462,2.6),.010,wd) for q in (-1,1)]
    for z in (.075,.705,1.335):
        x=-2.5
        while x<2.5:
            t=random.uniform(.028,.075); h=random.uniform(.36,.54); m=random.choice(leather); d=random.uniform(.0,.05)
            if min(abs(x-q) for q in (-2.0,-.68,.68,2.0))>.09 and random.random()<.93:
                o=box(x,1.66+d,z+h/2,t*.96,.26,h,m,.008); o.rotation_euler=(0,random.choice((0,0,0,.05,-.07)),0)
                for k in (.12,.2,.8,.9): box(x,1.528+d,z+h*k,t*.98,.008,.008,gold if random.random()<.7 else m,.002)
            x+=t
    # the monitor: a black lacquer case under a gothic arch, with a bulging glass
    lac=aged('17090b','060203',.28,6,.12,.7,180); bx,by=-.18,.42; box(bx,by+.22,.50,.92,.52,.80,lac,.05); box(bx,by-.03,.50,1.02,.10,.86,lac,.03); box(bx,by+.12,.045,.62,.46,.09,lac,.025)
    for sx in (-1,1): lathe([(0,0),(.045,0),(.045,.03),(.026,.05),(.024,.72),(.042,.75),(.05,.79),(0,.80)],bx+sx*.485,by-.10,.075,lac,seg=24); lathe([(0,0),(.03,0),(.018,.03),(.036,.07),(.02,.11),(0,.15)],bx+sx*.485,by-.10,.875,gold,seg=20)
    for i in range(13):
        a=math.pi*i/12; o=box(bx+.46*math.cos(a),by-.06,.93+.20*math.sin(a),.13,.09,.05,lac,.012); o.rotation_euler=(0,-math.atan2(.20*math.cos(a),-.46*math.sin(a))+math.pi,0)
    text('π',(bx,by-.10,.955),.19,gold,.012,bev=.005); box(bx,by-.02,.99,.62,.05,.14,lac,.01)
    sw,sh=.80,.60; cz=.53
    for sx in (-1,1): box(bx+sx*(sw/2+.022),by-.092,cz,.03,.035,sh+.07,gold,.010)
    for sz in (-1,1): box(bx,by-.092,cz+sz*(sh/2+.022),sw+.07,.035,.03,gold,.010)
    n=40; vs=[]; 
    for j in range(n+1):
        for i in range(n+1): u,v=i/n*2-1,j/n*2-1; vs.append((bx+u*sw/2,by-.080-.035*(1-u*u)*(1-v*v),cz+v*sh/2))
    me=bpy.data.meshes.new('glass'); me.from_pydata(vs,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); uv=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; uv.data[l.index].uv=(-.03+1.06*(k%(n+1))/n,-.03+1.06*(k//(n+1))/n)
    [setattr(p,'use_smooth',True) for p in me.polygons]; gl=mat('020102',.10,coat=.25); nt=gl.node_tree; TX=nt.nodes.new('ShaderNodeTexImage'); TX.extension='CLIP'; TX.interpolation='Cubic'; em=nt.nodes['Principled BSDF']; nt.links.new(TX.outputs[0],em.inputs['Emission Color']); em.inputs['Emission Strength'].default_value=2.4; _ob(me,gl)
    for i in range(4): bpy.ops.mesh.primitive_cylinder_add(radius=.016,depth=.03,location=(bx+.22+i*.055,by-.095,.135),rotation=(math.pi/2,0,0)); C.object.data.materials.append(gold)
    ball(bx-.36,by-.088,.135,.010,mat('ff2020',.4,emit=22)); text('PI BLOOD',(bx-.32,by-.083,.122),.040,gold,.002,al='LEFT',bev=0)
    # keyboard with round caps
    kb=box(bx,-.14,.028,.80,.27,.045,lac,.015); kb.rotation_euler=(.06,0,0); cap=aged('d8ccb0','8d7c58',.4,20,.1,.3)
    for r in range(4):
        for i in range(12-(r==3)*0): x=bx-.335+i*.058+r*.010; y=-.045-r*.057; z=.060-r*.0035; lathe([(0,0),(.022,0),(.022,.012),(.019,.017),(0,.015)],x,y,z,cap if (i+r*3)%11 else mat('9a0812',.35,coat=.4),seg=18); ring(x,y,z+.013,.0215,.0022,gold,(0,0,0))
    # books, skull, goblet, papers
    z=0
    for k,(w,d,h) in enumerate(((.46,.34,.075),(.42,.31,.055),(.38,.30,.085))):
        m=leather[k]; r=.10-.13*k; q=[box(-1.08,.22,z+h/2,w,d,h,m,.012),box(-1.07,.215,z+h/2,w-.02,d-.012,h-.024,page,.004)]; q[0].scale=(1,1,1); [setattr(o,'rotation_euler',(0,0,r)) for o in q]; q[1].location.x+=.012; z+=h
    bone=aged('d6c7a2','6e5a38',.6,7,.35,.1,110); X,Y=-1.08,.18; sk=[ball(X,Y+.03,z+.135,.105,bone,(.95,1.12,.95)),box(X,Y-.055,z+.075,.105,.09,.075,bone,.03),box(X,Y-.05,z+.028,.095,.095,.04,bone,.018)]
    for q in (-1,1): ball(X+q*.040,Y-.078,z+.122,.030,mat('050203',.9),(1,.7,1.05)); ball(X+q*.040,Y-.098,z+.120,.007,mat('ff2418',.4,emit=30)); ball(X+q*.066,Y-.055,z+.095,.026,bone)
    tube((X,Y-.105,z+.098),(X,Y-.10,z+.070),.013,mat('050203',.9),.004); [box(X-.035+i*.0117,Y-.104,z+.050,.010,.012,.020,bone,.003) for i in range(7)]
    lathe([(0,0),(.075,0),(.07,.012),(.02,.03),(.014,.10),(.03,.115),(.014,.13),(.02,.15),(.062,.185),(.075,.24),(.070,.30),(.064,.30),(.068,.24),(.055,.195),(0,.17)],.47,-.12,0,gold,seg=40); bpy.ops.mesh.primitive_cylinder_add(radius=.066,depth=.004,location=(.47,-.12,.272),vertices=48); C.object.data.materials.append(mat('6a0008',.04,coat=1))
    for i in range(5): o=box(.98+random.uniform(-.05,.05),-.18+random.uniform(-.05,.05),.003+i*.0025,.30,.40,.0022,page,0); o.rotation_euler=(0,0,random.uniform(-.5,.3))
    [text('π = 3.14159265358979',(.86,-.05-i*.045,.0165),.028,mat('1a0c08',.8),.0002,(0,0,-.1),'/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf','LEFT',0) for i in range(6)]
    for x,y,h,l in ((-.86,-.16,.17,1.5),(-.95,-.24,.09,0),(-.78,-.27,.06,.8),(1.28,.25,.26,2.2),(1.40,.16,.15,0),(1.20,.12,.10,1),(-1.45,.35,.30,1.6)): candle(x,y,0,h,.024,l)
    web((bx+.50,by+.40,1.02),(1,0,0),(0,0,-1),.34); web((-.645,1.47,1.93),(1,0,0),(0,0,-1),.42); web((-1.97,1.47,1.30),(1,0,0),(0,0,-1),.32)
    HERO=vpi(.80,.34,0,.66,yaw=-.55,arms='up')
    GLOW=area((bx,by-.14,cz),(bx,-2,cz-.1),sw*.9,sh*.9,5,'cfd8ff'); area((-2.4,.9,2.4),(0,1.0,.6),.25,.9,150,'86a4ff'); area((2.2,1.35,1.7),(.4,.6,.6),.3,.8,75,'ff3a2c'); area((-.2,.75,2.3),(0,1.6,.9),2.6,.15,34,'ffc48a'); spot((1.9,-1.5,1.35),(.78,.3,.45),170,'ffc48a',26,.04,.7); spot((-1.4,-1.8,2.1),(-.45,.3,.3),110,'ffbe84',40,.05,.6)
    SCREENS=sorted(os.listdir(os.path.dirname(os.path.abspath(__file__))+'/out/terminal')); cam((0,-2.2,.9),(0,.4,.5),35); expo=.35
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.01,.013,.03,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
if vol:
    o=box(0,1,2.6,9,10,5.6,mat('ffffff'),0); vm=bpy.data.materials.new('v'); vm.use_nodes=True; n=vm.node_tree; n.nodes.clear(); a=n.nodes.new('ShaderNodeOutputMaterial'); b=n.nodes.new('ShaderNodeVolumeScatter'); b.inputs['Density'].default_value=vol; b.inputs['Anisotropy'].default_value=.45; n.links.new(b.outputs[0],a.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(vm); o.visible_shadow=False
S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=SPP; S.render.use_persistent_data=True; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.volume_bounces=0; c.sample_clamp_indirect=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Very High Contrast'; S.view_settings.exposure=expo
S.render.resolution_x=W; S.render.resolution_y=W*9//16; S.render.image_settings.file_format='PNG'
def ss(a,b,t): t=min(1,max(0,(t-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def mixv(a,b,k): return Vector(a).lerp(Vector(b),k)
def look(loc,to,lens): S.camera.location=loc; S.camera.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera.data.lens=lens
def flick(t,k=0): return 1+.07*math.sin(t*17+k)+.05*math.sin(t*29.3+k*2)+.03*math.sin(t*47+k)
FL=[(o,o.data.energy) for o in S.objects if o.type=='LIGHT' and o.data.type=='POINT']
if name=='stairs': R0,L0,B0=[g.location.copy() for g in SH]; K0=key.data.energy
if name=='crypt': H0=HERO.location.copy(); LL=LID.location.copy(); RE=RED.data.energy; BB=[b.location.copy() for b in BATS]; BR=[random.random()*6 for b in BATS]
def pose(t):
    for i,(o,e) in enumerate(FL): o.data.energy=e*flick(t,i*1.7)
    if name=='stairs':
        k=ss(1.7,3.7,t); look(mixv((.55,-3.5,2.35),(-.78,-7.0,1.12),k)+Vector((.10*t*(1-k),0,0))+Vector((-.05,.22,.0))*ss(3.6,5.4,t),mixv((.95,0,2.45),(.15,0,1.66),k),33-2*k)
        rise=ss(0,1.7,t); d=Vector((-.30,0,-.34))*(1-rise)+Vector((0,0,.006*math.sin(t*3.1)))
        for g,b in zip(SH,(R0,L0,B0)): g.location=b+d
        SH[0].rotation_euler=(0,.55*(1-ss(.6,1.9,t))+.07*math.sin(t*3.4),0); SH[1].rotation_euler=(0,-.12*math.sin(t*2.6),0)
        key.data.energy=K0*(1+.35*(flick(t)-1)); w=ss(3.5,3.9,t); hop=abs(math.sin((t-3.6)*7.5))*.05*(3.7<t<4.6); HERO.location.z=.016+hop; HERO.rotation_euler=(0,.05*math.sin(t*3.4),-.75+.55*w)
    elif name=='study':
        i=min(len(SCREENS)-1,max(0,int((t-.1)*12))); 
        if TX.image: old=TX.image; TX.image=None; bpy.data.images.remove(old)
        TX.image=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+'/out/terminal/'+SCREENS[i]); GLOW.data.energy=5*(.8+.4*(i/len(SCREENS)))
        k=ss(.4,4.4,t); look(mixv((.62,-2.05,1.02),(-.04,-.98,.60),k),mixv((.10,.35,.44),(-.10,.35,.515),k),33+3*k)
        HERO.rotation_euler=(0,.05*math.sin(t*3.2),-.55-.45*ss(1.2,1.7,t)+.9*ss(3.9,4.3,t)); HERO.location.z=abs(math.sin((t-3.9)*8))*.035*(t>3.9)
    else:
        u=ss(.7,1.5,t); over=.10*math.exp(-5*max(0,t-1.4))*math.sin(12*max(0,t-1.4)); HERO.location=H0+Vector((0,0,-1.02*(1-u)+over)); HERO.rotation_euler=(-.04*over*10,0,-.5+.6*ss(1.7,2.1,t))
        l=ss(.1,1.1,t); LID.location=LL+Vector((-.55*(1-l),-.35*(1-l),.18*(1-l))); LID.rotation_euler=(-.42*l,.10*l,-.16*l); RED.data.energy=RE*(.25+.75*ss(.1,1.3,t))*(1+.8*math.exp(-6*abs(t-1.35)))
        for b,p,q in zip(BATS,BB,BR): b.location=p+Vector(((t-1.7)*(.55+.1*q),0,.12*math.sin(t*3+q))); b.scale=(.45+.55*abs(math.sin(t*13+q)),1,1)
        k=ss(.2,4.6,t); look(mixv((-.95,-3.3,.70),(-.32,-1.75,1.12),k),mixv((.0,1.3,1.50),(-.05,1.3,1.66),k),29+2*k)
print('BUILT',round(time.time()-T0,1),len(S.objects),flush=True)
for a in sys.argv[4].split(','):
    lo,hi,st=([int(q) for q in a.split(':')]+[None,1])[:3] if ':' in a else (int(a),int(a)+1,1)
    for f in range(lo,hi,st or 1):
        fn=f'{OUT}{name}_{f:04d}.png' if len(sys.argv)<6 else f'{sys.argv[5]}/{name}_{f:04d}.png'
        import os
        if os.path.exists(fn) and len(sys.argv)>5: continue
        pose(f/24); S.render.filepath=fn; t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',name,f,W,SPP,round(time.time()-t,1),flush=True)
