# 组件动效 × 音效（SFX）强制绑定矩阵

> **铁律：无音效，不组件。**  
> 在专业级真人口播中，音效是粘合画面与人声的“隐形骨架”。如果一个卡片滑入、人物缩小、镜头推进或数字弹出是静音的，观众会立刻感到廉价和“PPT 感”。

---

## 一、12 类核心口播组件 × SFX 精准映射表

| 组件 / 动效类型 | 典型场景 | 入场 / 触发 SFX | 离场 / 收尾 SFX | 峰值对齐偏移（Peak Offset） | 推荐电平（相对 0dBFS） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 形象缩小成 PiP** | 真人从全屏退居角落圆角窗 | `Whoosh (Soft/Airy)` + 轻微 `UI Snap` | `Reverse Whoosh`（放大回归） | 音效峰值对齐缩放 50% 帧（约提前 0.12s 起播） | `-14 dB` |
| **2. 镜头硬切推进（Punch-In）** | 说到转折词/重音瞬间放大 112% | `Short Tight Whoosh` 或 `Micro Thump` | 无（自然切回或缓拉） | 峰值严格对齐硬切帧（提前 0.06s 起播） | `-15 dB` |
| **3. 情绪缓推镜头（Slow Push-In）** | 铺垫悬念或讲核心观点（持续 2–4s） | `Subtle Riser` / `Low Air Swell` | 结尾落点配极轻 `Soft Hit` | Riser 在推进终点前 2 帧截断 | `-18 dB` |
| **4. 关键词气泡 / 标签弹出** | 屏幕一侧弹出术语/高亮 Pill | `Crisp Pop` / `Bubble Blip` | 可选 `Soft Whoosh Out` | 音频起跳帧对齐 `scale: 0→1` 启动帧 | `-12 dB` |
| **5. 侧边信息卡片 / 毛玻璃面板** | `side-panel` 滑入展示要点列表 | `Smooth Slide Whoosh` | `Quick Air Swipe` | 峰值对齐滑入速度最大帧（前 30%） | `-14 dB` |
| **6. 列表逐项打勾 / 依次弹出** | 1-2-3 要点 Stagger 依次出现 | `UI Click` / `Mechanical Tick`（逐项触发） | 无 | 每项弹出瞬间对齐单次 Click | `-13 dB`（依次微调音高防疲劳） |
| **7. 动态图表 / 数字递增** | 柱状图生长、数字 Counter Up | `Digital Roll / Soft Tick Loop` → 终点 `Chime/Ding` | `Soft Whoosh` | 终点 `Ding` 对齐数字定格帧 | Tick `-18 dB` / 终点 `-11 dB` |
| **8. 聊天气泡 / 手机通知 / UI 模拟** | `ai-chat-reveal`、微信/终端弹窗 | `iOS-like Notification Pop` / `Keystroke` | 无 | 对齐气泡弹起第 1 帧 | `-12 dB` |
| **9. 荧光笔高亮 / 下划线划过** | 新闻截图/论文重点划线（DrawSVG） | `Marker Scribble` / `Paper Brush` | 无 | 音长精确匹配划线 `duration` | `-14 dB` |
| **10. 全屏章节卡 / 金句大字** | 段落切换、Re-Hook 冲击帧 | `Cinematic Hit / Sub-Drop` | `Air Tail`（自然衰减） | 强重音对齐大字砸落帧（前留 2 帧静音） | `-9 dB`（严禁超过 -6 dB） |
| **11. 人像背后景深大字（Embed）** | `embedded-captions` 高潮词爆发 | `Deep Cinematic Boom` 或 `Shutter Slam` | 无 | 对齐 Hero 词落地帧 | `-10 dB` |
| **12. 错题/反面案例/警告弹窗** | “千万别这样做！”红色警示态 | `Low Error Buzz` / `Record Scratch`（克制） | 无 | 对齐震动/红框出现第 1 帧 | `-12 dB` |

---

## 二、专业混音师防翻车 5 条铁律

1. **绝不盖过人声（人声绝对主导）**：
   - 口播人声目标响度：`-14 LUFS` 左右（峰值 `-1.5 ~ -3 dBTP`）。
   - SFX 永远做点缀，**日常 UI/Pop/Whoosh 严格压在 `-12 dB ~ -18 dB`**；只有全片最强的 1–3 个章节重击（Impact）可以给到 `-8 dB ~ -10 dB`。
2. **连续弹出防耳疲劳（Pitch / Variation Rule）**：
   - 如果 3 秒内连续弹出 3 个要点（Stagger），**禁止用同一个原样音效机械连播 3 次**！
   - 做法：准备 `pop-a.mp3` / `pop-b.mp3` 交替使用，或通过 `data-playback-rate` 微调（例如 `1.0` → `1.06` → `1.12`），听感瞬间专业十倍。
3. **峰值对齐而非文件头对齐（Peak Offset）**：
   - 大多数 `Whoosh.mp3` 前面有 0.1–0.25s 的起音渐强（Attack）。如果视觉在 `t = 5.00s` 开始缩小，`<audio>` 的 `data-start` 应设为 `4.85s` 左右，让最响的那一帧正好撞上运动最快的瞬间。
4. **重击前的“呼吸静音”（Pre-Impact Gap）**：
   - 在 `Riser` 之后接 `Impact` 时，在 `Impact` 前切掉 0.06–0.10s（2–3 帧）的 BGM 和 Riser，瞬间真空后再砸下重击，冲击力翻倍。
5. **音频必带 `id`（HyperFrames 铁律）**：
   - 每一个 `<audio>` 标签**必须**包含唯一 `id`（推荐规范：`id="sfx-card-01-in"`、`id="sfx-pip-01-shrink"`、`id="sfx-punch-02"`），否则 HyperFrames 混音器会直接忽略它导致成片静音！

---

## 三、SFX 获取与标准挂载代码模板

### 1. 用 `media-use` 一键获取免版权 SFX
```bash
# 搜索或获取 Whoosh / Pop / Click / Impact 音效到项目 assets/sfx/
npx hyperframes media-use resolve --type sfx --intent "soft airy whoosh transition short" --project "$PROJECT_DIR"
npx hyperframes media-use resolve --type sfx --intent "crisp minimal UI pop click" --project "$PROJECT_DIR"
npx hyperframes media-use resolve --type sfx --intent "deep subtle cinematic sub impact" --project "$PROJECT_DIR"
```

### 2. 在 HyperFrames 根合成中挂载组件联动 SFX
```html
<!-- 组件 card-02 在 t=8.40s 入场，Whoosh 提前 0.12s 起播让峰值撞在 8.40s -->
<audio
  id="sfx-card-02-in"
  src="assets/sfx/whoosh-soft.mp3"
  class="clip"
  data-start="8.28"
  data-duration="0.45"
  data-track-index="4"
  data-fx-chain='[{"type":"gain","gain":-14}]'>
</audio>

<!-- 列表 3 个要点在 9.0s / 9.4s / 9.8s 依次弹出，用微升调避免机械感 -->
<audio id="sfx-bullet-01" src="assets/sfx/ui-pop.mp3" class="clip" data-start="9.00" data-duration="0.2" data-playback-rate="1.00" data-track-index="5" data-fx-chain='[{"type":"gain","gain":-13}]'></audio>
<audio id="sfx-bullet-02" src="assets/sfx/ui-pop.mp3" class="clip" data-start="9.40" data-duration="0.2" data-playback-rate="1.06" data-track-index="5" data-fx-chain='[{"type":"gain","gain":-13}]'></audio>
<audio id="sfx-bullet-03" src="assets/sfx/ui-pop.mp3" class="clip" data-start="9.80" data-duration="0.2" data-playback-rate="1.12" data-track-index="5" data-fx-chain='[{"type":"gain","gain":-13}]'></audio>
```
