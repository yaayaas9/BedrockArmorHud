# Java's own enchantment glint for the armour pictures, as strips of frames side by side (Bedrock steps through a picture from left to right).
# Java adds the squared glint colour to the item. Bedrock can't add light, so each material gets a picture of the finished item.
import numpy as np, os
from PIL import Image
T='/home/claude/as/vs/resource_pack/textures/'; PK='/home/claude/ah/pack/'
G=np.asarray(Image.open('/tmp/gl/assets/minecraft/textures/misc/enchanted_glint_item.png').convert('RGB')).astype(float)/255
S,FR,FPS=32,48,13   # pixels per side, frames, frames a second: 3.7 seconds, after which Java's texture has moved by exactly one repeat
STRENGTH=0.75       # Java's default Glint Strength
def tex(u,v):
    x,y=u*128-.5,v*128-.5; x0,y0=np.floor(x).astype(int),np.floor(y).astype(int); fx,fy=(x-x0)[...,None],(y-y0)[...,None]; g=lambda a,b:G[b%128,a%128]
    return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
yy,xx=(np.mgrid[0:S,0:S]+.5)/S; a=np.radians(10)
def light(k):  # what Java adds to the item in this frame
    u,v=.31+xx*8*16/1024,.12+yy*8*16/512; return (tex(np.cos(a)*u-np.sin(a)*v,np.sin(a)*u+np.cos(a)*v+.5*k/FR)*STRENGTH)**2
def item(f):
    p=[x for x in(T+f+'.tga',T+f+'.png',f) if os.path.exists(x)][0]; im=np.asarray(Image.open(p).convert('RGBA')).astype(float)/255; return np.kron(im,np.ones((S//16,S//16,1)))
def java(f,k): b=item(f).copy(); b[...,:3]=np.minimum(1,b[...,:3]+light(k)); return b
def strip(f):
    o=np.concatenate([java(f,k) for k in range(FR)],1)*255; o=np.minimum(255,(o/5).round()*5); o[o[...,3]==0]=0; return o.astype('uint8')
# The letters the mod uses for the materials
M=dict(a='leather',b='chainmail',c='iron',d='gold',e='diamond',f='netherite',g='copper')
def glints():
    for q,p in zip('HCLB',('helmet','chestplate','leggings','boots')):
        for k,m in M.items(): yield q,k,PK+f'textures/armorhud/leather_{p}.png' if m=='leather' else f'items/{m}_{p}'
    yield 'H','h','items/turtle_helmet'
    yield 'C','i','items/elytra'
