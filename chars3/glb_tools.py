import json, struct, base64, os, math, io
import numpy as np
from PIL import Image

COMP = {5120:('b',1),5121:('B',1),5122:('h',2),5123:('H',2),5125:('I',4),5126:('f',4)}
NCOMP = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

def load_glb(path):
    data = open(path,'rb').read()
    magic, ver, length = struct.unpack('<4sII', data[:12])
    assert magic == b'glTF', 'not glb'
    off = 12; chunks = []
    while off < length:
        clen, ctype = struct.unpack('<II', data[off:off+8])
        chunks.append((ctype, data[off+8:off+8+clen]))
        off += 8 + clen
    j = json.loads(chunks[0][1].decode('utf-8'))
    binc = chunks[1][1] if len(chunks)>1 else b''
    return j, binc

def read_accessor(j, binc, idx):
    a = j['accessors'][idx]
    bv = j['bufferViews'][a['bufferView']]
    fmt, sz = COMP[a['componentType']]
    n = NCOMP[a['type']]
    count = a['count']
    start = bv.get('byteOffset',0) + a.get('byteOffset',0)
    stride = bv.get('byteStride', sz*n)
    if stride == sz*n:
        arr = np.frombuffer(binc, dtype=np.dtype('<'+fmt), count=count*n, offset=start).reshape(count, n).astype(np.float64)
    else:
        arr = np.zeros((count,n), dtype=np.float64)
        for i in range(count):
            arr[i] = np.frombuffer(binc, dtype=np.dtype('<'+fmt), count=n, offset=start+i*stride)
    if a.get('normalized'):
        if a['componentType']==5121: arr /= 255.0
        elif a['componentType']==5123: arr /= 65535.0
        elif a['componentType']==5120: arr = np.maximum(arr/127.0,-1)
    return arr

def quat_to_mat(q):
    x,y,z,w = q
    return np.array([
      [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w), 0],
      [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w), 0],
      [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y), 0],
      [0,0,0,1]], dtype=np.float64)

def node_local(n):
    if 'matrix' in n:
        return np.array(n['matrix'], dtype=np.float64).reshape(4,4).T
    t = np.array(n.get('translation',[0,0,0]),dtype=np.float64)
    r = np.array(n.get('rotation',[0,0,0,1]),dtype=np.float64)
    s = np.array(n.get('scale',[1,1,1]),dtype=np.float64)
    M = quat_to_mat(r)
    M[:3,:3] = M[:3,:3] @ np.diag(s)
    M[:3,3] = t
    return M

def world_matrices(j):
    nodes = j.get('nodes',[])
    world = {}
    def rec(i, parent):
        n = nodes[i]
        M = parent @ node_local(n)
        world[i] = M
        for c in n.get('children',[]): rec(c, M)
    for sc in j.get('scenes',[]) or [{'nodes':list(range(len(nodes)))}]:
        for r in sc.get('nodes',[]): rec(r, np.eye(4))
    for i in range(len(nodes)):
        world.setdefault(i, np.eye(4))
    return world

def image_from_gltf(j, binc, tex_idx):
    try:
        tex = j['textures'][tex_idx]
        src = tex.get('source')
        if src is None: return None
        img = j['images'][src]
        if 'bufferView' in img:
            bv = j['bufferViews'][img['bufferView']]
            raw = binc[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
            return Image.open(io.BytesIO(raw)).convert('RGBA')
        elif 'uri' in img and img['uri'].startswith('data:'):
            raw = base64.b64decode(img['uri'].split(',',1)[1])
            return Image.open(io.BytesIO(raw)).convert('RGBA')
    except Exception as e:
        return None
    return None

def primitive_material(j, prim):
    mi = prim.get('material')
    if mi is None: return [1,1,1,1], None
    m = j['materials'][mi]
    pbr = m.get('pbrMetallicRoughness',{})
    factor = pbr.get('baseColorFactor',[1,1,1,1])
    tex = pbr.get('baseColorTexture')
    if tex is None:
        ext = m.get('extensions',{})
        sg = ext.get('KHR_materials_pbrSpecularGlossiness',{})
        if 'diffuseFactor' in sg: factor = sg['diffuseFactor']
        if 'diffuseTexture' in sg: tex = sg['diffuseTexture']
        elif 'KHR_materials_pbrSpecularGlossiness' in ext: pass
        elif 'KHR_materials_specular' in ext: pass
    img = None
    if tex is not None:
        img = image_from_gltf(j, binc_global[0], tex.get('index',0))
    return factor, img

binc_global = [b'']

def load_scene(path, force_tex=None):
    """Return list of dicts: verts(N,3) world, normals, uvs, indices, img, factor"""
    j, binc = load_glb(path)
    binc_global[0] = binc
    world = world_matrices(j)
    nodes = j.get('nodes',[])
    prims = []
    def add_mesh(mesh_idx, M):
        mesh = j['meshes'][mesh_idx]
        for prim in mesh['primitives']:
            at = prim['attributes']
            if 'POSITION' not in at: continue
            P = read_accessor(j, binc, at['POSITION'])
            Nn = read_accessor(j, binc, at['NORMAL']) if 'NORMAL' in at else None
            UV = read_accessor(j, binc, at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None
            if 'indices' in prim:
                I = read_accessor(j, binc, prim['indices']).astype(np.int64).reshape(-1)
            else:
                I = np.arange(len(P), dtype=np.int64)
            Pw = (np.c_[P, np.ones(len(P))] @ M.T)[:,:3]
            if Nn is not None:
                Nw = Nn @ np.linalg.inv(M[:3,:3])  # normal transform (approx)
                ln = np.linalg.norm(Nw,axis=1,keepdims=True); ln[ln==0]=1; Nw = Nw/ln
            else:
                Nw = None
            factor, img = primitive_material(j, prim)
            if img is not None and force_tex:
                img = img.resize(force_tex, Image.LANCZOS)
            prims.append(dict(P=Pw, N=Nw, UV=UV, I=I, img=img, factor=np.array(factor,dtype=np.float64)))
    for ni, n in enumerate(nodes):
        if 'mesh' in n:
            add_mesh(n['mesh'], world.get(ni, np.eye(4)))
    if not prims:
        for mi in range(len(j.get('meshes',[]))):
            add_mesh(mi, np.eye(4))
    return prims
