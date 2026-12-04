# Stage 1–3 细则：台词拆解偏快初剪、全网对标检索与 6-Tab 选型规范

---

## 一、Stage 1：台词拆解、重组与偏快初剪标准

### 1. 四类必须剔除/修正的内容
基于本地 Whisper 产出的字级时间戳 `artifacts/transcript_raw.json`，运行 `rough_cut_engine.py draft` 生成 `artifacts/rough_cut_plan.json` 后，Agent 必须逐句审校：
1. **去掉无必要的词**：口头禅（“嗯/啊/呃/就是/那个/其实吧/对吧”）、重复说错的废句、铺垫过长的废话（整段 `keep: false`）。
2. **修正错别字**：ASR 同音字错误、品牌名/人名/英文术语错误（在 `clean_text` 和对应 `words[].text` 中就地修改，**严禁改动 `start/end` 时间戳**）。
3. **去掉吞音与含糊残音**：开头半截卡壳词、含糊带过的吞音片段，直接收紧 `start`/`end` 边界或标 `keep: false`。
4. **压缩中间间隔**：任何超过 `0.22s–0.25s` 的空白静音/思考停顿一律切掉，仅在句首句尾保留 `0.03s–0.05s` 的自然呼吸防爆音（避免听起来像机器人粘连）。

### 2. 偏快节奏参数规范（Brisk Pacing）
- **默认语速倍率**：`1.04x – 1.08x`（默认 `1.05x`，通过 FFmpeg `atempo` 保音高加速，既显干练紧凑又不变声）。
- **快节奏口播（抖音/小红书 60s 内）**：`1.06x – 1.08x`，`--max-gap 0.20`，`--pad 0.03`。
- **深度知识口播（B站/YouTube 3min+）**：`1.03x – 1.05x`，`--max-gap 0.25`，`--pad 0.05`。
- **产出校验**：执行 `rough_cut_engine.py render` 后，必须产出同步对齐的三件套：
  - `artifacts/rough_cut.mp4`（精简、偏快节奏的初剪母片，作为后续所有动效与运镜的唯一视频源！）
  - `artifacts/rough_cut_transcript.json`（自动重算后的字级时间戳）
  - `artifacts/rough_cut_script.json`（干净重组后的可读台词稿）

---

## 二、Stage 2：基于初剪文案的全网对标视频搜索协议

拿到 `artifacts/rough_cut_script.json` 后，立刻提取 3 个搜索锚点：**核心选题词 + 目标受众/痛点 + 赛道分类**，执行全网实时搜索（结合 `search_web`；若用户提供或抓到抖音链接，可调用 `douyin-download` / `douyin-video` 提取对标原片与文案）：

1. **三类必搜对标**：
   - **同赛道直接竞品爆款**（同类主题在抖音/小红书/B站/YouTube 的高点赞口播）
   - **同节奏结构标杆**（开场 3 秒 Hook、反转节奏、中段 Re-Hook 优秀的口播）
   - **顶级视觉/动效参考**（见 `viral-benchmarks-deconstruction.md` 五大顶流流派）
2. **每条对标视频必拆 5 项**：
   - 开场 3 秒 Hook 形式
   - 景别切换与推拉/PiP 节奏
   - 招牌动效组件类型
   - 音效（SFX）与 BGM 风格
   - 整体色调与字幕风格

---

## 三、Stage 3：6-Tab 选型台数据结构（`artifacts/talkinghead_catalog.json`）

在运行 `build_talkinghead_picker.py` 前，必须生成符合以下 Schema 的 `artifacts/talkinghead_catalog.json`（每一类至少 3–6 个高质量候选项，且标注 `recommended: true` 供用户一键参考）：

```json
{
  "benchmarks": [
    {
      "id": "bm-01",
      "title": "对标案例标题（含账号与平台）",
      "source": "B站 / 抖音 / YouTube",
      "recommended": true,
      "tags": ["3秒钩子", "高频画中画", "快节奏"],
      "desc": "拆解亮点：开场用大字遮挡抓人，每3秒微推进，讲到数字必弹柱状图...",
      "note": "适合本片第 2–4 段逻辑拆解借鉴",
      "url": "https://...",
      "local_video": "/abs/path/if/downloaded.mp4"
    }
  ],
  "components": [
    {
      "id": "comp-01",
      "title": "毛玻璃数据对比卡 (side-panel)",
      "source": "talking-head-recut",
      "recommended": true,
      "tags": ["数据可视化", "伴随PiP缩小"],
      "desc": "人物缩至左下角圆角窗，右侧滑入半透明数据面板并逐项弹出。"
    }
  ],
  "transitions": [
    {
      "id": "tr-01",
      "title": "全屏 → 圆角PiP缩小 → 1.14x推回特写",
      "source": "hyperframes-keyframes",
      "recommended": true,
      "tags": ["核心运镜", "GSAP Seek-Safe"],
      "desc": "讲案例时人物平滑退居角落，结论瞬间强推进锁定情绪。"
    }
  ],
  "sfx": [
    {
      "id": "sfx-whoosh-soft",
      "title": "空气感柔和 Whoosh（推镜/缩窗专用）",
      "source": "media-use",
      "recommended": true,
      "tags": ["Peak-Offset -0.12s", "-14 dB"],
      "desc": "用于人物缩小成 PiP 及卡片滑入。",
      "local_audio": "/abs/path/to/assets/sfx/whoosh-soft.mp3"
    }
  ],
  "bgm": [
    {
      "id": "bgm-01",
      "title": "轻科技律动电子 (Lo-Tech Pulse)",
      "source": "media-use",
      "recommended": true,
      "tags": ["108 BPM", "Voiceover Carve"],
      "desc": "稳健律动不抢人声，停顿处顺滑抬升氛围。",
      "local_audio": "/abs/path/to/assets/bgm/tech-pulse.mp3"
    }
  ],
  "styles": [
    {
      "id": "style-studio-slate",
      "title": "极简科技暗房 × 电影级人像遮挡大字",
      "source": "editorial-talkinghead-craft",
      "recommended": true,
      "tags": ["深石板灰", "电光青强调", "keynote/anchor字幕"],
      "desc": "零廉价赛博味，克制毛玻璃 + 高对比无衬线 + 高潮金句人像遮挡大字。"
    }
  ]
}
```
