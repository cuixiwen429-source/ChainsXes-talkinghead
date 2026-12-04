#!/usr/bin/env python3
"""
0-Token Mechanical Hard Gate for ChainsXes-talkinghead.
Checks:
1. Every <audio> tag has a unique non-empty id (prevents silent HyperFrames renders).
2. Every graphic component / card / sub-composition has a paired SFX <audio> within +/-0.40s of its data-start.
3. Pacing audit: flags any dead gap > 5.5s with zero visual graphic/beat activity.
4. No crossorigin attribute on <video>/<audio>.
"""

import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class CompositionAuditor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.audio_clips = []
        self.graphic_clips = []
        self.errors = []
        self.warnings = []
        self.audio_ids = set()
        self.root_duration = None

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)

        if "data-composition-id" in attr_map and "data-duration" in attr_map and self.root_duration is None:
            try:
                self.root_duration = float(attr_map["data-duration"])
            except ValueError:
                pass

        if tag in ("video", "audio") and "crossorigin" in attr_map:
            self.errors.append(f"[BLOCKER] <{tag}> id={attr_map.get('id', '?')} has forbidden 'crossorigin' attribute.")

        if tag == "audio":
            aid = attr_map.get("id", "").strip()
            if not aid:
                self.errors.append(f"[BLOCKER] <audio src='{attr_map.get('src', '')}'> is missing required 'id' attribute (will render silent).")
            elif aid in self.audio_ids:
                self.errors.append(f"[BLOCKER] Duplicate <audio> id detected: '{aid}'.")
            else:
                self.audio_ids.add(aid)

            start = attr_map.get("data-start")
            if start is not None:
                try:
                    self.audio_clips.append({
                        "id": aid or "unnamed",
                        "src": attr_map.get("src", ""),
                        "start": float(start),
                        "is_sfx": ("sfx" in aid.lower() or "sfx" in attr_map.get("src", "").lower()),
                    })
                except ValueError:
                    self.errors.append(f"[BLOCKER] Invalid data-start='{start}' on <audio id='{aid}'>.")

        # Detect graphic overlays / cards / sub-compositions
        is_graphic = (
            attr_map.get("data-track-kind") == "graphics"
            or "data-composition-src" in attr_map
            or (attr_map.get("id", "").startswith("card-"))
            or ("card" in attr_map.get("class", "").split())
        )
        if is_graphic and "data-start" in attr_map:
            try:
                self.graphic_clips.append({
                    "id": attr_map.get("id", attr_map.get("data-composition-id", "unnamed-graphic")),
                    "start": float(attr_map["data-start"]),
                    "duration": float(attr_map.get("data-duration", 0)),
                })
            except ValueError:
                pass


def audit_project(project_dir: Path) -> int:
    candidates = [
        project_dir / "index.html",
        project_dir / "public" / "index.html",
    ]
    index_path = next((p for p in candidates if p.exists()), None)
    if not index_path:
        print(f"[ERROR] No index.html found in {project_dir} or {project_dir / 'public'}")
        return 2

    html = index_path.read_text(encoding="utf-8")
    auditor = CompositionAuditor()
    auditor.feed(html)

    # 1. Check SFX binding for every graphic clip
    sfx_starts = [a["start"] for a in auditor.audio_clips]
    unbound_graphics = []
    for g in auditor.graphic_clips:
        matched = any(abs(s - g["start"]) <= 0.40 for s in sfx_starts)
        if not matched:
            unbound_graphics.append(g)
            auditor.errors.append(
                f"[BLOCKER][NO_SFX] Graphic '{g['id']}' starts at t={g['start']:.2f}s with NO paired <audio> SFX within +/-0.40s."
            )

    # 2. Check pacing gaps (> 5.5s without graphic events)
    sorted_starts = sorted(g["start"] for g in auditor.graphic_clips)
    if len(sorted_starts) >= 2:
        for prev_t, next_t in zip(sorted_starts, sorted_starts[1:]):
            gap = next_t - prev_t
            if gap > 5.5:
                auditor.warnings.append(
                    f"[WARN][PACING_GAP] {gap:.1f}s gap between visual components ({prev_t:.1f}s -> {next_t:.1f}s). Verify punch-in/zoom covers this span."
                )

    # 3. Also check if storyboard.json exists and has cards without sfx field
    sb_path = project_dir / "storyboard.json"
    if sb_path.exists():
        try:
            sb = json.loads(sb_path.read_text(encoding="utf-8"))
            for card in sb.get("cards", []):
                if not card.get("sfx") and not card.get("sfxIn"):
                    auditor.warnings.append(
                        f"[WARN][STORYBOARD_SFX] Card '{card.get('id', '?')}' in storyboard.json has no 'sfx' / 'sfxIn' field."
                    )
        except Exception as exc:
            auditor.warnings.append(f"[WARN] Could not parse storyboard.json: {exc}")

    print(f"=== ChainsXes-talkinghead SFX & Pacing Audit: {index_path} ===")
    print(f"Graphics found : {len(auditor.graphic_clips)}")
    print(f"Audio clips    : {len(auditor.audio_clips)} (SFX-tagged: {sum(1 for a in auditor.audio_clips if a['is_sfx'])})")
    print(f"Errors (BLOCK) : {len(auditor.errors)}")
    print(f"Warnings       : {len(auditor.warnings)}")
    print("")
    for e in auditor.errors:
        print(e)
    for w in auditor.warnings:
        print(w)

    if auditor.errors:
        print("\n[FAIL] Fix all [BLOCKER] issues before rendering.")
        return 1
    print("\n[PASS] All mechanical SFX & structure gates passed.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit_sfx_and_pacing.py <PROJECT_DIR>")
        sys.exit(2)
    sys.exit(audit_project(Path(sys.argv[1])))
