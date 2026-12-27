#!/usr/bin/env python3
"""Fetch each GLB in chars3/manifest.json, measure it and render chars3/img/<n>.jpg.
Run by .github/workflows/chars3-build.yml (the runner has internet)."""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import glb_tools as G
import render as R


def fetch(url, dest, min_size=20000):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) >= min_size:
        if open(dest, 'rb').read(4) == b'glTF':
            print('have', os.path.basename(dest), os.path.getsize(dest))
            return os.path.getsize(dest)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 chars3-build'})
    tmp = dest + '.part'
    with urllib.request.urlopen(req, timeout=180) as r, open(tmp, 'wb') as f:
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            f.write(b)
    if os.path.getsize(tmp) < min_size:
        os.remove(tmp)
        raise RuntimeError('too small: %d bytes' % os.path.getsize(tmp))
    if open(tmp, 'rb').read(4) != b'glTF':
        os.remove(tmp)
        raise RuntimeError('not a GLB')
    os.replace(tmp, dest)
    print('got ', os.path.basename(dest), os.path.getsize(dest))
    return os.path.getsize(dest)


def stats(path):
    j, binc = G.load_glb(path)
    tris = 0
    verts = 0
    for m in j.get('meshes', []):
        for p in m.get('primitives', []):
            at = p.get('attributes', {})
            if 'POSITION' not in at:
                continue
            verts += j['accessors'][at['POSITION']]['count']
            if 'indices' in p:
                tris += j['accessors'][p['indices']]['count'] // 3
            else:
                tris += j['accessors'][at['POSITION']]['count'] // 3
    anims = [a.get('name', '?') for a in j.get('animations', [])]
    return dict(
        tris=tris, verts=verts, anims=len(anims), anim_names=anims[:40],
        skins=len(j.get('skins', [])), meshes=len(j.get('meshes', [])),
        size_mb=round(os.path.getsize(path) / 1048576.0, 2),
        copyright=(j.get('asset') or {}).get('copyright'),
    )


def main():
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))
    os.makedirs(os.path.join(HERE, 'models'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
    sp = os.path.join(HERE, 'stats.json')
    out = {}
    if os.path.exists(sp):
        try:
            out = json.load(open(sp, encoding='utf-8'))
        except Exception:
            out = {}
    for it in man['items']:
        n = it['n']
        key = it['key']
        path = os.path.join(HERE, 'models', '%02d.glb' % n)
        img = os.path.join(HERE, 'img', '%02d.jpg' % n)
        try:
            fetch(it['url'], path)
            st = stats(path)
            if not (os.path.exists(img) and os.path.getsize(img) > 8000):
                t0 = time.time()
                prims = G.load_scene(path)
                R.render(prims, img, size=(800, 800), eye_dir=(0.35, 0.25, 1.0), fovy=32, dist_scale=2.35)
                st['render_s'] = round(time.time() - t0, 1)
            st.update(n=n, key=key, url=it['url'], ok=True)
            st.pop('error', None)
            print('OK', n, key, st['tris'], 'tris', st['anims'], 'anims', st.get('render_s', ''))
        except Exception as e:
            st = dict(n=n, key=key, url=it['url'], ok=False, error=str(e))
            print('FAIL', n, key, repr(e))
        out[str(n)] = st
        json.dump(out, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ok = sum(1 for v in out.values() if v.get('ok'))
    print('done', ok, '/', len(man['items']))


if __name__ == '__main__':
    main()
