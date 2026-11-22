"""The mask page's product tiles: the supplier's studio picture of each face, on the page's card colour, with the
white inside of the hood (seen through the eye opening) drawn as the shadowed inside it is when the mask is empty
(owner, 2026-11-22: "blank fabric in the eye area", then "The black fabric in the showcase is fine").
    python cloudflare/pages/drafts/make_tiles.py <sheet.jpg>   writes public/masks/img/pthumb-*.jpg and pbig-*.jpg
"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np, sys
IMG='cloudflare/pages/public/masks/img/'
LIFT={'moustache':(46,0.55),'laughing':(12,0.55)}   # px to raise the top edge, and how wide a window takes the highest point: the lining's top is in shadow on these two
def flood(mask, seeds):
    m=Image.fromarray((mask*255).astype('uint8')).copy()
    for s in seeds:
        if m.getpixel(s)==255: ImageDraw.floodfill(m,s,128)
    return np.asarray(m)==128
def tile(name, bg=(255,253,246)):
    im=Image.open(IMG+f'big-{name}.jpg').convert('RGB')
    a=np.asarray(im).astype(int); h,w,_=a.shape
    mx=a.max(2); mn=a.min(2); d=mx-mn
    edge=[(x,y) for x in range(0,w,25) for y in (2,h-3)]+[(x,y) for y in range(0,h,25) for x in (2,w-3)]
    bgm=flood((d<16)&(mn>228), edge)
    for thr in (120,135,150,165,180):
        pale=(d<32)&(mx>thr)&~bgm
        cand=[(x,y) for y in range(int(h*.30),int(h*.46),8) for x in range(int(w*.35),int(w*.65),8) if pale[y,x]]
        if not cand: continue
        em=flood(pale,cand[:40])
        if 0.02<em.mean()<0.09 and not em[:int(h*.2)].any() and not em[int(h*.6):].any(): break
    core=np.asarray(Image.fromarray((em*255).astype('uint8')).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)))>127
    cols=np.where(core.sum(0)>6)[0]; x0,x1=cols.min(),cols.max()
    top=np.full(w,-1); bot=np.full(w,-1)
    for x in range(x0,x1+1):
        ys=np.where(core[:,x])[0]
        if len(ys): top[x],bot[x]=ys.min(),ys.max()
    xs=np.arange(x0,x1+1); n=len(xs)
    def smooth(v,fn,k=41):
        v=v[x0:x1+1].astype(float); ok=v>=0
        v=np.interp(xs,xs[ok],v[ok]); k|=1
        pad=np.pad(v,(k//2,k//2),mode='edge')
        r=np.array([fn(pad[i:i+k]) for i in range(len(v))])
        return np.convolve(np.pad(r,(25,25),mode='edge'),np.ones(51)/51,mode='valid')
    lift,wide=LIFT.get(name,(0,0))
    T=smooth(top,np.min,int(n*wide) if wide else 41)-lift; B=smooth(bot,np.max)
    endw=int(n*.16)
    for i in range(endw):
        f=1-np.sqrt(1-((endw-i)/endw)**2)
        for j in (i,n-1-i):
            mid=(T[j]+B[j])/2; T[j]+=(mid-T[j])*f; B[j]-=(B[j]-mid)*f
    poly=[(int(x),float(t)) for x,t in zip(xs,T)]+[(int(x),float(b)) for x,b in zip(xs[::-1],B[::-1])]
    hm=Image.new('L',(w,h),0); ImageDraw.Draw(hm).polygon(poly,fill=255)
    hole=hm.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
    y0,y1=int(T.min()),int(B.max())
    grad=np.zeros((h,w,3),'uint8')
    for y in range(h):
        k=min(1,max(0,(y-y0)/max(1,y1-y0))); grad[y,:]=(int(22+34*k),int(19+30*k),int(18+27*k))
    inner=Image.fromarray(grad)
    rim=ImageChops.subtract(hm, ImageChops.offset(hm,0,14)).filter(ImageFilter.GaussianBlur(9))
    inner=Image.composite(Image.new('RGB',(w,h),(8,7,7)), inner, rim.point(lambda v:int(v*.9)))
    face=Image.composite(inner, im, hole)
    fgm=Image.fromarray(((~bgm)*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    out=Image.new('RGB',(w,h),bg)
    sh=Image.new('L',(w,h),0); sh.paste(fgm.point(lambda v:int(v*.38)),(0,26)); sh=sh.filter(ImageFilter.GaussianBlur(22))
    out=Image.composite(Image.new('RGB',(w,h),(60,45,25)), out, sh)
    out.paste(face,(0,0),fgm)
    out.save(IMG+f'pbig-{name}.jpg',quality=88); out.resize((360,360),Image.LANCZOS).save(IMG+f'pthumb-{name}.jpg',quality=88)
    return out
row=Image.new('RGB',(5*500,500),(243,233,210))
for k,nm in enumerate(['moustache','grin','cigarette','laughing','stern']):
    row.paste(tile(nm).resize((480,480),Image.LANCZOS),(k*500+10,10))
row.save(sys.argv[1],quality=88)
