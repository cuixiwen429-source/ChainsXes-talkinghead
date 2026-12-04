---
name: ChainsXes-talkinghead
description: >-
  专用真人口播剪辑全链路 Skill（ChainsXes-talkinghead v2.0：台词拆解重组与偏快初剪 → 全网同类爆款对标搜索 → 多轮问询 + 6-Tab 交互式 HTML 选型台硬门禁 → 多 Skill 协同精剪：形象缩小PiP/推镜头运镜 × 450+ 组件动效 × 每组件强制音效卡点 × 人像遮挡大字字幕 × Voiceover Carve 电影混音）。
  当用户需要剪辑真人口播视频、先拆解重组台词去废话/错别字/吞音/静音间隔做偏快节奏初剪、搜全网对标视频、通过 HTML 选型台锁定对标/组件/转场/音效/BGM/风格，并用 HyperFrames 全家桶完成专业级口播精剪时激活。
---

# ChainsXes-talkinghead v2.0（专用真人口播全链路剪辑工作流）

> **核心升级（v2.0）**：打通「**台词拆解与偏快初剪 → 全网对标视频搜索 → 6-Tab 交互式 HTML 选型台硬门禁 → 多 Skill 协同精剪与 0-Token 质检交付**」四大阶段闭环。先用初剪把节奏和文案打磨到极致紧凑，再基于真实初剪文案去全网搜对标、在 HTML 工作台试看试听锁定 6 大元素，最后由 HyperFrames 统一渲染底座一次性精剪出片。

设 `SKILL_DIR` 为本 Skill 目录（默认 `~/.gemini/config/skills/ChainsXes-talkinghead`），`PROJECT_DIR` 为当前口播视频项目目录。

---

## 全流程 4 阶段重构 SOP（多 Skill 协同总览）

```text
Stage 1：台词拆解、重组与偏快初剪（Transcript-First Fast Rough Cut）
   • 调度 Skill：talking-head-recut (Whisper 转录) + hyperframes-core + 本 Skill rough_cut_engine.py
   • 动作：提取全片字级台词 → 去掉无必要废词/口癖、修错别字、去吞音、压缩中间停顿(>0.24s)
   • 节奏：默认 1.05x 保音高偏快节奏 → 产出 rough_cut.mp4 + 同步重算时间戳的 rough_cut_transcript.json
   ↓
Stage 2：全网同类对标视频搜索 & 6 维候选库构建（Benchmark & Element Discovery）
   • 调度 Skill：ChainsXes-vibevideo (Phase 0 对标协议) + search_web + douyin-download/douyin-video(按需)
                + hyperframes-registry (检索450+组件) + media-use (拉取试听 SFX/BGM)
   • 动作：基于初剪视频与干净文案，全网搜索同类爆款口播竞品 → 拆解节奏/钩子/组件/转场/音效/BGM/风格
   • 产出：artifacts/talkinghead_catalog.json（6 大维度完整候选库，含真实本地试听音频/参考链接）
   ↓
Stage 3：多轮澄清问询 + 6-Tab 交互式 HTML 选型台（硬门禁）
   • 动作：经 1–2 轮 ask_question 对齐偏好 → 运行 build_talkinghead_picker.py + serve_talkinghead_picker.py
   • 用户在浏览器 6-Tab 工作台逐项试看/试听并锁定：
       [1.对标视频] [2.组件动效] [3.转场与运镜] [4.中间音效] [5.背景音乐] [6.整体风格类型]
   • 硬门禁：用户点击「锁定选型」写入 artifacts/selected_kit.json 后，方才放行 Stage 4！
   ↓
Stage 4：多 Skill 协同精剪执行 + 0-Token 硬闸门 + 母版交付（Production & QA）
   • 运镜编舞：hyperframes-keyframes + hyperframes-core（#video-wrap 全屏 ↔ 圆角 PiP 缩小 ↔ 1.14x 镜头推进）
   • 组件动效：talking-head-recut + hyperframes-registry + hyperframes-animation（按锁定组件与转场生成动效）
   • 强制音效：media-use + component-sfx-matrix.md（100% 每组件/每运镜绑定峰值对齐 SFX）
   • 专业字幕：embedded-captions（底部精校 rail + 稀缺高潮人像背后景深大字 embed）
   • 电影混音：hyperframes-audio（广播级人声 EQ/压缩 + BGM Voiceover Carve 智能避让 + SFX 电平分层）
   • 质检交付：audit_sfx_and_pacing.py → hyperframes check → snapshot --review → preview → render → 发布包
```

---

## Stage 1：台词拆解、重组与偏快初剪（必须最先完成）

详细标准见 [references/rough-cut-and-benchmark-sop.md](./references/rough-cut-and-benchmark-sop.md)。

1. **初始化工程并提取音频**：
   ```bash
   bash "$SKILL_DIR/scripts/init_talkinghead_project.sh" "<RAW_VIDEO_PATH>" "$PROJECT_DIR"
   ```
2. **本地 Whisper 跑全片字级转录**（复用 `talking-head-recut`）：
   ```bash
   node ~/.agents/skills/hyperframes/scripts/plugin-cli.mjs transcribe "$PROJECT_DIR/artifacts/audio.mp3" \
     -d "$PROJECT_DIR/artifacts" --json --model small
   cp "$PROJECT_DIR/artifacts/transcript.json" "$PROJECT_DIR/artifacts/transcript_raw.json"
   ```
3. **生成初剪方案并人工/Agent 重组台词**：
   ```bash
   python3 "$SKILL_DIR/scripts/rough_cut_engine.py" draft --project "$PROJECT_DIR" --speed 1.05 --max-gap 0.24
   ```
   - 审校 `$PROJECT_DIR/artifacts/rough_cut_plan.json`：
     - 删除无必要的词、废话、重复 take、吞音残句（标记 `"keep": false`）
     - 修正错别字与专有名词（修改 `clean_text` 与 `words[].text`，保留时间戳）
     - 确认偏快节奏倍率（短视频建议 `1.05x–1.08x`，深度长口播 `1.04x–1.05x`）
4. **渲染初剪母片并重算时间戳**：
   ```bash
   python3 "$SKILL_DIR/scripts/rough_cut_engine.py" render --project "$PROJECT_DIR"
   ```
   > 产出 `artifacts/rough_cut.mp4` + `artifacts/rough_cut_transcript.json` + `artifacts/rough_cut_script.json`。**从此刻起，后续所有环节全部以 `rough_cut.mp4` 和 `rough_cut_transcript.json` 为基准！**

---

## Stage 2：基于初剪文案的全网对标视频搜索

1. 读取 `artifacts/rough_cut_script.json`，提炼核心主题词、目标平台（抖音/小红书/B站/YouTube）与情绪曲线。
2. 结合 [references/viral-benchmarks-deconstruction.md](./references/viral-benchmarks-deconstruction.md) 的五大顶流流派，使用 `search_web`（及按需调用 `douyin-download`/`douyin-video`）全网检索 **3–5 条同类爆款口播竞品视频**，拆解其钩子、景别节奏、组件、转场、音效与 BGM。
3. 并行准备 6 维候选元素并落盘 `$PROJECT_DIR/artifacts/talkinghead_catalog.json`：
   - **对标视频 (`benchmarks`)**：全网实搜竞品 + 拆解要点 + 链接/本地样本
   - **组件动效 (`components`)**：用 `npx hyperframes catalog --query "<English>" --json` 检索现成组件 + `talking-head-recut` 5 大版区卡片
   - **转场与运镜 (`transitions`)**：[references/camera-pip-choreography.md](./references/camera-pip-choreography.md) 4 大运镜配方 + registry 转场
   - **中间音效 (`sfx`)**：用 `media-use` 拉取本地可试听 Whoosh / Pop / Click / Riser / Impact
   - **背景音乐 (`bgm`)**：用 `media-use` 拉取 3–4 首不同情绪的本地可试听 BGM
   - **整体风格类型 (`styles`)**：[references/editorial-talkinghead-craft.md](./references/editorial-talkinghead-craft.md) 视觉皮肤 + `embedded-captions` 风格 DNA

---

## Stage 3：多轮问询 & 6-Tab 交互式 HTML 选型台（硬门禁）

1. **精准问询对齐（1–2 轮 `ask_question`）**：
   - 确认初剪台词重组与偏快节奏是否满意、目标发布平台与画幅（16:9 / 9:16）、是否有明确想避开的视觉元素或个人禁忌。
2. **构建并启动 6-Tab 交互式 HTML 选型台**：
   ```bash
   python3 "$SKILL_DIR/scripts/build_talkinghead_picker.py" --project "$PROJECT_DIR"
   python3 "$SKILL_DIR/scripts/serve_talkinghead_picker.py" --project "$PROJECT_DIR" --port 8799
   ```
3. 将 `http://127.0.0.1:8799/` 交给用户在浏览器中完成 6 大维度选型（支持视频播放、SFX/BGM 实时试听与一键推荐），点击**「锁定选型并推进精剪」**落盘 `$PROJECT_DIR/artifacts/selected_kit.json`。
4. **硬门禁规则**：未检测到 `artifacts/selected_kit.json` 前，**严禁**跳过选型直接进入 Stage 4 编码！

---

## Stage 4：多 Skill 协同精剪执行、0-Token 质检与交付

读取 `artifacts/selected_kit.json` 后，基于统一 **HyperFrames 渲染底座** 依次执行：

1. **运镜与分屏编舞（`hyperframes-keyframes` + `hyperframes-core`）**：
   - 按 [references/camera-pip-choreography.md](./references/camera-pip-choreography.md) 在 `#video-wrap` 上编写 Seek-Safe GSAP 状态机（全屏微推 ↔ 圆角阴影 PiP 缩小 ↔ 1.14x 近景特写推进 ↔ 侧边分屏裁切）。
2. **组件动效安装与编舞（`hyperframes-registry` + `talking-head-recut` + `hyperframes-animation`）**：
   - 安装选定的 registry 组件源码，结合 `rough_cut_transcript.json` 精准卡词编排 5 大版区卡片，确保每 2.5–4.5 秒有一次有动机的视觉状态演进。
3. **100% 每组件绑定卡点 SFX（`media-use` + [references/component-sfx-matrix.md](./references/component-sfx-matrix.md)）**：
   - 每一个入场组件、每一次 PiP 缩小、每一次镜头推进**必须**挂载带唯一 `id` 的 `<audio>` SFX，并严格执行**峰值帧对齐（Peak Offset）**与**连续弹出微升调防疲劳（`data-playback-rate`）**。
4. **专业级字幕与人像遮挡大字（`embedded-captions` + [references/editorial-talkinghead-craft.md](./references/editorial-talkinghead-craft.md)）**：
   - 按锁定风格 DNA 输出底部精校字幕轨（避开平台 UI 遮挡区），并在全片开场 Hook 或核心反转金句处稀缺触发人像背后景深大字（分段法或统一抠像层）。
5. **电影级混音（`hyperframes-audio`）**：
   - 人声做广播级 EQ/压缩/限幅；BGM 启用 **Voiceover Carve** 智能频段避让人声；SFX 严格按 `-12dB ~ -18dB`（Impact `-9dB`）分层。
6. **0-Token 硬闸门 + 抽帧盲审 + 交付**：
   ```bash
   python3 "$SKILL_DIR/scripts/audit_sfx_and_pacing.py" "$PROJECT_DIR"
   node ~/.agents/skills/hyperframes/scripts/plugin-cli.mjs check --json
   node ~/.agents/skills/hyperframes/scripts/plugin-cli.mjs snapshot --review
   ```
   - 全部 0 BLOCKER 且抽帧肉眼检查无遮脸/裁切后，启动 `preview` 供微调，确认后 `render` 输出正式母版（并可按需调用 `ChainsXes-vibevideo` Phase 3 打包封面与发布文案）。

---

## 深度规范索引

- [references/rough-cut-and-benchmark-sop.md](./references/rough-cut-and-benchmark-sop.md) — Stage 1 偏快初剪标准、Stage 2 全网对标检索协议与 Stage 3 `talkinghead_catalog.json` 6-Tab 数据结构
- [references/viral-benchmarks-deconstruction.md](./references/viral-benchmarks-deconstruction.md) — 五大顶流口播流派逐帧技法拆解与 8 项 AI 留存技法
- [references/component-sfx-matrix.md](./references/component-sfx-matrix.md) — 12 类组件 × 音效精准绑定矩阵、峰值对齐与防疲劳铁律
- [references/camera-pip-choreography.md](./references/camera-pip-choreography.md) — 形象缩小（PiP）→ 镜头推进（Punch-In / Push-In）GSAP 状态机代码配方
- [references/editorial-talkinghead-craft.md](./references/editorial-talkinghead-craft.md) — 去 AI 化视觉皮肤、人像安全区与人像遮挡大字衔接指南
