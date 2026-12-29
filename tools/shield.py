# Java's picture of a shield in a slot, drawn from Java's own model, display numbers and texture
import numpy as np, zipfile, io
from PIL import Image
Z=zipfile.ZipFile('/mnt/user-data/uploads/26.4.1/minecraft-merged.jar'); X=np.asarray(Image.open(io.BytesIO(Z.read('assets/minecraft/textures/entity/shield/shield_base_nopattern.png'))).convert('RGBA')).astype(float)
def R(ax,d):
    c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
ROT=R('x',15)@R('y',-25)@R('z',-5); T=np.array([2,3,0])/16
def put(p): # model pixels -> slot pixels (x right, y down, z to the viewer)
    p=np.asarray(p,float)/16*np.array([1,-1,-1]); q=ROT@(.65*(p-0.5))+T; return np.array([8+16*q[0],8-16*q[1],16*q[2]])
def faces(x,y,z,w,h,d,u,v):
    # entity cube: corner, two edges, and its piece of the texture
    return [((x,y,z),(w,0,0),(0,h,0),(u+d,v+d,w,h)),((x+w,y,z+d),(-w,0,0),(0,h,0),(u+d+w+d,v+d,w,h)),((x,y,z+d),(0,0,-d),(0,h,0),(u,v+d,d,h)),((x+w,y,z),(0,0,d),(0,h,0),(u+d+w,v+d,d,h)),((x,y,z+d),(w,0,0),(0,0,-d),(u+d,v,w,d)),((x,y+h,z),(w,0,0),(0,0,d),(u+d+w,v,w,d))]
def draw(N=64,A=4):
    S=N*A; k=S/16; c=np.zeros((S,S,4)); zb=np.full((S,S),-1e9); yy,xx=(np.mgrid[0:S,0:S]+.5)/k
    L=[np.array(l)/np.linalg.norm(l) for l in ((0.2,-1.0,1.0),(-0.2,-1.0,0.0))]
    for f in faces(-6,-11,-2,12,22,1,0,0)+faces(-1,-3,-1,2,6,6,26,0):
        o=put(f[0]); a=put(np.add(f[0],f[1]))-o; b=put(np.add(f[0],f[2]))-o; det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-6: continue
        s=((xx-o[0])*b[1]-(yy-o[1])*b[0])/det; t=(a[0]*(yy-o[1])-a[1]*(xx-o[0]))/det; z=o[2]+s*a[2]+t*b[2]; m=(s>=0)&(s<1)&(t>=0)&(t<1)&(z>zb)
        u,v,w,h=f[3]; col=X[np.clip((v+t*h).astype(int),0,63),np.clip((u+s*w).astype(int),0,63)]; m&=col[...,3]>0; c[m]=col[m]; c[m,3]=255; zb[m]=z[m]
    p=c.reshape(N,A,N,A,4); al=p[...,3].mean((1,3)); rgb=(p[...,:3]*p[...,3:]).sum((1,3))/np.maximum(p[...,3].sum((1,3)),1)[...,None]; return np.dstack([rgb,al]).round().astype('uint8')
if __name__=='__main__':
    a=draw(64); Image.fromarray(a).save('/tmp/jshield.png'); B=Image.open('/mnt/user-data/uploads/0cca0ce7-image.png').convert('RGB').crop((24,23,88,87))
    print('java corners',[tuple(put(p)[:2].round(2)) for p in ((-6,-11,-2),(6,-11,-2),(6,11,-2),(-6,11,-2))])
    over=B.copy(); j=Image.fromarray(a); over.paste(j,(0,0),j); bg=Image.new('RGB',(64,64),(66,50,18)); bg.paste(j,(0,0),j)
    w=Image.new('RGB',(3*400,392),(30,30,30)); [w.paste(i.resize((384,384),0),(k*400+8,4)) for k,i in enumerate((B,bg,over))]; w.save('/tmp/shcmp.png')
