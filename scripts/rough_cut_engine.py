#!/usr/bin/env python3
"""
ChainsXes-talkinghead v2.0 — Stage 1 台词拆解与偏快节奏初剪引擎

子命令：
  1. draft  — 读取 transcript_raw.json（字级数组），自动切分句段、标出超长静音(>0.24s)与常见口癖填充词，
              生成可供人工/Agent 审校的 artifacts/rough_cut_plan.json。
  2. render — 读取审校后的 artifacts/rough_cut_plan.json，使用 FFmpeg 裁剪无用片段与中间停顿、
              按偏快节奏（默认 speed=1.05x 保音高）拼接输出 artifacts/rough_cut.mp4，
              并自动重算初剪后的字级时间戳 artifacts/rough_cut_transcript.json。
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

FILLER_WORDS = {
    "嗯", "啊", "呃", "额", "那个", "就是", "然后呢", "怎么说呢",
    "对吧", "其实吧", "um", "uh", "like", "you know",
}


def load_words(transcript_path: Path) -> list:
    data = json.loads(transcript_path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "words" in data:
        return data["words"]
    raise ValueError("Unsupported transcript.json format; expected flat word array [{text, start, end}].")


def cmd_draft(args):
    project = Path(args.project).resolve()
    raw_path = project / "artifacts" / "transcript_raw.json"
    if not raw_path.exists():
        alt = project / "artifacts" / "transcript.json"
        if alt.exists():
            raw_path = alt
        else:
            print(f"[ERROR] Transcript not found at {raw_path}", file=sys.stderr)
            sys.exit(1)

    words = load_words(raw_path)
    max_gap = args.max_gap
    pad = args.pad

    # Group contiguous words into tight speech segments, splitting on pauses > max_gap
    segments = []
    cur_words = []
    for w in words:
        text = str(w.get("text", "")).strip()
        start = float(w.get("start", 0.0))
        end = float(w.get("end", start))
        if not text:
            continue
        is_filler = text.lower().strip("，。！？,.!?") in FILLER_WORDS
        item = {"text": text, "start": round(start, 3), "end": round(end, 3), "filler_hint": is_filler}

        if cur_words and (start - cur_words[-1]["end"]) > max_gap:
            segments.append(cur_words)
            cur_words = [item]
        else:
            cur_words.append(item)
    if cur_words:
        segments.append(cur_words)

    plan_segments = []
    for idx, seg_words in enumerate(segments, start=1):
        seg_start = max(0.0, round(seg_words[0]["start"] - pad, 3))
        seg_end = round(seg_words[-1]["end"] + pad, 3)
        raw_text = "".join(w["text"] for w in seg_words)
        only_fillers = all(w["filler_hint"] for w in seg_words)
        plan_segments.append({
            "id": f"seg-{idx:03d}",
            "keep": not only_fillers,
            "drop_reason": "auto_filler_only" if only_fillers else "",
            "start": seg_start,
            "end": seg_end,
            "raw_text": raw_text,
            "clean_text": raw_text,  # Agent/用户在此修错别字、重组台词
            "words": seg_words,
        })

    plan = {
        "schemaVersion": 2,
        "source_video": str((project / "assets" / "input-video.mp4").resolve()),
        "pacing": {
            "speed": args.speed,
            "max_gap_sec": max_gap,
            "breath_pad_sec": pad,
            "note": "默认偏快节奏（1.05x 保音高 + 裁剪 >0.24s 死寂停顿，保留 0.04s 微气口）",
        },
        "segments": plan_segments,
    }

    out_path = project / "artifacts" / "rough_cut_plan.json"
    out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    kept = sum(1 for s in plan_segments if s["keep"])
    print(f"[OK] Draft rough-cut plan written -> {out_path}")
    print(f"     Total segments: {len(plan_segments)} | Auto-kept: {kept} | Auto-dropped fillers: {len(plan_segments) - kept}")


def cmd_render(args):
    project = Path(args.project).resolve()
    plan_path = project / "artifacts" / "rough_cut_plan.json"
    if not plan_path.exists():
        print(f"[ERROR] Plan not found: {plan_path}", file=sys.stderr)
        sys.exit(1)

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    src_video = Path(plan["source_video"])
    if not src_video.exists():
        print(f"[ERROR] Source video not found: {src_video}", file=sys.stderr)
        sys.exit(1)

    speed = float(plan.get("pacing", {}).get("speed", 1.05))
    kept_segments = [s for s in plan.get("segments", []) if s.get("keep", True) and s["end"] > s["start"]]
    if not kept_segments:
        print("[ERROR] No kept segments in rough_cut_plan.json", file=sys.stderr)
        sys.exit(1)

    # Build FFmpeg filter_complex for frame-accurate trim + pitch-preserving atempo
    filter_parts = []
    concat_inputs = []
    new_transcript_words = []
    new_script_lines = []
    cursor = 0.0

    for i, seg in enumerate(kept_segments):
        s_t = float(seg["start"])
        e_t = float(seg["end"])
        seg_dur = e_t - s_t
        new_dur = seg_dur / speed

        filter_parts.append(
            f"[0:v]trim=start={s_t:.3f}:end={e_t:.3f},setpts=(PTS-STARTPTS)/{speed:.4f}[v{i}];"
        )
        filter_parts.append(
            f"[0:a]atrim=start={s_t:.3f}:end={e_t:.3f},asetpts=PTS-STARTPTS,atempo={speed:.4f}[a{i}];"
        )
        concat_inputs.append(f"[v{i}][a{i}]")

        # Remap word timestamps into the rough-cut timeline
        for w in seg.get("words", []):
            ws = max(s_t, float(w["start"]))
            we = min(e_t, float(w["end"]))
            if we < ws:
                continue
            new_transcript_words.append({
                "text": w["text"],
                "start": round(cursor + (ws - s_t) / speed, 3),
                "end": round(cursor + (we - s_t) / speed, 3),
            })

        new_script_lines.append({
            "id": seg["id"],
            "start": round(cursor, 3),
            "end": round(cursor + new_dur, 3),
            "text": seg.get("clean_text") or seg.get("raw_text", ""),
        })
        cursor += new_dur

    n = len(kept_segments)
    filter_complex = "".join(filter_parts) + f"{''.join(concat_inputs)}concat=n={n}:v=1:a=1[outv][outa]"

    out_video = project / "artifacts" / "rough_cut.mp4"
    cmd = [
        "ffmpeg", "-y", "-i", str(src_video),
        "-filter_complex", filter_complex,
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        str(out_video),
    ]
    print(f"[RENDER] Cutting {n} kept segments at {speed:.2f}x speed -> {out_video} ...")
    subprocess.run(cmd, check=True)

    # Save remapped transcript & clean script
    (project / "artifacts" / "rough_cut_transcript.json").write_text(
        json.dumps(new_transcript_words, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (project / "artifacts" / "rough_cut_script.json").write_text(
        json.dumps({"total_duration": round(cursor, 3), "speed": speed, "lines": new_script_lines}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[DONE] Rough cut complete ({cursor:.2f}s)!")
    print(f"       Video      : {out_video}")
    print(f"       Transcript : {project / 'artifacts' / 'rough_cut_transcript.json'}")
    print(f"       Clean copy : {project / 'artifacts' / 'rough_cut_script.json'}")


def main():
    parser = argparse.ArgumentParser(description="ChainsXes-talkinghead Stage 1 Rough Cut Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_draft = sub.add_parser("draft", help="Generate editable rough_cut_plan.json from transcript")
    p_draft.add_argument("--project", required=True)
    p_draft.add_argument("--speed", type=float, default=1.05, help="Playback speed (default 1.05x brisk pace)")
    p_draft.add_argument("--max-gap", type=float, default=0.24, help="Split/trim pauses longer than this (seconds)")
    p_draft.add_argument("--pad", type=float, default=0.04, help="Natural breath padding on each segment edge (seconds)")

    p_render = sub.add_parser("render", help="Render rough_cut.mp4 and remapped timestamps")
    p_render.add_argument("--project", required=True)

    args = parser.parse_args()
    if args.cmd == "draft":
        cmd_draft(args)
    elif args.cmd == "render":
        cmd_render(args)


if __name__ == "__main__":
    main()
