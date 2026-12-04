# ChainsXes-talkinghead v2.0

专用真人口播全链路剪辑与动效包装 Skill。完整打通**「台词拆解与偏快初剪 → 全网同类对标视频搜索 → 6-Tab 交互式 HTML 选型台硬门禁 → 多 Skill 协同精剪与 0-Token 质检交付」**四阶段闭环。

## 四阶段核心能力

1. **Stage 1 · 台词拆解与偏快初剪（`scripts/rough_cut_engine.py`）**：
   - 本地 Whisper 提取全片字级台词 → 剔除废词/口癖/吞音/超长停顿、修正错别字、重组台词。
   - 默认 `1.05x` 保音高偏快节奏输出 `rough_cut.mp4`，并**自动重算初剪后的字级时间戳** `rough_cut_transcript.json`。
2. **Stage 2 · 全网同类对标视频搜索**：
   - 基于初剪母片与干净文案全网检索同类爆款口播竞品，拆解钩子/运镜/组件/转场/音效/BGM/风格，构建 6 维候选库 `talkinghead_catalog.json`。
3. **Stage 3 · 6-Tab 交互式 HTML 选型台（`build_talkinghead_picker.py` + `serve_talkinghead_picker.py`）**：
   - 经过多轮精准问询后，在浏览器内试看/试听并锁定：**对标视频 / 组件动效 / 转场与运镜 / 中间音效 / 背景音乐 / 整体风格类型**，写入 `selected_kit.json` 硬门禁后放行精剪。
4. **Stage 4 · 多 Skill 协同精剪与 0-Token 质检（`audit_sfx_and_pacing.py`）**：
   - 统一调度 `hyperframes-keyframes`、`talking-head-recut`、`hyperframes-registry`、`hyperframes-animation`、`embedded-captions`、`hyperframes-audio`、`media-use`，强制**每组件 100% 绑定峰值对齐 SFX**，通过机械硬闸门与抽帧审查后渲染交付。

## 快捷命令速查

```bash
SKILL_DIR="$HOME/.gemini/config/skills/ChainsXes-talkinghead"

# 1. 初始化并做偏快初剪
bash "$SKILL_DIR/scripts/init_talkinghead_project.sh" "/path/to/raw.mp4" "./my_project"
python3 "$SKILL_DIR/scripts/rough_cut_engine.py" draft --project "./my_project" --speed 1.05 --max-gap 0.24
python3 "$SKILL_DIR/scripts/rough_cut_engine.py" render --project "./my_project"

# 2. 生成并启动 6-Tab 交互式 HTML 选型台
python3 "$SKILL_DIR/scripts/build_talkinghead_picker.py" --project "./my_project"
python3 "$SKILL_DIR/scripts/serve_talkinghead_picker.py" --project "./my_project" --port 8799

# 3. 精剪后运行 0-Token 音效与节奏硬闸门
python3 "$SKILL_DIR/scripts/audit_sfx_and_pacing.py" "./my_project"
```
