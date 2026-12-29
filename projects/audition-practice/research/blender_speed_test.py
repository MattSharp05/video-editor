import bpy,time,sys,math
eng=sys.argv[1]; w,h,s=map(int,sys.argv[2:5]); out=sys.argv[5]; n=int(sys.argv[6]) if len(sys.argv)>6 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(n,c,r=.4,em=0,tr=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    b.inputs['Transmission Weight'].default_value=tr
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    return m
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(mat('f',(.08,.07,.1),.35))
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,1.2)); o=bpy.context.object; o.scale=(.9,.12,1.8)
m=o.modifiers.new('b','BEVEL'); m.width=.06; m.segments=6; o.data.materials.append(mat('p',(.9,.85,.75),.3))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.35,location=(1,-.6,.35),segments=48,ring_count=24); bpy.ops.object.shade_smooth()
bpy.context.object.data.materials.append(mat('g',(1,.9,.8),.05,0,1)); ball=bpy.context.object
bpy.ops.object.light_add(type='AREA',location=(2.5,-3,4)); l=bpy.context.object; l.data.energy=350; l.data.size=2; l.rotation_euler=(.7,.3,.6)
bpy.ops.object.light_add(type='SPOT',location=(0,1.5,5)); l=bpy.context.object; l.data.energy=900; l.data.color=(1,.6,.3); l.rotation_euler=(-.35,0,0)
bpy.ops.object.camera_add(location=(0,-7,2),rotation=(math.radians(85),0,0)); sc.camera=bpy.context.object
r=sc.render; r.engine=eng; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100
if eng=='CYCLES': sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
else: sc.eevee.taa_render_samples=s
r.use_persistent_data=True
for i in range(n):
    ball.location.x=1-i*.03
    r.filepath=f'{out}_{i}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',eng,w,h,s,round(time.time()-t,1),flush=True)
