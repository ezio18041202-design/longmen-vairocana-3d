# 龙门石窟 · 奉先寺卢舍那大佛 1:1 摩崖数字博物馆

> **在线交互式 3D 游览**：https://ezio18041202-design.github.io/longmen-vairocana-3d/

![奉先寺石阶仰望全景](assets/hero_01_present_panorama.jpg)

## 核心重制理念（V3 摩崖浮雕与真实崖壁版）

舍弃了早期纯数学公式硬捏的简陋胁侍人偶、球状假树与浮夸亮漆，将全部精度聚焦于**“卢舍那大佛主尊高浮雕 + 真实层理龙门石灰岩崖壁 + 1:1 参数化 CAD 建筑基座”**：

1. **高精度实景光度深度置换高浮雕（Blender 5.3 + Python Photometric Pipeline）**
   - 基于高清正交实景参考图严格像素标定盛唐解剖比例（通高 **17.14 m**、头高 **4.00 m**、耳长 **1.90 m**、结跏趺坐双膝出崖体量达 **2.5 m**），经多尺度去色斑光度起伏提取与 16-bit 物理米制深度场标定，生成 2K 物理尺度法线/AO/粗糙度贴图与尖拱形背光高浮雕网格。
   - 侧壁结合世界空间三平面石灰岩防拉伸混合，45° 斜侧视下依然保持厚重连贯的摩崖石刻体量。
2. **真实层理龙门鲕粒灰岩崖壁**
   - 34.0 m × 38.7 m 马蹄形露天大龛采用无缝 2K 龙门风化石灰岩层理 PBR 材质与 3D 岩层起伏构建，主尊尖拱背光自然嵌入崖壁石龛，两壁保留唐代木构“九间房”梁孔遗迹。
3. **1:1 OpenCASCADE 参数化 CAD 建筑构件（Build123d）**
   - 八角束腰须弥座与 48 瓣双层仰莲座（`4.24 m`）、奉先寺庭院石阶（24 级）、望柱栏板、石供案香炉及 4.76 m《大卢舍那像龛记》唐碑均为经过 B-Rep 拓扑校验的 1:1 工程级 CAD 实体（提供 `.STEP.zip` 与 `.DXF` 工程蓝图下载）。
4. **克制古朴的 675 CE 盛唐矿物彩绘残迹对照**
   - 在线 WebGL 游览支持实时滑块在「现存风化石灰岩原貌」与「克制哑光盛唐矿物彩绘残迹（朱砂袈裟、石青水波发髻、哑光贴金遗痕）」之间逐像素平滑过渡。

## Blender 5.3 Cycles 光追摄影集

| 4.00 m 盛唐法相特写 | 675 CE 盛唐矿物彩绘残迹 |
| :---: | :---: |
| ![盛唐法相特写](assets/hero_02_present_face_portrait.jpg) | ![盛唐矿物彩绘残迹](assets/hero_03_tang675_polychrome.jpg) |

| 45° 侧视高浮雕纵深检视 | 1:1 OpenCASCADE CAD 测绘蓝图 |
| :---: | :---: |
| ![侧视高浮雕纵深](assets/hero_04_amphitheater_aerial.jpg) | ![CAD测绘蓝图](cad/exports/fengxian_temple_blueprint_1to1.png) |

## 目录结构

- `index.html` — Three.js + Draco WebGL 1:1 数字博物馆交互游览前端
- `assets/longmen_fengxian_1to1.glb` — Draco 压缩 1:1 全景 3D 模型（~11.2 MB）
- `assets/tex_vairocana_*_2k.jpg` / `tex_cliff_limestone_*_2k.jpg` — 2K 校准 PBR 与盛唐彩绘贴图
- `cad/longmen_fengxian_cad.py` & `cad/exports/` — Build123d OpenCASCADE 1:1 参数化建筑模型与 `.STEP`/`.DXF` 导出
- `scripts/build_relief_maps.py` — 光度深度标定、法线/AO 与矿物彩绘生成管线
- `blender/build_relief_master_scene.py` & `export_relief_and_final_heroes.py` — Blender 5.3 建模、AgX Cycles 渲染与 Draco GLB 导出脚本
