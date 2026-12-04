# 形象缩小（PiP）→ 镜头推进（Punch-In / Push-In）运镜配方库

本手册提供可直接复制进 HyperFrames 工程的 **Seek-Safe GSAP 运镜状态机配方**，专门解决真人口播中最核心的动态景别需求：**全屏建立信任 → 形象顺滑缩小成高级圆角画中画/分屏让位给组件 → 讲完重点顺滑推进回特写定调**。

---

## 一、DOM 结构宪法（严禁踩坑）

永远把 `<video>` 包在一层**不带 `data-start` 的视觉容器 `#video-wrap`** 内，所有缩放、位移、圆角、阴影、裁切都动画在 `#video-wrap`（或内层 `#video-crop`）上：

```html
<!-- 正确：timing 只放在 <video> 上，几何变换只放在无 data-start 的容器上 -->
<div id="stage" style="position:relative; width:100%; height:100%; overflow:hidden; background:#0F1115;">
  <!-- 底层背景舞台（当人物缩小时露出的高级美术馆/深色网格背景） -->
  <div id="bg-stage" style="position:absolute; inset:0; z-index:1;"></div>

  <!-- 真人形象容器：由 GSAP 控制 scale / x / y / borderRadius / boxShadow -->
  <div id="video-wrap" style="position:absolute; inset:0; z-index:10; overflow:hidden; will-change:transform;">
    <video
      id="main-speaker"
      class="clip"
      src="assets/input-video.mp4"
      data-start="0"
      data-duration="60"
      data-has-audio="true"
      style="width:100%; height:100%; object-fit:cover; object-position:50% 25%;">
    </video>
  </div>

  <!-- 动效组件层（卡片、图表、UI 弹窗等） -->
  <div id="graphics-layer" style="position:absolute; inset:0; z-index:20; pointer-events:none;"></div>
</div>
```

> **防坑提示**：
> - `object-position: 50% 25%` 锁死人像上半身与眼睛在视觉黄金区，缩放时绝不切头。
> - 严禁给 `#video-wrap` 写 CSS `transform`，否则与 GSAP 冲突触发 `gsap_css_transform_conflict` 报错。
> - 严禁动画 `width` / `height` / `top` / `left`，全部用 `scale` / `x` / `y` / `borderRadius` / `clipPath`。

---

## 二、四大招牌运镜状态机代码（Seek-Safe GSAP）

### 配方 A：全屏口播 → 形象缩小成右下角圆角 PiP → 推进回近景特写（核心王牌）
适用于：讲到数据、案例、结构图时，人像顺滑退到右下角保留陪伴感，同时主视觉弹出动态组件；讲完结论瞬间放大并微推进到 `1.12x` 锁定情绪！

```js
// 假设画布 1920x1080（横屏）或 1080x1920（竖屏），坐标按实际分辨率比例计算
const tl = gsap.timeline({ paused: true });

// 1. [0.0s - 6.0s] 全屏口播建立信任，轻微呼吸感缓推 1.00 → 1.04
tl.fromTo("#video-wrap",
  { scale: 1.0, x: 0, y: 0, borderRadius: "0px", boxShadow: "0 0 0 rgba(0,0,0,0)" },
  { scale: 1.04, duration: 6.0, ease: "none" },
  0
);

// 2. [6.0s] 形象顺滑缩小成圆角画中画 PiP（配合 t=5.88s 的 Whoosh SFX！）
// 横屏示例：缩至 0.30 倍，移至右下角，带高级微阴影与柔和圆角
tl.to("#video-wrap", {
  scale: 0.30,
  x: 600,           // 竖屏 1080x1920 可改为 x: 310, y: 540
  y: 310,
  borderRadius: "48px", // 注意：scale=0.30 时，48px 视觉等效 14.4px 圆角！
  boxShadow: "0 30px 90px rgba(0, 0, 0, 0.45)",
  duration: 0.55,
  ease: "power3.inOut"
}, 6.0);

// 3. [6.15s - 14.0s] 期间主舞台弹出数据图表/UI组件（组件自带入场 SFX）

// 4. [14.0s] 讲完结论：从 PiP 丝滑拉回全屏并直接推进到 1.14x 近景特写（配合 t=13.88s Reverse Whoosh + Soft Hit！）
tl.to("#video-wrap", {
  scale: 1.14,      // 推进特写！比 1.0 更具压迫感与聚焦感
  x: 0,
  y: 28,            // 放大后略微下移 y，防止额头顶到画框边缘
  borderRadius: "0px",
  boxShadow: "0 0 0 rgba(0,0,0,0)",
  duration: 0.60,
  ease: "expo.out"
}, 14.0);

// 5. [14.6s - 18.0s] 特写状态缓慢回落至 1.08x，保持画面呼吸感
tl.to("#video-wrap", {
  scale: 1.08,
  y: 16,
  duration: 3.4,
  ease: "power1.out"
}, 14.6);

window.__timelines["main"] = tl;
```

### 配方 B：关键词硬切推进（Snap Punch-In）
适用于：说到“但是”、“核心在于”、“最致命的一点”瞬间，0 帧或极快 0.08s 切入特写（伪造双机位）。
```js
// 配合 t=19.94s 的 Short Tight Whoosh SFX
tl.to("#video-wrap", {
  scale: 1.13,
  y: 24,
  duration: 0.08,
  ease: "power4.out"
}, 20.0);

// 下一句结束时利落切回中景 1.0
tl.set("#video-wrap", { scale: 1.0, y: 0 }, 24.5);
```

### 配方 C：左右/上下分屏压迫（Side-Split Reframe）
适用于：对比两个观点、展示代码/网页/长列表时，用 `clipPath` 把真人平滑裁切到左半屏（横屏）或上半屏（竖屏）。
```js
// 横屏：人物左移并裁切出右侧 45% 给毛玻璃信息面板（配合 Slide Whoosh）
tl.to("#video-wrap", {
  x: -240,
  clipPath: "inset(0% 42% 0% 0% round 0px)",
  duration: 0.50,
  ease: "power3.inOut"
}, 28.0);

// 恢复全屏并推进
tl.to("#video-wrap", {
  x: 0,
  scale: 1.10,
  y: 20,
  clipPath: "inset(0% 0% 0% 0% round 0px)",
  duration: 0.55,
  ease: "expo.out"
}, 36.0);
```

### 配方 D：景深微倾斜悬浮人像卡（3D Perspective PiP）
适用于：Iman Gadzhi / 影视飓风科技感风格，缩小时带微弱 3D 透视，像悬浮在虚拟演播室里。
```js
// 父容器 #stage 需设置 perspective: 1400px
tl.to("#video-wrap", {
  scale: 0.34,
  x: -540,
  y: 260,
  rotationY: 8,
  rotationX: 3,
  borderRadius: "42px",
  boxShadow: "24px 36px 80px rgba(0, 0, 0, 0.5)",
  duration: 0.6,
  ease: "power3.inOut"
}, 40.0);
```

---

## 三、圆角与分辨率换算速查

当容器 `scale` 缩小到 `s` 时，`borderRadius` 也会同比例缩小。想在视觉上得到精致的 `16px` 圆角，动画目标值应设为 `16 / s`（例如 `scale: 0.32` → `borderRadius: "50px"`）。

| 画幅 | PiP 常用 `scale` | 角落 PiP 偏移建议 `(x, y)` | 视觉 16px 圆角对应 `borderRadius` |
| :--- | :--- | :--- | :--- |
| **16:9 横屏 (1920×1080)** | `0.28 – 0.34` | 右下 `(580, 300)` / 左下 `(-580, 300)` | `48px – 56px` |
| **9:16 竖屏 (1080×1920)** | `0.32 – 0.38` | 右下 `(300, 520)` / 右上 `(300, -560)` | `42px – 50px` |
