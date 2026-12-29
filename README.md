# 龙门石窟 · 奉先寺卢舍那大佛 1:1 精雕数字博物馆

> **在线 3D 实景交互式游览（GitHub Pages）：**  
> 👉 **https://ezio18041202-design.github.io/longmen-vairocana-3d/**

本项目基于龙门石窟研究院公开考古测绘尺寸与 2022 年奉先寺大修彩绘贴金考古发现，采用 **Build123d（OpenCASCADE 参数化 B-Rep CAD）** 与 **Blender 5.3（高解析度雕刻 + Cycles 2K PBR 材质烘焙）** 联合构建，以 **1:1 真实米制尺度** 完整复原唐代奉先寺（大卢舍那像龛，公元 672–675 年）露天摩崖群像，打造可在线漫游的 Three.js 数字博物馆。

![奉先寺现存原貌全景 Cycles 渲染](./assets/hero_01_present_panorama.jpg)

---

## 精雕版核心升级与 1:1 考古测绘基准

| 项目 | 真实考古测绘尺度 | 工程与艺术实现 |
| :--- | :--- | :--- |
| **卢舍那大佛主尊** | **通高 17.14 m / 头高 4.00 m / 耳长 1.90 m** | 77,000+ 四边形面部精雕：深雕水波状高发髻与螺旋肉髻、弯眉如月、重睑微垂目、含笑微唇、颈部三道纹、通肩大衣阶梯式流水衣纹、3D 胸前蝴蝶结系带与结跏趺坐双膝 |
| **盛唐彩绘贴金复原** | **公元 675 年初成原貌（2022 考古实证）** | 逐顶点解剖分区遮罩（无生硬水平截断）：朱砂通肩袈裟覆双肩与广袖、石青水波发髻贴合发际、石绿僧祇支系带、贴金面相与补全施无畏/与愿印佛手、暗绿琉璃眼珠 |
| **八角束腰 48 瓣莲座** | **高 4.24 m**（覆莲叠涩 + 束腰双龛 + 48 瓣仰莲） | Build123d OpenCASCADE 水密 B-Rep 实体（`.STEP` + `.DXF`）：双层重瓣凸雕内蕊仰莲、八角角柱与双联浮雕龛 |
| **唐代华美背光浮雕** | **高 19.8 m** | 24 瓣带中脉重瓣莲花头光、连续扫掠忍冬卷草浮雕、7 尊尖拱龛坐化佛、一对凌空飘带唐代飞天及双层流云火焰纹 |
| **奉先寺八尊胁侍群像** | 迦叶/阿难 `10.65 m` · 二菩萨 `13.30 m` · 二天王 `10.50 m` · 二力士 `10.30 m` | 逐尊独立精雕（非平滑人偶）：老成迦叶与少年阿难合十礼佛、五叶宝冠菩萨佩璎珞玉环与飘带、明光铠多闻天王手托五层飞檐宝塔脚踏夜叉、袒胸金刚力士紧握金刚拳 |
| **奉先寺崖壁与人文遗迹** | **南北宽 34.0 m × 进深 38.7 m** | 真实 3D 层理喀斯特石灰岩崖壁、唐代“九间房”梁孔与石质单头拱、14 座崖壁小佛龛、《大卢舍那像龛记》唐碑、石供案香炉、莲瓣望柱栏板与西山古柏 |

---

## Blender 5.3 Cycles 光线追踪高清效果

| 卢舍那大佛 4.00 m 法相特写 | 公元 675 年盛唐彩绘贴金复原 |
| :---: | :---: |
| ![法相特写](./assets/hero_02_present_face_portrait.jpg) | ![盛唐彩绘贴金复原](./assets/hero_03_tang675_polychrome.jpg) |

| 奉先寺全景鸟瞰（含唐碑、供案与 1.75 m 游客参照） | 1:1 参数化 CAD 测绘蓝图 |
| :---: | :---: |
| ![全景鸟瞰](./assets/hero_04_amphitheater_aerial.jpg) | ![CAD 测绘蓝图](./cad/exports/fengxian_temple_blueprint_1to1.png) |

---

## 在线 3D 数字博物馆功能

- **逐像素双贴图年代滑块**：`2026 现存风化石灰岩原貌 ↔ 675 CE 盛唐彩绘贴金复原` 实时渐变，同时逐像素切换贴金金属质感与矿物质颜料哑光质感，并可一键切换 **盛唐广袖佛手复原层**。
- **8 个精选文物导览机位 + 3D 可点击文物标注点**：点击场景中的金色标注点即可平滑飞镜至法相、垂耳、胸前系带、48 瓣莲座、七化佛飞天背光、托塔多闻天王与《大卢舍那像龛记》唐碑。
- **1.75 m 人眼第一人称漫游（`WASD` / 方向键）**：沿着 24 级东向石阶步入奉先寺平台，感受古刹袅袅香烟与 17.14 m 巨像的震撼尺度。
- **伊水四时光影 + 数字考古检视**：支持伊河晨曦、盛唐正午、龙门夕照与夜间石窟实景照明；内置 1:1 测绘标尺、1.75 m 游客比例参照、CAD 网格透视、2D CAD 蓝图与 Cycles 摄影集弹窗。

---

## 仓库目录结构

```text
longmen-vairocana-3d/
├── index.html                                    # Three.js 1:1 精雕数字博物馆网页（GitHub Pages 入口）
├── assets/
│   ├── longmen_fengxian_1to1.glb                 # 面向 WebGL 优化的 1:1 全景 2K PBR 三维模型
│   ├── tex_vairocana_tang675_2k.jpg              # 盛唐 675 CE 逐分区彩绘贴金 2K 烘焙贴图
│   ├── tex_vairocana_tang_mr_2k.jpg              # 盛唐贴金金属度 / 粗糙度逐像素遮罩贴图
│   └── hero_01..04_*.jpg                         # Blender 5.3 Cycles 光线追踪高清摄影集
├── cad/
│   ├── longmen_fengxian_cad.py                   # Build123d (OpenCASCADE) 1:1 参数化 CAD 源码
│   ├── generate_blueprint_dxf.py                 # 1:1 建筑平立面蓝图生成器
│   └── exports/
│       ├── longmen_fengxian_architecture_1to1.step.zip # ISO 10303-21 实体 B-Rep CAD 压缩包
│       ├── fengxian_temple_blueprint_1to1.dxf        # AutoCAD / LibreCAD 兼容 2D 工程图
│       └── fengxian_temple_blueprint_1to1.png        # 1:1 测绘蓝图预览图
└── blender/
    ├── build_01_vairocana_hero.py                # 卢舍那大佛主尊 77K 面精雕与分区遮罩脚本
    ├── build_02a_mandorla_and_attendants.py      # 飞天忍冬火焰背光与八尊胁侍精雕脚本
    ├── build_02b_living_cliff_and_environment.py # 层理喀斯特崖壁、14 座小佛龛与龙门古柏脚本
    └── build_03_materials_renders_export.py      # 鲕粒灰岩/盛唐贴金着色、2K 烘焙与 GLB 导出脚本
```
