# 龙门石窟 · 奉先寺卢舍那大佛 1:1 三维数字复原与交互式游览

> **在线 3D 交互式实景游览（GitHub Pages）：**  
> 👉 **https://ezio18041202-design.github.io/longmen-vairocana-3d/**

本项目基于龙门石窟研究院公开考古测绘尺寸，采用 **Build123d（OpenCASCADE 参数化 B-Rep CAD）** 与 **Blender 5.3（高精度雕塑造型 + Cycles PBR 材质烘焙）** 联合构建，以 **1:1 真实米制尺度** 数字还原了唐代奉先寺（大卢舍那像龛，公元 672–675 年）主尊卢舍那大佛及八尊胁侍群像，并发布为基于 Three.js 的在线 3D 游览网页。

![奉先寺全景 Cycles 渲染](./assets/hero_01_present_panorama.jpg)

---

## 核心特色与 1:1 考古测绘基准

| 项目 | 真实考古测绘尺度 | 工程实现方式 |
| :--- | :--- | :--- |
| **卢舍那大佛通高** | **17.14 m**（座底至肉髻顶） | Blender 5.3 解析雕塑 + OpenCASCADE 莲座精准校准 |
| **大佛头高 / 耳长** | **4.00 m / 1.90 m** | 高唐丰颐法相、弯眉微垂目、含笑微唇、波状水纹高发髻、三道纹 |
| **八角束腰仰覆莲座** | **高 4.24 m**（双层 40 瓣仰莲） | Build123d OpenCASCADE 参数化实体建模（`.STEP` + `.STL`） |
| **奉先寺大像龛规模** | **南北宽 34.0 m × 进深 38.7 m** | 马蹄形露天崖龛、24 级东向石阶、石栏板与“九间房”梁孔阵列 |
| **奉先寺九尊群像** | 迦叶/阿难 `10.65 m`、二菩萨 `13.30 m`、二天王 `10.50 m`、二力士 `10.30 m` | 全部 8 尊胁侍依真实方位环列，含多闻天王手托宝塔与脚踏夜叉 |
| **双时代复原对比** | 现存沧桑原貌 ↔ 公元 675 年盛唐彩绘贴金 | 网页实时滑块无缝切换 2022 考古实证之贴金面相、朱砂袈裟、石青发髻、琉璃眼珠与补全佛手 |

---

## 视觉效果预览（Blender 5.3 Cycles 渲染）

| 卢舍那大佛法相特写 | 公元 675 年盛唐彩绘贴金复原 |
| :---: | :---: |
| ![法相特写](./assets/hero_02_present_face_portrait.jpg) | ![盛唐彩绘贴金复原](./assets/hero_03_tang675_polychrome.jpg) |

| 奉先寺全景鸟瞰（含 1.75 m 游客参照） | 1:1 参数化 CAD 测绘蓝图 |
| :---: | :---: |
| ![全景鸟瞰](./assets/hero_04_amphitheater_aerial.jpg) | ![CAD 测绘蓝图](./cad/exports/fengxian_temple_blueprint_1to1.png) |

---

## 在线 3D 游览功能

- **8 个精选文物导览机位**：石阶仰望、庄严法相特写、水波高髻与 1.9 m 垂耳、通肩袈裟衣纹、八角仰覆莲座、七化佛火焰背光、九尊群像与“九间房”梁孔、东坡石阶鸟瞰。
- **1.75 m 真实人眼第一人称漫游**：支持 `WASD` / 方向键沿 24 级石阶拾级而上步入奉先寺平台，体验 17.14 m 巨像扑面而来的压迫感与慈悲感。
- **千年沧桑 ↔ 盛唐复原实时滑块**：一键切换现存风化石雕断臂原貌与公元 675 年盛唐贴金彩绘 + 补全施无畏/与愿印佛手复原层。
- **伊水四时光影**：模拟龙门西山朝东地理方位，支持伊河晨曦、盛唐正午、龙门夕照与夜间石窟照明实时切换。
- **CAD 工程检视**：内置 1:1 测绘标尺、1.75 m 游客参照模型、CAD 线框透视及 2D 工程蓝图在线查看与 `.STEP` / `.DXF` 下载。

---

## 仓库目录结构

```text
longmen-vairocana-3d/
├── index.html                                    # Three.js 1:1 交互式实景游览网页（GitHub Pages 入口）
├── assets/
│   ├── longmen_fengxian_1to1.glb                 # 面向 WebGL 优化的全景 PBR 三维模型
│   ├── tex_vairocana_tang675_2k.jpg              # 盛唐 675 CE 彩绘贴金烘焙贴图
│   └── hero_01..04_*.jpg                         # Blender Cycles 高清渲染图
├── cad/
│   ├── longmen_fengxian_cad.py                   # Build123d (OpenCASCADE) 1:1 参数化 CAD 源码
│   ├── generate_blueprint_dxf.py                 # 1:1 建筑平立面蓝图生成器
│   └── exports/
│       ├── longmen_fengxian_architecture_1to1.step   # ISO 10303-21 实体 B-Rep CAD 文件
│       ├── fengxian_temple_blueprint_1to1.dxf        # AutoCAD / LibreCAD 兼容 2D 工程图
│       └── fengxian_temple_blueprint_1to1.png        # 1:1 测绘蓝图预览图
└── blender/
    ├── build_01_vairocana_hero.py                # 卢舍那大佛主尊高精度建模脚本
    ├── build_02_fengxian_scene.py                # 火焰背光、八尊胁侍与奉先寺崖壁脚本
    └── build_03_materials_renders_export.py      # 石灰岩/盛唐贴金材质、烘焙与 GLB 导出脚本
```

*注：本模型系基于龙门石窟研究院公开考古测绘尺寸进行的开源参数化 CAD + Blender 艺术数字复原创作，旨在传播盛唐石窟造像艺术之美。*
