# náhled s mřížkou souřadnic (pomůcka)
# orto pohledy s mrizkou souradnic
import bpy,sys,numpy as np,mathutils,math
from PIL import Image,ImageDraw
def ortho(v,t,shots,out,col=None,samples=6,px=1000):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    m=bpy.data.meshes.new('m');m.vertices.add(len(v));m.vertices.foreach_set('co',np.asarray(v,'f').ravel());m.loops.add(len(t)*3);m.loops.foreach_set('vertex_index',np.asarray(t,'i').ravel());m.polygons.add(len(t));m.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype='i'));m.polygons.foreach_set('use_smooth',np.ones(len(t),bool));m.update()
    o=bpy.data.objects.new('o',m);S.collection.objects.link(o);mat=bpy.data.materials.new('a');mat.use_nodes=True;n=mat.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.55;b.inputs['Base Color'].default_value=(.38,.41,.41,1)
    if col is not None:
        a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f').ravel());q=n.nodes.new('ShaderNodeVertexColor');q.layer_name='c';n.links.new(q.outputs[0],b.inputs['Base Color'])
    m.materials.append(mat)
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
    sun=bpy.data.lights.new('l','SUN');sun.energy=2.6;sun.angle=.15;so=bpy.data.objects.new('l',sun);S.collection.objects.link(so)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
    S.render.engine='CYCLES';S.cycles.samples=samples;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard'
    ims=[]
    for i,(view,cx,cy,size,step,ar) in enumerate(shots):  # osy mesh: x,y nahoru,z dopredu
        d={'F':(0,0,1),'B':(0,0,-1),'L':(1,0,0),'M':(-1,0,0)}[view];D=mathutils.Vector(d);up=mathutils.Vector((0,1,0));right=up.cross(D)
        c=right*(cx)+up*cy if view in'FB' else right*cx+up*cy
        if view=='B':c=right*(-cx)+up*cy
        if view=='L':c=right*(-cx)+up*cy
        rot=mathutils.Matrix((right,up,D)).transposed().to_4x4();co.matrix_world=mathutils.Matrix.Translation(c+D*(3 if view!='M' else 3))@rot;cam.ortho_scale=size;cam.clip_end=20
        if view=='M':co.matrix_world=mathutils.Matrix.Translation(right*cx+up*cy+D*.012-D*0)@rot
        ld=(right*-.7+up*.9+D*.75);so.rotation_euler=ld.to_track_quat('Z','Y').to_euler()
        W=int(px*min(1,ar));H=int(px*min(1,1/ar));S.render.resolution_x,S.render.resolution_y=W,H;S.render.filepath=f'/tmp/g{i}.png';bpy.ops.render.render(write_still=True)
        im=Image.open(S.render.filepath).convert('RGB');dr=ImageDraw.Draw(im);sc=max(W,H)/size
        if step:
            # vodorovna osa hodnota
            sg={'F':1,'B':-1,'L':-1,'M':1}[view]
            a0=cx-W/sc/2 if sg>0 else cx+W/sc/2
            k=math.ceil((cx-W/sc/2)/step)
            while k*step<cx+W/sc/2:
                x=(k*step-cx)*sc*sg+W/2;dr.line([(x,0),(x,H)],fill=(255,80,0) if k%2==0 else (255,190,150),width=1);dr.text((x+2,2 if k%2==0 else 14),f'{k*step:.2f}',fill=(180,0,0));k+=1
            k=math.ceil((cy-H/sc/2)/step)
            while k*step<cy+H/sc/2:
                y=H/2-(k*step-cy)*sc;dr.line([(0,y),(W,y)],fill=(0,80,255) if k%2==0 else (160,190,255),width=1);dr.text((2,y),f'{k*step:.2f}',fill=(0,0,160));k+=1
        ims.append(im)
    o=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)));x=0
    for i in ims:o.paste(i,(x,0));x+=i.width
    o.save(out)
if __name__=='__main__':
    z=np.load('s0.npz')
    ortho(z['v'],z['t'],[('F',.18,1.25,.75,.05,.75),('B',.18,1.25,.75,.05,.75)],'g_top.png',px=1100)
    ortho(z['v'],z['t'],[('F',.13,.5,1.05,.05,.38),('B',.13,.5,1.05,.05,.38),('L',.0,.5,1.05,.05,.38),('M',.0,.5,1.05,.05,.38)],'g_leg.png',px=1200)
