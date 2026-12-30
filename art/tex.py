# Seamless textures: warm sandstone, twill cloth, worn leather, water ripples.
import bpy,numpy as np,os
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/out';os.makedirs(OUT,exist_ok=True);N=1024;R=np.random.default_rng(23)
fx=np.fft.fftfreq(N)*N;FX,FY=np.meshgrid(fx,fx);Y,X=np.mgrid[0:N,0:N]/N
def save(rgb,p):
    im=bpy.data.images.new('o',N,N);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.clip(np.c_[rgb.reshape(-1,3),np.ones(N*N)],0,1).astype('f').ravel());im.filepath_raw=OUT+'/'+p;im.file_format='PNG';im.save()
def noise(b,lo=1,hi=400,ax=1,ay=1):
    k=np.sqrt((FX*ax)**2+(FY*ay)**2);k[0,0]=1;a=np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(N,N)))*k**-b*(k>=lo)*np.exp(-(k/hi)**2)));return(a-a.mean())/a.std()
blur=lambda a,s:np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*s/N)**2*(FX**2+FY**2))))
nm=lambda h:(h-h.mean())/h.std()
def pack(h,s,ro):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;l=np.sqrt(gx*gx+gy*gy+1);return np.dstack((-gx/l*.5+.5,-gy/l*.5+.5,np.clip(ro,0,1)))
srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055)
mix=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vor(n,w):
    d1=np.full((N,N),9.);d2=d1.copy();x=X+w[0];y=Y+w[1]
    for p in R.random((n,2)):
        dx=np.abs((x-p[0])%1);dx=np.minimum(dx,1-dx);dy=np.abs((y-p[1])%1);dy=np.minimum(dy,1-dy);d=np.hypot(dx,dy);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));d1=np.where(m,d,d1)
    return d1,d2
# sandstone: bedding layers, pits, hairline cracks, water streaks
bed=noise(1.7,2,200,.25,1);pits=sm(1.15,2.2,noise(.9,18,150));pits2=sm(1.4,2.4,noise(.6,50,300));w=(noise(2,2,60)*.02,noise(2,2,60)*.02);a,b=vor(9,w);cr=1-sm(0,.006,b-a);cr*=sm(-.2,.7,noise(2,1,12))
g=noise(.55,60,420);h=nm(noise(2,1,120)*.9+bed*.35-pits*1.5-pits2*.8-cr*1.4+g*.16)
t=sm(-1.8,1.8,noise(1.7,1,80)+.4*h);c=mix((.30,.225,.15),(.56,.455,.325),t);c=mix(c,(.44,.27,.15),sm(.2,1.9,noise(2,1,14))*.55);c=mix(c,(.33,.33,.31),sm(.3,1.7,noise(1.9,1,25))*.6);c=c*(1-.55*pits-.35*pits2-.6*cr)[...,None]*(1+.07*g)[...,None]
l=sm(1.2,1.6,noise(1.35,5,140));c=mix(c,(.56,.55,.45),l*.5);save(srgb(c),'stone_c.png');save(pack(h,1.7,.80+.1*h*.3-.1*l),'stone_n.png')
# cloth: twill weave with slubs and fading
k=64;u=X*k;v=Y*k;tw=((np.floor(u)+np.floor(v))%4<2);fu=np.abs((u%1)-.5)*2;fv=np.abs((v%1)-.5)*2;h=np.where(tw,np.sqrt(1-fu**2*.9)+.12*np.sin(v*18),np.sqrt(1-fv**2*.9)*.82+.12*np.sin(u*18));h=h+.10*noise(.7,30,400)
c=(.42+.30*sm(0,1,h)+.07*noise(1.5,2,60)+.04*noise(.6,40,400,1,.2))[...,None]*np.ones(3);save(srgb(c),'cloth_c.png');save(pack(h,1.5,.86+.03*noise(1.5,2,40)),'cloth_n.png')
# leather: pebbled grain, creases, rubbed edges
w=(noise(1.8,3,90)*.006,noise(1.8,3,90)*.006);a,b=vor(1500,w);gr=sm(0,.012,b-a);w=(noise(2,2,60)*.03,noise(2,2,60)*.03);a,b=vor(22,w);cre=1-sm(0,.012,b-a);h=nm(gr*1.1-cre*1.1+noise(1.6,3,200)*.3)
t=sm(-1.5,1.6,h*.7+noise(1.7,1,40)*.8);c=mix((.35,.33,.31),(.78,.74,.70),t);save(srgb(c),'leather_c.png');save(pack(h,1.1,.52-.10*t+.1*cre),'leather_n.png')
print('TEX OK')
