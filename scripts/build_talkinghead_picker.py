#!/usr/bin/env python3
"""
ChainsXes-talkinghead v2.0 — 6-Tab 交互式真人口播选型台生成器
读取 <project>/artifacts/talkinghead_catalog.json（6 大维度候选库）与可选 intake_brief.json，
生成单文件交互式 HTML 选型台至 <project>/picker/index.html：
  Tab 1: 对标视频 (benchmarks)
  Tab 2: 组件动效 (components)
  Tab 3: 转场与运镜 (transitions)
  Tab 4: 中间音效 (sfx)
  Tab 5: 背景音乐 (bgm)
  Tab 6: 整体风格类型 (styles)
"""

import argparse
import json
from pathlib import Path


def render_html(catalog: dict, brief: dict) -> str:
    catalog_json = json.dumps(catalog, ensure_ascii=False)
    brief_json = json.dumps(brief, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>ChainsXes-talkinghead v2.0 · 六维口播选型工作台</title>
<style>
  :root {{
    --bg: #08090d; --panel: rgba(20, 23, 33, 0.88); --panel-hover: rgba(30, 35, 50, 0.96);
    --border: rgba(255, 255, 255, 0.09); --gold: #d6b26e; --gold-dim: rgba(214, 178, 110, 0.16);
    --cyan: #58c4dc; --text: #f3f5f9; --muted: #98a2b3; --success: #34d399;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: radial-gradient(circle at 18% 0%, #151b2e 0%, var(--bg) 52%), var(--bg);
    color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif;
    padding-bottom: 112px;
  }}
  header {{ max-width: 1400px; margin: 0 auto; padding: 30px 28px 18px; border-bottom: 1px solid var(--border); }}
  .eyebrow {{
    display: inline-flex; align-items: center; gap: 8px; font-size: 12px; letter-spacing: 0.1em;
    text-transform: uppercase; color: var(--gold); background: var(--gold-dim);
    padding: 5px 12px; border-radius: 999px; border: 1px solid rgba(214,178,110,0.32);
  }}
  h1 {{ margin: 12px 0 6px; font-size: 26px; font-weight: 600; letter-spacing: -0.02em; }}
  .subtitle {{ color: var(--muted); font-size: 14px; line-height: 1.6; max-width: 960px; margin: 0; }}
  .brief-bar {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }}
  .brief-pill {{ font-size: 12px; color: #dbe3f0; background: rgba(255,255,255,0.05); border: 1px solid var(--border); padding: 6px 12px; border-radius: 8px; }}
  .brief-pill b {{ color: var(--gold); font-weight: 500; }}
  .tabs {{
    max-width: 1400px; margin: 20px auto 0; padding: 0 28px;
    display: flex; gap: 10px; flex-wrap: wrap; align-items: center; justify-content: space-between;
  }}
  .tab-group {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .tab-btn {{
    background: var(--panel); color: var(--muted); border: 1px solid var(--border); border-radius: 12px;
    padding: 10px 15px; font-size: 13px; font-weight: 500; cursor: pointer;
    display: inline-flex; align-items: center; gap: 7px; transition: all .18s ease;
  }}
  .tab-btn:hover {{ color: var(--text); border-color: rgba(255,255,255,0.22); }}
  .tab-btn.active {{ color: #0b0d12; background: var(--gold); border-color: var(--gold); font-weight: 600; }}
  .badge {{ font-size: 11px; padding: 2px 7px; border-radius: 999px; background: rgba(0,0,0,0.24); color: inherit; }}
  main {{ max-width: 1400px; margin: 20px auto 0; padding: 0 28px; }}
  .section {{ display: none; }}
  .section.active {{ display: block; }}
  .sec-tip {{ font-size: 13px; color: var(--muted); margin: 0 0 16px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    padding: 16px; transition: all .18s ease; cursor: pointer; display: flex; flex-direction: column; gap: 10px;
  }}
  .card:hover {{ background: var(--panel-hover); border-color: rgba(255,255,255,0.2); }}
  .card.selected {{
    border-color: var(--gold); box-shadow: 0 0 0 1px rgba(214,178,110,0.45), 0 14px 36px rgba(0,0,0,0.45);
    background: linear-gradient(180deg, rgba(214,178,110,0.11) 0%, rgba(20,23,34,0.92) 45%);
  }}
  .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }}
  .card-title {{ font-size: 15px; font-weight: 600; line-height: 1.4; margin: 0; }}
  .check-box {{
    width: 22px; height: 22px; flex-shrink: 0; border-radius: 6px;
    border: 1.5px solid rgba(255,255,255,0.28); display: grid; place-items: center; font-size: 13px; font-weight: 700;
  }}
  .card.selected .check-box {{ background: var(--gold); border-color: var(--gold); color: #0a0c10; }}
  .tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .tag {{ font-size: 11px; padding: 3px 8px; border-radius: 6px; background: rgba(255,255,255,0.06); color: #cbd5e1; }}
  .tag.rec {{ background: rgba(52,211,153,0.14); color: var(--success); border: 1px solid rgba(52,211,153,0.3); }}
  .tag.lib {{ background: rgba(88,196,220,0.12); color: var(--cyan); }}
  .desc {{ font-size: 13px; color: var(--muted); line-height: 1.55; margin: 0; }}
  .note {{ font-size: 12px; color: #f5c98a; background: rgba(214,178,110,0.08); border-left: 2px solid var(--gold); padding: 6px 10px; border-radius: 0 6px 6px 0; }}
  video {{ width: 100%; aspect-ratio: 16/9; border-radius: 10px; background: #000; object-fit: contain; }}
  audio {{ height: 32px; width: 100%; filter: invert(0.88) hue-rotate(180deg); opacity: 0.9; }}
  .ext-link {{ color: var(--cyan); font-size: 12px; text-decoration: none; }}
  .ext-link:hover {{ text-decoration: underline; }}
  .dock {{
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 50;
    background: rgba(11, 13, 20, 0.92); backdrop-filter: blur(16px);
    border-top: 1px solid var(--border); padding: 14px 28px;
  }}
  .dock-inner {{ max-width: 1400px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}
  .dock-summary {{ display: flex; gap: 12px; flex-wrap: wrap; font-size: 13px; color: var(--muted); }}
  .dock-summary b {{ color: var(--gold); }}
  .dock-actions {{ display: flex; gap: 10px; align-items: center; }}
  .btn-primary {{
    background: var(--gold); color: #0a0c10; border: none; border-radius: 10px;
    padding: 11px 22px; font-size: 14px; font-weight: 600; cursor: pointer;
  }}
  .btn-primary:hover {{ filter: brightness(1.08); }}
  .btn-ghost {{
    background: transparent; color: var(--muted); border: 1px solid var(--border);
    border-radius: 10px; padding: 10px 14px; font-size: 13px; cursor: pointer;
  }}
  .status-msg {{ font-size: 13px; color: var(--success); }}
</style>
</head>
<body>
<header>
  <span class="eyebrow">ChainsXes-talkinghead v2.0 · Stage 3 交互选型硬门禁</span>
  <h1>真人口播六维元素选型工作台</h1>
  <p class="subtitle">基于初剪视频与全网对标检索结果生成。请逐项试看/试听并锁定：对标视频、组件动效、转场运镜、中间音效、背景音乐与整体风格。锁定后将写入 <code>artifacts/selected_kit.json</code> 并自动放行精剪阶段。</p>
  <div class="brief-bar" id="briefBar"></div>
</header>

<div class="tabs">
  <div class="tab-group" id="tabGroup"></div>
  <button class="btn-ghost" onclick="selectRecommended()">一键勾选全部推荐项</button>
</div>

<main id="mainContainer"></main>

<div class="dock">
  <div class="dock-inner">
    <div class="dock-summary" id="dockSummary"></div>
    <div class="dock-actions">
      <span class="status-msg" id="statusMsg"></span>
      <button class="btn-primary" onclick="saveSelection()">锁定选型并推进精剪 →</button>
    </div>
  </div>
</div>

<script>
const CATALOG = {catalog_json};
const BRIEF = {brief_json};

const TABS = [
  {{ key: "benchmarks",  label: "1. 对标视频",   multi: true,  tip: "选择 1–3 条核心参考对标视频，精剪将复用其节奏、景别与叙事结构。" }},
  {{ key: "components",  label: "2. 组件动效",   multi: true,  tip: "选择本片使用的核心动效组件（来自 HyperFrames 450+ 组件库与定制口播卡片）。" }},
  {{ key: "transitions", label: "3. 转场与运镜", multi: true,  tip: "选择人物缩放 PiP、镜头推进 Punch-In、分屏裁切与电影转场组合。" }},
  {{ key: "sfx",         label: "4. 中间音效",   multi: true,  tip: "所有组件与运镜强制绑定音效。请点击试听并勾选本片音效包。" }},
  {{ key: "bgm",         label: "5. 背景音乐",   multi: false, tip: "选择 1 首主背景音乐（混音时将启用 Voiceover Carve 智能人声避让）。" }},
  {{ key: "styles",      label: "6. 整体风格",   multi: false, tip: "锁定全片去 AI 化视觉皮肤与 embedded-captions 字幕风格 DNA。" }}
];

const state = {{}};
TABS.forEach(t => {{
  const items = CATALOG[t.key] || [];
  const recs = items.filter(i => i.recommended).map(i => i.id);
  state[t.key] = t.multi ? recs : (recs.slice(0, 1));
}});
let activeTab = "benchmarks";

function renderBrief() {{
  const bar = document.getElementById("briefBar");
  const entries = Object.entries(BRIEF || {{}});
  bar.innerHTML = entries.map(([k, v]) => `<span class="brief-pill"><b>${{k}}</b>: ${{v}}</span>`).join("");
}}

function renderTabs() {{
  const group = document.getElementById("tabGroup");
  group.innerHTML = TABS.map(t => {{
    const count = (state[t.key] || []).length;
    return `<button class="tab-btn ${{activeTab === t.key ? 'active' : ''}}" onclick="switchTab('${{t.key}}')">
      ${{t.label}} <span class="badge">${{count}}</span>
    </button>`;
  }}).join("");
}}

function renderMedia(item) {{
  let html = "";
  if (item.local_video) {{
    html += `<video controls preload="metadata" src="/media?path=${{encodeURIComponent(item.local_video)}}" onclick="event.stopPropagation()"></video>`;
  }}
  if (item.local_audio) {{
    html += `<audio controls preload="none" src="/media?path=${{encodeURIComponent(item.local_audio)}}" onclick="event.stopPropagation()"></audio>`;
  }}
  if (item.url) {{
    html += `<a class="ext-link" href="${{item.url}}" target="_blank" onclick="event.stopPropagation()">↗ 打开对标原链接</a>`;
  }}
  return html;
}}

function renderMain() {{
  const main = document.getElementById("mainContainer");
  main.innerHTML = TABS.map(t => {{
    const items = CATALOG[t.key] || [];
    const cards = items.map(item => {{
      const isSel = (state[t.key] || []).includes(item.id);
      const tagsHtml = (item.tags || []).map(tg => `<span class="tag">${{tg}}</span>`).join("");
      const recTag = item.recommended ? `<span class="tag rec">推荐</span>` : "";
      const libTag = item.source ? `<span class="tag lib">${{item.source}}</span>` : "";
      const noteHtml = item.note ? `<div class="note">${{item.note}}</div>` : "";
      return `<div class="card ${{isSel ? 'selected' : ''}}" onclick="toggleItem('${{t.key}}', '${{item.id}}', ${{t.multi}})">
        <div class="card-top">
          <h3 class="card-title">${{item.title}}</h3>
          <div class="check-box">${{isSel ? '✓' : ''}}</div>
        </div>
        <div class="tags">${{recTag}}${{libTag}}${{tagsHtml}}</div>
        <p class="desc">${{item.desc || ''}}</p>
        ${{renderMedia(item)}}
        ${{noteHtml}}
      </div>`;
    }}).join("");
    return `<section class="section ${{activeTab === t.key ? 'active' : ''}}">
      <p class="sec-tip">${{t.tip}}</p>
      <div class="grid">${{cards || '<p class="desc">暂无候选项</p>'}}</div>
    </section>`;
  }}).join("");
}}

function renderDock() {{
  const el = document.getElementById("dockSummary");
  el.innerHTML = TABS.map(t => `<span>${{t.label.split('. ')[1]}}: <b>${{(state[t.key] || []).length}}</b></span>`).join("");
}}

function switchTab(key) {{
  activeTab = key;
  renderTabs();
  renderMain();
}}

function toggleItem(key, id, multi) {{
  const list = state[key] || [];
  if (multi) {{
    state[key] = list.includes(id) ? list.filter(x => x !== id) : [...list, id];
  }} else {{
    state[key] = [id];
  }}
  renderTabs();
  renderMain();
  renderDock();
}}

function selectRecommended() {{
  TABS.forEach(t => {{
    const items = CATALOG[t.key] || [];
    const recs = items.filter(i => i.recommended).map(i => i.id);
    state[t.key] = t.multi ? recs : recs.slice(0, 1);
  }});
  renderTabs();
  renderMain();
  renderDock();
}}

async function saveSelection() {{
  const payload = {{
    schemaVersion: 2,
    locked: true,
    selections: {{}}
  }};
  TABS.forEach(t => {{
    const ids = state[t.key] || [];
    const items = (CATALOG[t.key] || []).filter(i => ids.includes(i.id));
    payload.selections[t.key] = items;
  }});
  const status = document.getElementById("statusMsg");
  try {{
    const res = await fetch("/api/save-selection", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify(payload)
    }});
    const data = await res.json();
    if (data.ok) {{
      status.textContent = "✓ 已锁定选型至 selected_kit.json，请回到对话告知继续推进精剪！";
    }} else {{
      status.textContent = "保存失败，请检查本地服务。";
    }}
  }} catch (e) {{
    status.textContent = "无法连接本地选型服务（请确认 serve_talkinghead_picker.py 正在运行）。";
  }}
}}

renderBrief();
renderTabs();
renderMain();
renderDock();
</script>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Build ChainsXes-talkinghead 6-Tab HTML picker")
    parser.add_argument("--project", required=True, help="Target talking-head project directory")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    catalog_path = project / "artifacts" / "talkinghead_catalog.json"
    if not catalog_path.exists():
        raise FileNotFoundError(f"Missing catalog: {catalog_path}. Run Stage 2 benchmark & element research first.")

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    brief_path = project / "artifacts" / "intake_brief.json"
    brief = json.loads(brief_path.read_text(encoding="utf-8")) if brief_path.exists() else {}

    picker_dir = project / "picker"
    picker_dir.mkdir(parents=True, exist_ok=True)
    out_html = picker_dir / "index.html"
    out_html.write_text(render_html(catalog, brief), encoding="utf-8")
    print(f"[OK] Built 6-Tab HTML picker -> {out_html}")


if __name__ == "__main__":
    main()
