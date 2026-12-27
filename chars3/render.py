import numpy as np, math, sys
from PIL import Image

def normalize(v):
    n = np.linalg.norm(v); return v/n if n>0 else v

def look_at(eye, target, up):
    f = normalize(target - eye)
    s = normalize(np.cross(f, up))
    u = np.cross(s, f)
    M = np.eye(4)
    M[0,:3] = s; M[1,:3] = u; M[2,:3] = -f
    M[0,3] = -s@eye; M[1,3] = -u@eye; M[2,3] = f@eye
    return M

def perspective(fovy, aspect, near, far):
    f = 1.0/math.tan(fovy/2)
    M = np.zeros((4,4))
    M[0,0] = f/aspect; M[1,1] = f
    M[2,2] = (far+near)/(near-far); M[2,3] = 2*far*near/(near-far)
    M[3,2] = -1
    return M

def render(prims, out_path, size=(900,900), eye_dir=(0.35,0.25,1.0), fovy=32, bg=(18,22,30), light_dir=(-0.4,0.7,0.8), dist_scale=2.35, yaw_look_down=0.0):
    allP = np.concatenate([p['P'] for p in prims], 0)
    mn = allP.min(0); mx = allP.max(0)
    center = (mn+mx)/2
    radius = np.linalg.norm(mx-mn)/2
    ed = normalize(np.array(eye_dir, dtype=float))
    eye = center + ed * radius * dist_scale
    up = np.array([0,1,0.0])
    V = look_at(eye, center, up)
    W,H = size
    Pj = perspective(math.radians(fovy), W/H, radius*0.05, radius*20)
    VP = Pj @ V
    img = np.zeros((H,W,3), dtype=np.float64)
    img[:] = np.array(bg, dtype=float)/255.0 if max(bg)>1 else np.array(bg,dtype=float)
    zbuf = np.full((H,W), np.inf)
    L = normalize(np.array(light_dir, dtype=float))
    L2 = normalize(np.array([0.5,0.2,-0.6]))
    for p in prims:
        P = p['P']; N = p['N']; UV = p['UV']; I = p['I']; tex = p['img']; fac = p['factor']
        if N is None:
            N = np.tile(np.array([0,0,1.0]), (len(P),1))
        Pc = np.c_[P, np.ones(len(P))] @ VP.T
        w = Pc[:,3]; w[w==0]=1e-9
        ndc = Pc[:,:3] / w[:,None]
        sx = (ndc[:,0]*0.5+0.5)*W
        sy = (1 - (ndc[:,1]*0.5+0.5))*H
        nv = N * 1.0
        d1 = np.abs(nv @ L); d2 = np.abs(nv @ L2)
        shade = 0.32 + 0.68*d1 + 0.28*d2
        shade = np.clip(shade, 0, 1.35)
        if tex is not None:
            tw, th = tex.size
            ta = np.asarray(tex.convert('RGBA'), dtype=np.float64)/255.0
        else:
            ta = None
        tri = I.reshape(-1,3)
        for t in tri:
            a,b,c = int(t[0]),int(t[1]),int(t[2])
            if w[a]<=0 or w[b]<=0 or w[c]<=0: continue
            x0,y0,x1,y1,x2,y2 = sx[a],sy[a],sx[b],sy[b],sx[c],sy[c]
            minx = max(int(math.floor(min(x0,x1,x2))),0); maxx = min(int(math.ceil(max(x0,x1,x2))),W-1)
            miny = max(int(math.floor(min(y0,y1,y2))),0); maxy = min(int(math.ceil(max(y0,y1,y2))),H-1)
            if minx>maxx or miny>maxy: continue
            den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den)<1e-9: continue
            xs = np.arange(minx,maxx+1)+0.5
            ys = np.arange(miny,maxy+1)+0.5
            gx,gy = np.meshgrid(xs,ys)
            l0 = ((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/den
            l1 = ((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/den
            l2 = 1-l0-l1
            mask = (l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)
            if not mask.any(): continue
            ia = 1/w[a]; ib=1/w[b]; ic=1/w[c]
            persp = l0*ia + l1*ib + l2*ic
            z = 1/persp
            sub = zbuf[miny:maxy+1, minx:maxx+1]
            m2 = mask & (z < sub)
            if not m2.any(): continue
            sh = (l0*shade[a]+l1*shade[b]+l2*shade[c])
            if ta is not None and UV is not None:
                u = (l0*UV[a,0]*ia + l1*UV[b,0]*ib + l2*UV[c,0]*ic) * z
                v = (l0*UV[a,1]*ia + l1*UV[b,1]*ib + l2*UV[c,1]*ic) * z
                ux = np.clip((u*tw).astype(int), 0, tw-1)
                vy = np.clip((v*th).astype(int), 0, th-1)
                col = ta[vy, ux, :3] * fac[:3] * sh[...,None]
            else:
                col = fac[:3][None,None,:] * sh[...,None]
            col = np.clip(col, 0, 1)
            sub[m2] = z[m2]
            img[miny:maxy+1, minx:maxx+1][m2] = col[m2]
    out = (np.clip(img,0,1)*255).astype(np.uint8)
    Image.fromarray(out).save(out_path, quality=90)
    return out_path
