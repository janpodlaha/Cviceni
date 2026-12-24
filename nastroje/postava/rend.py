# jednoduchý náhled (pomůcka)
# blender render: mesh npz (v,f,[c]) -> png
import bpy,sys,numpy as np,math
def render(items,out,views,res=(700,900),target=(0,.0,.9),dist=4.2,lens=55,samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    for (v,f,c) in items:
        m=bpy.data.meshes.new('m');m.from_pydata([(p[0],-p[2],p[1]) for p in v],[],[list(map(int,x)) for x in f]);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        o=bpy.data.objects.new('o',m);S.collection.objects.link(o)
        mat=bpy.data.materials.new('a');mat.use_nodes=True;n=mat.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.6
        if c is None:b.inputs['Base Color'].default_value=(.4,.43,.43,1)
        else:
            a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel());q=n.nodes.new('ShaderNodeVertexColor');q.layer_name='c';n.links.new(q.outputs[0],b.inputs['Base Color'])
        m.materials.append(mat)
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for loc,e in(((2,-3,4),260),((-3,-1,2.5),70)):
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=1.2;o=bpy.data.objects.new('l',l);o.location=loc;S.collection.objects.link(o);import mathutils;o.rotation_euler=(mathutils.Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
        S.collection.objects[o.name]
    cam=bpy.data.cameras.new('c');cam.lens=lens;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
    S.render.engine='CYCLES';S.cycles.samples=samples;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=res;S.render.threads_mode='AUTO';S.view_settings.view_transform='Standard'
    import mathutils;T=mathutils.Vector(target);fs=[]
    lights=[o for o in S.objects if o.type=='LIGHT'];L0=[o.location.copy() for o in lights]
    for i,a in enumerate(views):
        r=math.radians(a);co.location=T+mathutils.Vector((math.sin(r)*dist,-math.cos(r)*dist,.12*dist));co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler()
        R=mathutils.Matrix.Rotation(r,3,'Z')
        for o,l in zip(lights,L0):o.location=R@l;o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler()
        S.render.filepath=f'/tmp/r{i}.png';bpy.ops.render.render(write_still=True);fs.append(S.render.filepath)
    from PIL import Image
    im=[Image.open(x).convert('RGB') for x in fs];o=Image.new('RGB',(sum(i.width for i in im),im[0].height));x=0
    for i in im:o.paste(i,(x,0));x+=i.width
    o.save(out)
