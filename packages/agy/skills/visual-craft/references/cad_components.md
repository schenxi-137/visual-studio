# Visual Craft v3.3 CAD 工程制图微组件库（GB/T 4457 & ISO 128）

当绘制**硬件封装剖面、传感器机械结构、实验室/车间平面布置、冷库/机房剖面、PCB 结构尺寸**等工科配图时，使用本制图语法可彻底消除“扁平科普插画 / AI 生成感”，达到 AutoCAD / SolidWorks 工程图规范。

---

## 1. 线型与线宽纪律（GB/T 17450）

| 线型用途 | 颜色 | 线宽 | `stroke-dasharray` |
| :--- | :--- | :--- | :--- |
| 可见轮廓线（粗实线） | `#111827` | `1.8px` | 无（实线） |
| 内部细节 / 剖面线 / 尺寸线（细实线） | `#374151` / `#1E3A5F` | `0.8–0.9px` | 无（实线） |
| 不可见轮廓线（细虚线） | `#4B5563` | `0.9px` | `5 3` |
| 轴线 / 对称中心线（细点画线） | `#991B1B` 或 `#4B5563` | `0.75px` | `16 3 2.5 3` |
| 剖切面线（`A—A`） | `#111827` | 两端 `2.4px` / 中段 `0.9px` | `12 3 2 3` |

---

## 2. 六种标准剖面填充（`<pattern>` Hatch）

在 HTML 中引入 `<script src="../scripts/cad_drafting.js"></script>` 后，调用 `VisualCAD.ensureDefs('#cad-svg')` 即可直接在任何 `<rect>` / `<polygon>` / `<path>` 上使用以下 6 种工程剖面填充：

| Pattern ID | 材质含义 | 视觉特征 |
| :--- | :--- | :--- |
| `url(#cad-hatch-metal-45)` | 金属主体（铝合金/不锈钢壳体） | 45° 细实斜线 |
| `url(#cad-hatch-metal-135)` | 相邻金属配合件（端盖/法兰） | -45° 反向斜线（与主体清晰区分） |
| `url(#cad-hatch-cross)` | 保温/绝热层（VIP/聚氨酯/复合材） | 45° 交叉网纹 |
| `url(#cad-hatch-polymer)` | 橡胶/硅胶密封圈/高分子垫片 | 45° 双平行线 |
| `url(#cad-hatch-concrete)` | 混凝土/建筑墙体/地基 | 砂石三角与点阵 |
| `url(#cad-hatch-pcb)` | FR-4 印制电路板基材 | 淡蓝灰斜线纹 |

---

## 3. `VisualCAD` 程序化标注 API（`scripts/cad_drafting.js`）

```html
<script src="../scripts/cad_drafting.js"></script>
<script>
const svg = '#cad-svg';
VisualCAD.ensureDefs(svg);

// 1. 工程尺寸标注线（side: 'above'|'below'|'left'|'right'，自动画 3px 留隙尺寸界线 + 6px 出头 + 3:1 窄箭头 + 公差文本）
VisualCAD.drawDimension(svg, 118, 142, 358, 142, '160 ±0.2', { side: 'above', offset: 54 });
VisualCAD.drawDimension(svg, 118, 142, 118, 292, '100 ±0.15', { side: 'left', offset: 38, rotateVertical: true });

// 2. 机械中心点画线（— · —，自动两端延伸 8px）
VisualCAD.drawCenterline(svg, 112, 217, 364, 217);

// 3. A—A 剖切面标记（加粗端线 + 投射方向箭头 + 字母）
VisualCAD.drawSectionLine(svg, 238, 120, 238, 326, 'A', { arrowDir: 1 });

// 4. ISO 128 折线引出标注（圆点锚定 + 水平搁架 + 主副文本）
VisualCAD.drawLeader(svg, 620, 155, 566, 108, '① 硅胶 O 型圈', 'IP67 压缩量 22%', { align: 'left', shelf: 70 });

// 5. 工程比例尺、GB/T 第一角投影符号（机械图）与指北针（建筑/平面图）
VisualCAD.drawScaleBar(svg, 54, 420, 150, '100 mm', 4, { midLabel: '50' });
VisualCAD.drawProjectionSymbol(svg, 982, 54, 28, { angle: 'first' });
VisualCAD.drawNorthArrow(svg, 985, 76, 22); // 仅建筑/平面布置图使用
</script>
```

---

## 4. 配套模板

完整可直接改写的双视图（主视图 + `A—A` 剖视图 + 公差尺寸 + 比例尺 + 工程图标题栏）样板见：
- `templates/09_cad_engineering_blueprint.html`
- 支持 `render_visual.py --bare` 一键剥离顶部标题与右下角图签，直接嵌入学位论文/专利附图。
