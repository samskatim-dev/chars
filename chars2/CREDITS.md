# CREDITS — /chars2/ (٩ شخصيات CC0)

كل المجسمات تحت رخصة **CC0 1.0 Universal** — استخدام تجاري وحر بلا ذكر (الذكر مستحسن).
المصادر مباشرة وبلا تسجيل دخول، والتنزيل يعيد نفسه من `assets.json` عبر `sync.py` (GitHub Action).

| # | الاسم | المؤلف | الرخصة | المصدر | مثلثات | أنيميشن | حجم |
|---|-------|--------|--------|--------|--------|---------|-----|
| 31 | KayKit Adventurers — Knight | Kay Lousberg | CC0 1.0 | https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 | 6,952 | 76 | 3.5 MB |
| 32 | KayKit Adventurers — Mage | Kay Lousberg | CC0 1.0 | https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 | 5,683 | 76 | 3.4 MB |
| 33 | KayKit Adventurers — Rogue | Kay Lousberg | CC0 1.0 | https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 | 6,377 | 76 | 3.4 MB |
| 34 | KayKit Adventurers — Barbarian | Kay Lousberg | CC0 1.0 | https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 | 6,543 | 76 | 3.4 MB |
| 35 | Character Female A (Kenney Mini Characters) | Kenney | CC0 1.0 | https://app.cinevva.com/game-assets/free-3d-character-models | 876 | 32 | 0.27 MB |
| 36 | RobotExpressive | Tomás Laulhé (تعديل Don McCurdy) | CC0 1.0 | https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/RobotExpressive | 3,237 | 14 | 0.44 MB |
| 37 | Animated Knight | Quaternius | CC0 1.0 | https://quaternius.com/packs/knightcharacter.html | 956 | 12 | 0.24 MB |
| 38 | Characters Lis (Zombie Apocalypse kit) | Quaternius | CC0 1.0 | https://app.cinevva.com/game-assets/free-3d-character-models | 25,855 | 20 | 1.4 MB |
| 39 | Characters Sam (Zombie Apocalypse kit) | Quaternius | CC0 1.0 | https://app.cinevva.com/game-assets/free-3d-character-models | 28,105 | 20 | 1.4 MB |

## روابط التنزيل المباشرة (كما في assets.json)

- 31: https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/main/addons/kaykit_character_pack_adventures/Characters/gltf/Knight.glb
- 32: https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/main/addons/kaykit_character_pack_adventures/Characters/gltf/Mage.glb
- 33: https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/main/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb
- 34: https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/main/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb
- 35: https://app.cinevva.com/guides/character-workflow/character-female-a-complete.glb
- 36: https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/RobotExpressive/RobotExpressive.glb
- 37: https://screenrove.com/assets/files/quaternius-animated-knight/knight-character-animated-knight-quaternius.glb
- 38: https://cdn.cinevva.com/assets/packs/quaternius/zombie-apocalypse-kit/Characters_Lis.glb
- 39: https://cdn.cinevva.com/assets/packs/quaternius/zombie-apocalypse-kit/Characters_Sam.glb

## مكتبات

- three.js r147 (MIT) — https://unpkg.com/three@0.147.0/ — `lib/three.min.js`, `lib/GLTFLoader.js`, `lib/OrbitControls.js`

## لقطات المعاينة

- `img/31.jpg` … `img/39.jpg` و `sheet.jpg` — رندر برمجي (بايثون) من نفس ملفات الـGLB في وضع T-Pose، مش لقطة WebGL.
- الصور مرفوعة كأصول في Release `chars2-v1` بالريبو ثم ينزّلها الـAction إلى `chars2/img/` و `chars/`.

## أخذنا بالحسبان وما استعملناه

- Sketchfab: الـAPI راجع 504 (Gateway Time-out) بتاريخ ٢٧/١٢/٢٠٢٦ — الصفحات تفتح بس التنزيل بدّه تسجيل دخول، فتنزيل #2 و#6 و#16 من Sketchfab ما كمّل.
- Quaternius Ultimate Animated Characters (Casual Female/Male, Knight Male) من Cinevva: تصدير three r183 طلع بألوان شبه سودا (Skin baseColor 0.013) — ما ضفناهم.
- Khronos CesiumMan (CC-BY 4.0): واقعي مش كرتوني — ما ضفناه.
- Kinemiq Free Animations (CC0) و KayKit Rogue/Barbarian… المتوفرة زيادة: الأربعة KayKit بالمجلد هون + Kinemiq مانيكان + ٣٥ أنيميشن محفوظين بـtmp/chars2/kinemiq_glb.zip إذا بدّنا حركات إضافية.
