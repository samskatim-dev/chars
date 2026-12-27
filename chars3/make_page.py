#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build /chars3/ page, data.json, CREDITS.md and README.md from manifest.json + stats.json.
Run on the GitHub runner by .github/workflows/chars3-build.yml (and tested locally)."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

PREF_ORDER = ['Idle', 'Walk', 'Run', 'Attack', 'Roar', 'Die', 'idle', 'walk', 'run', 'attack', 'dead']

CSS = '''
:root{--bg:#0e1218;--card:#181f2b;--line:#273244;--fg:#eef2f8;--mut:#9aa7b8;--gold:#f2c14e;--green:#5fd695;--blue:#79b8ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,-apple-system,'Segoe UI',Tahoma,Arial,sans-serif;line-height:1.5}
.wrap{max-width:1200px;margin:0 auto;padding:24px 16px 56px}
h1{font-size:27px;margin:0 0 6px;font-weight:800}
.sub{color:var(--mut);font-size:14px;margin:0 0 14px}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:14px 0;font-size:14px;color:#d5deec}
.box b{color:var(--fg)}
.box ul{margin:6px 0 0;padding-inline-start:18px}
.box li{margin:3px 0}
.picker{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:14px 0}
.pick{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px;cursor:pointer;text-align:right;color:var(--fg);display:flex;gap:8px;align-items:center}
.pick img{width:52px;height:52px;border-radius:9px;object-fit:cover;background:#0b0f15;flex:0 0 auto}
.pick b{display:block;font-size:13px;line-height:1.25}
.pick small{display:block;color:var(--mut);font-size:12px}
.pick.on{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold) inset;background:#1c2333}
.stage{position:relative;background:#141a26;border:1px solid var(--line);border-radius:16px;overflow:hidden;height:62vh;min-height:340px;max-height:640px}
.stage canvas{width:100%;height:100%;display:block;touch-action:none}
.hud{position:absolute;top:10px;right:10px;background:#000a;border:1px solid #ffffff1a;border-radius:10px;padding:6px 10px;font-size:13px;max-width:78%}
.msg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;padding:20px;color:var(--mut);font-size:15px;pointer-events:none}
.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0}
.controls label{font-size:13px;color:var(--mut);display:flex;gap:6px;align-items:center}
select,button{font-family:inherit;font-size:14px;border-radius:10px;border:1px solid var(--line);background:#1d2634;color:var(--fg);padding:8px 12px}
button{cursor:pointer}
button.on{background:var(--gold);color:#1a1400;border-color:var(--gold);font-weight:700}
#status{font-size:13px;color:var(--mut)}
.info{margin-top:12px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;font-size:14px}
.info .row{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.tag{font-size:12px;border-radius:7px;padding:2px 8px;background:#202b3b;color:#c7d2e2;border:1px solid var(--line)}
.tag.lic{color:var(--green);border-color:#2c5a41}
.info a{color:var(--blue)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.thumb{position:relative;aspect-ratio:1/1;background:#0b0f15}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.num{position:absolute;top:8px;right:8px;background:#000c;border-radius:8px;padding:2px 9px;font-weight:800;color:var(--gold);font-size:14px}
.pickbadge{position:absolute;top:8px;left:8px;background:#143d2a;color:var(--green);border-radius:8px;padding:2px 9px;font-size:12px;font-weight:800}
.cbody{padding:12px 14px 14px;display:flex;flex-direction:column;gap:6px;flex:1}
.title{font-size:16px;font-weight:800;line-height:1.25}
.ar{color:#cfd8e6;font-size:13px}
.byline{color:var(--mut);font-size:12px}
.tags{display:flex;flex-wrap:wrap;gap:6px}
.note{color:var(--mut);font-size:13px;margin:2px 0 0}
.open{display:inline-block;text-align:center;background:var(--gold);color:#1a1400;text-decoration:none;font-weight:800;padding:8px 12px;border-radius:10px;margin-top:6px}
.open.alt{background:#24466b;color:#dbeaff}
footer{color:var(--mut);font-size:13px;margin-top:22px;border-top:1px solid var(--line);padding-top:12px}
a{color:var(--blue)}
@media (max-width:560px){h1{font-size:21px}.stage{height:54vh;min-height:300px}}
'''

VIEWER_JS = r'''
var canvas = document.getElementById('c');
var msgEl = document.getElementById('msg');
var hudEl = document.getElementById('hud');
var infoEl = document.getElementById('info');
var statusEl = document.getElementById('status');
var animSel = document.getElementById('animSel');
var playBtn = document.getElementById('playBtn');
var rotBtn = document.getElementById('rotBtn');
var resetBtn = document.getElementById('resetBtn');
var pickerEl = document.getElementById('picker');
var renderer, scene, camera, controls, mixer, clock, modelRoot, current = -1;
var playing = true, homePos = null, homeTarget = null, CLIPS = [];

function esc(s){return String(s).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}

function boot(){
  renderer = new THREE.WebGLRenderer({canvas: canvas, antialias: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x141a26);
  camera = new THREE.PerspectiveCamera(36, 1, 0.01, 200);
  controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.autoRotateSpeed = 1.6;
  controls.minDistance = 0.3;
  controls.maxDistance = 14;
  scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x2a2f3a, 0.85));
  var key = new THREE.DirectionalLight(0xfff2dd, 2.2);
  key.position.set(2.2, 4.2, 3.2);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.near = 0.5; key.shadow.camera.far = 20;
  key.shadow.camera.left = -3; key.shadow.camera.right = 3;
  key.shadow.camera.top = 4; key.shadow.camera.bottom = -1;
  key.shadow.bias = -0.0005;
  scene.add(key);
  var rim = new THREE.DirectionalLight(0x8fb4ff, 0.7);
  rim.position.set(-3, 2.2, -2.5);
  scene.add(rim);
  var floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({opacity: 0.38}));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  var grid = new THREE.GridHelper(30, 60, 0x33405a, 0x1f2838);
  grid.position.y = 0.001;
  scene.add(grid);
  clock = new THREE.Clock();
  onResize();
  window.addEventListener('resize', onResize);
  animate();
  buildPicker();
  buildGrid();
  load(0);
}

function onResize(){
  var r = canvas.parentElement.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / Math.max(1, r.height);
  camera.updateProjectionMatrix();
}

function buildPicker(){
  pickerEl.innerHTML = '';
  MODELS.forEach(function(m, i){
    var b = document.createElement('button');
    b.className = 'pick';
    b.innerHTML = '<img loading="lazy" src="' + m.img + '" alt=""><span><b>' + esc(m.title) + '</b><small>' + esc(m.ar) + '</small></span>';
    b.onclick = function(){ load(i); window.scrollTo({top:0, behavior:'smooth'}); };
    pickerEl.appendChild(b);
  });
}

function markPicker(i){
  var els = pickerEl.querySelectorAll('.pick');
  for (var j = 0; j < els.length; j++) els[j].classList.toggle('on', j === i);
}

function infoHtml(m){
  return '<b>' + esc(m.title) + '</b> — ' + esc(m.ar) + '<div class="row">'
    + '<span class="tag lic">' + esc(m.lic) + '</span>'
    + '<span class="tag">' + m.tris.toLocaleString('en-US') + ' مثلث</span>'
    + '<span class="tag">' + m.anims + ' أنيميشن</span>'
    + '<span class="tag">' + esc(m.size) + '</span>'
    + '<span class="tag">' + esc(m.author) + '</span></div>'
    + '<div style="margin-top:8px"><a href="' + m.src + '" target="_blank" rel="noopener">المصدر والترخيص</a> · <a href="' + m.file + '" target="_blank" rel="noopener">تنزيل الـGLB</a></div>';
}

function buildGrid(){
  var g = document.getElementById('grid');
  g.innerHTML = '';
  MODELS.forEach(function(m, i){
    var c = document.createElement('div');
    c.className = 'card';
    c.innerHTML = '<div class="thumb"><img loading="lazy" src="' + m.img + '" alt=""><div class="num">#' + m.n + '</div>'
      + (m.pick ? '<div class="pickbadge">PICK</div>' : '') + '</div>'
      + '<div class="cbody"><div class="title">' + esc(m.title) + '</div>'
      + '<div class="ar">' + esc(m.ar) + '</div>'
      + '<div class="byline">' + esc(m.author) + ' · ' + esc(m.catlabel) + '</div>'
      + '<div class="tags"><span class="tag lic">' + esc(m.lic) + '</span>'
      + '<span class="tag">' + m.tris.toLocaleString('en-US') + ' مثلث</span>'
      + '<span class="tag">' + m.anims + ' أنيميشن</span>'
      + '<span class="tag">' + esc(m.size) + '</span></div>'
      + '<div class="note">' + esc(m.note) + '</div>'
      + '<a class="open alt" href="#" data-i="' + i + '">شوفها تتحرك 3D</a>'
      + '<a class="open" href="' + m.file + '" download>تنزيل الـGLB</a>'
      + '<a class="open alt" href="' + m.src + '" target="_blank" rel="noopener">المصدر</a></div>';
    c.querySelector('a[data-i]').onclick = function(e){ e.preventDefault(); load(i); window.scrollTo({top:0, behavior:'smooth'}); };
    g.appendChild(c);
  });
}

function playClip(idx){
  if (!mixer) return;
  var clip = CLIPS[parseInt(idx, 10)];
  if (!clip) return;
  mixer.stopAllAction();
  var a = mixer.clipAction(clip);
  a.reset();
  a.play();
  mixer.timeScale = playing ? 1 : 0;
}

function load(i){
  var m = MODELS[i];
  markPicker(i);
  current = i;
  if (mixer){ mixer.stopAllAction(); mixer = null; }
  if (modelRoot){ scene.remove(modelRoot); modelRoot = null; }
  CLIPS = [];
  animSel.innerHTML = '';
  msgEl.style.display = 'flex';
  msgEl.textContent = 'عم حمّل: ' + m.title + ' …';
  hudEl.textContent = m.title;
  infoEl.innerHTML = infoHtml(m);
  statusEl.textContent = '';
  new THREE.GLTFLoader().load(m.file, function(gltf){
    if (current !== i) return;
    modelRoot = gltf.scene;
    modelRoot.traverse(function(o){
      if (o.isMesh){ o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; }
    });
    scene.add(modelRoot);
    var box = new THREE.Box3().setFromObject(modelRoot);
    var size = new THREE.Vector3(); box.getSize(size);
    var h = Math.max(size.y, 0.01);
    modelRoot.position.x -= (box.min.x + box.max.x) / 2;
    modelRoot.position.z -= (box.min.z + box.max.z) / 2;
    modelRoot.position.y -= box.min.y;
    var box2 = new THREE.Box3().setFromObject(modelRoot);
    var cy = (box2.min.y + box2.max.y) / 2;
    var dist = Math.max(h, size.x * 0.5, size.z * 0.5) * 2.05;
    homeTarget = new THREE.Vector3(0, cy, 0);
    homePos = new THREE.Vector3(dist * 0.22, cy + h * 0.09, dist);
    camera.position.copy(homePos);
    controls.target.copy(homeTarget);
    controls.update();
    mixer = new THREE.AnimationMixer(modelRoot);
    CLIPS = gltf.animations || [];
    CLIPS.forEach(function(c, ci){
      var o = document.createElement('option');
      o.value = String(ci);
      o.textContent = c.name + ' (' + c.duration.toFixed(1) + 'ث)';
      animSel.appendChild(o);
    });
    if (CLIPS.length){
      var pick = 0;
      for (var w = 0; w < m.pref.length; w++){
        var want = m.pref[w];
        var f = -1;
        for (var k = 0; k < CLIPS.length; k++){
          if (CLIPS[k].name === want || CLIPS[k].name.toLowerCase() === want.toLowerCase()){ f = k; break; }
        }
        if (f >= 0){ pick = f; break; }
      }
      animSel.value = String(pick);
      playClip(pick);
      statusEl.textContent = CLIPS.length + ' أنيميشن';
    } else {
      animSel.innerHTML = '<option>بلا أنيميشن (مجسم ساكن)</option>';
      statusEl.textContent = 'بلا أنيميشن — مجسم ساكن';
      msgEl.style.display = 'none';
    }
  }, function(ev){
    if (ev && ev.total) msgEl.textContent = 'عم حمّل: ' + Math.round(ev.loaded / ev.total * 100) + '%';
  }, function(err){
    if (current !== i) return;
    console.error(err);
    msgEl.style.display = 'flex';
    msgEl.textContent = 'ما تحمّل الملف: ' + m.file;
    statusEl.textContent = 'فشل التحميل';
  });
}

animSel.addEventListener('change', function(){ playClip(animSel.value); });
playBtn.onclick = function(){
  playing = !playing;
  playBtn.classList.toggle('on', !playing);
  playBtn.textContent = playing ? 'إيقاف' : 'تشغيل';
  if (mixer) mixer.timeScale = playing ? 1 : 0;
};
rotBtn.onclick = function(){
  controls.autoRotate = !controls.autoRotate;
  rotBtn.classList.toggle('on', controls.autoRotate);
};
resetBtn.onclick = function(){
  if (homePos){ camera.position.copy(homePos); controls.target.copy(homeTarget); controls.update(); }
};
function animate(){
  requestAnimationFrame(animate);
  var dt = clock.getDelta();
  if (mixer) mixer.update(dt);
  if (controls) controls.update();
  if (renderer) renderer.render(scene, camera);
}
boot();
'''


def build():
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))
    st_path = os.path.join(HERE, 'stats.json')
    stats = json.load(open(st_path, encoding='utf-8')) if os.path.exists(st_path) else {}
    items = []
    for it in man['items']:
        n = it['n']
        s = stats.get(str(n), {})
        ok = s.get('ok')
        img = 'img/%02d.jpg' % n
        if not ok or not os.path.exists(os.path.join(HERE, img)):
            print('skip (not built):', n, it.get('key'))
            continue
        names = s.get('anim_names') or []
        pref = [x for x in PREF_ORDER if x in names]
        if not pref and names:
            pref = names[:1]
        d = dict(it)
        d['tris'] = s.get('tris', 0)
        d['animations'] = s.get('anims', 0)
        d['anim_names'] = names
        d['glb'] = s.get('size_mb', 0)
        d['img'] = img
        d['local'] = img
        d['file'] = 'models/%02d.glb' % n
        d['pref'] = pref
        d['view'] = './'
        d['linklabel'] = 'فتح على ' + (it.get('author') or '')
        items.append(d)
    items.sort(key=lambda x: x['n'])
    picks = [x for x in items if x.get('pick')]
    cnt = len(items)

    data = dict(date=man.get('date', '2026-12-27'), count=cnt,
                source='vinish.dev / gobkit.com / mint.gg', items=items)
    json.dump(data, open(os.path.join(HERE, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    js_models = []
    for m in items:
        js_models.append(dict(n=m['n'], file=m['file'], img=m['img'], title=m['title'], ar=m['ar'],
                              author=m['author'], lic=m['license'], tris=m['tris'], anims=m['animations'],
                              size=('%s MB' % m['glb']), pref=m['pref'], src=m.get('source', m.get('url', '')),
                              catlabel=m.get('catlabel', ''), note=m.get('note', ''), pick=bool(m.get('pick'))))
    models_js = json.dumps(js_models, ensure_ascii=False)

    pick_html = ''.join(
        "<div class='pick'><b>#%d %s</b><small>%s</small></div>" % (m['n'], m['title'], m['ar']) for m in picks)
    grid_src_lines = []
    for m in items:
        grid_src_lines.append("<li><b>#%d %s</b> — %s — %s — <a href='%s' target='_blank' rel='noopener'>%s</a></li>" % (
            m['n'], m['title'], m['author'], m['license'], m.get('source', ''), m.get('source', '')))

    html = """<!doctype html>
<html lang='ar' dir='rtl'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>معرض /chars3/ — شخصيات كرتونية 3D من منصّات بديلة</title>
<style>%s</style>
</head>
<body>
<div class='wrap'>
  <h1>معرض /chars3/ — ٨ شخصيات كرتونية من منصّات بديلة (مو Sketchfab)</h1>
  <p class='sub'>%d شخصية مرخّصة للاستخدام التجاري (CC BY 4.0 / CC0)، تنزيل مباشر بلا تسجيل دخول — اضغط على أي شخصية وشوفها تتحرك بالأنيميشن الحقيقية. الصور رندر برمجي من نفس ملفات الـGLB.</p>

  <div class='picker' id='picker'></div>

  <div class='stage'>
    <canvas id='c'></canvas>
    <div class='hud' id='hud'>…</div>
    <div class='msg' id='msg'>اختر شخصية</div>
  </div>

  <div class='controls'>
    <label>الأنيميشن <select id='animSel'></select></label>
    <button id='playBtn'>إيقاف</button>
    <button id='rotBtn'>دوران تلقائي</button>
    <button id='resetBtn'>إعادة الكاميرا</button>
    <span id='status'></span>
  </div>

  <div class='info' id='info'></div>

  <div class='box'>
    <b>أفضل اختياراتي</b> (نفس أسلوب الكرتون الكبير): %s
  </div>

  <div class='grid' id='grid'></div>

  <div class='box'>
    <b>المصادر والرخص</b>
    <ul>%s</ul>
    <div style='margin-top:8px;font-size:13px;color:#9aa7b8'>لرخص CC BY 4.0 لازم ذكر المؤلف: «اسم الشخصية» by vinish.dev — https://vinish.dev/free-3d-models/ — CC BY 4.0. تفاصيل كل واحدة بـ CREDITS.md.</div>
  </div>

  <div class='box'>
    <b>المنصّات اللي انفحصت وشو طلع منها</b>
    <ul>
      <li><b>vinish.dev</b> — الشخصيات الكرتونية (Cartoon People 12، Monsters 12، Casual People 12، Workers 12) — CC BY 4.0، روابط GLB مباشرة، بلا حساب — أحسن جودة لقيتها.</li>
      <li><b>gobkit.com</b> — ٤٥٣ مجسم CC0، ٤١٢ منهم بريج وأنيميشن — تنزيل مباشر بلا حساب — Low-Poly (أقل تفصيل).</li>
      <li><b>mint.gg</b> — ١١٨ شخصية كرتونية CC0 بدون تسجيل — بس ساكنة (بلا ريج/أنيميشن).</li>
      <li><b>Poly Pizza</b> — CC0/CC BY، بس التنزيل بدّه تسجيل دخول.</li>
      <li><b>Cults3D / MyMiniFactory / Thangs</b> — ملفات طباعة 3D (STL) ساكنة مو شخصيات متحركة، ورخصها كثير منها NC.</li>
      <li><b>Open3DModel</b> — رخصته «Personal or Education» (ممنوعة تجارياً) وملفات Maya قديمة.</li>
      <li><b>Free3D / CGTrader free / Clara.io / BlenderKit</b> — بدّها حساب أو رخصة استخدام شخصي، مو CC.</li>
      <li><b>مرايا Sketchfab</b> — مش قانونية، ما استعملتها.</li>
    </ul>
  </div>

  <footer>المعرض: https://samskatim-dev.github.io/chars/chars3/ · البيانات بـ <a href='data.json'>data.json</a> · الشيت: <a href='sheet.jpg'>sheet.jpg</a> · تجهيز: نامي — ٢٧/١٢/٢٠٢٦.</footer>
</div>

<script src='../chars2/lib/three.min.js'></script>
<script src='../chars2/lib/GLTFLoader.js'></script>
<script src='../chars2/lib/OrbitControls.js'></script>
<script>
var MODELS = %s;
%s
</script>
</body>
</html>
""" % (CSS, cnt, pick_html, ''.join(grid_src_lines), models_js, VIEWER_JS)
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html)

    lines = ['# CREDITS — /chars3/ (%d شخصية)' % cnt, '',
             'كل الشخصيات مرخّصة للاستخدام التجاري. CC BY 4.0 لازم ذكر المؤلف، CC0 بلا ذكر.', '',
             '| # | الاسم | المؤلف | الرخصة | المصدر | مثلثات | أنيميشن | حجم |', '|---|---|---|---|---|---|---|---|']
    for m in items:
        lines.append('| %d | %s | %s | %s | %s | %s | %s | %s MB |' % (
            m['n'], m['title'], m['author'], m['license'], m.get('source', ''),
            format(m['tris'], ','), m['animations'], m['glb']))
    lines += ['', '## سطر الذكر (CC BY 4.0)', '']
    for m in items:
        if 'CC BY' in (m.get('license') or ''):
            lines.append('- "%s" by %s (%s), CC BY 4.0' % (m['title'], m['author'], m.get('source', '')))
    lines += ['', '## روابط التنزيل المباشرة (بلا تسجيل دخول)', '']
    for m in items:
        lines.append('- %d %s: %s' % (m['n'], m['title'], m.get('url', '')))
    lines += ['', '## الأنيميشنات', '']
    for m in items:
        lines.append('- %d %s: %s' % (m['n'], m['title'], ', '.join(m.get('anim_names') or [])))
    open(os.path.join(HERE, 'CREDITS.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    readme = ['# chars3 — %d شخصية كرتونية 3D من منصّات بديلة (٢٧/١٢/٢٠٢٦)' % cnt, '',
              'معرض حيّ بـthree.js + تنزيل مباشر: https://samskatim-dev.github.io/chars/chars3/', '',
              '- `index.html` — المعرض (عارض 3D + بطاقات). يقرأ `../chars2/lib/` للـthree.js.',
              '- `data.json` — بيانات الشخصيات (نفس صيغة المعرض الرئيسي).',
              '- `models/NN.glb` — الملفات نفسها (تنزيل مباشر).',
              '- `img/NN.jpg` — رندر برمجي من ملفات الـGLB.',
              '- `sheet.jpg` — شيت الصور.',
              '- `manifest.json` + `build.py` + `make_page.py` — التنزيل والقياس والرندر وبناء الصفحة (تشغّلها .github/workflows/chars3-build.yml).',
              '- `CREDITS.md` — المؤلف والرخصة والذكر المطلوب.', '']
    open(os.path.join(HERE, 'README.md'), 'w', encoding='utf-8').write('\n'.join(readme))
    print('built page for', cnt, 'items')


if __name__ == '__main__':
    build()
