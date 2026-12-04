#!/usr/bin/env python3
"""
ChainsXes-talkinghead v2.0 — 6-Tab 交互式口播选型台本地服务
- HTTP Range 字节流播放本地 MP4 对标视频与 SFX/BGM 试听音频
- POST /api/save-selection 自动锁盘至 <project>/artifacts/selected_kit.json（硬门禁）
"""

import argparse
import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse


def make_handler(project_dir: Path):
    picker_dir = project_dir / "picker"
    artifacts_dir = project_dir / "artifacts"
    allowed_prefixes = (
        str(project_dir.resolve()) + "/",
        str(Path.home() / ".gemini/config/skills/"),
        str(Path.home() / ".agents/skills/"),
    )

    class TalkingHeadPickerHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path in ("/", "/index.html"):
                html_file = picker_dir / "index.html"
                if not html_file.exists():
                    self.send_error(404, "picker/index.html not built yet. Run build_talkinghead_picker.py first.")
                    return
                data = html_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            if parsed.path == "/media":
                qs = parse_qs(parsed.query)
                raw_path = unquote(qs.get("path", [""])[0])
                real_path = os.path.realpath(raw_path)
                if not any(real_path.startswith(p) for p in allowed_prefixes) or not os.path.isfile(real_path):
                    self.send_error(403, "Forbidden or file not found")
                    return
                self.serve_range(real_path)
                return

            if parsed.path == "/api/health":
                payload = json.dumps({"ok": True, "project": str(project_dir)}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            self.send_error(404)

        def serve_range(self, file_path: str):
            file_size = os.path.getsize(file_path)
            ctype, _ = mimetypes.guess_type(file_path)
            ctype = ctype or "application/octet-stream"
            range_header = self.headers.get("Range")
            start, end, status = 0, file_size - 1, 200
            if range_header and range_header.startswith("bytes="):
                parts = range_header.replace("bytes=", "").split("-")
                if parts[0]:
                    start = int(parts[0])
                if len(parts) > 1 and parts[1]:
                    end = min(int(parts[1]), file_size - 1)
                status = 206
            length = end - start + 1
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            if status == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.end_headers()
            with open(file_path, "rb") as f:
                f.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(65536, remaining))
                    if not chunk:
                        break
                    try:
                        self.wfile.write(chunk)
                    except BrokenPipeError:
                        break
                    remaining -= len(chunk)

        def do_POST(self):
            if urlparse(self.path).path == "/api/save-selection":
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                data = json.loads(body.decode("utf-8"))
                artifacts_dir.mkdir(parents=True, exist_ok=True)
                out_path = artifacts_dir / "selected_kit.json"
                out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                resp = json.dumps({"ok": True, "saved_path": str(out_path)}, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                print(f"[LOCKED] Talking-head selection saved -> {out_path}")
                return
            self.send_error(404)

    return TalkingHeadPickerHandler


def main():
    parser = argparse.ArgumentParser(description="Serve ChainsXes-talkinghead 6-Tab interactive picker")
    parser.add_argument("--project", required=True, help="Target talking-head project directory")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8799)
    args = parser.parse_args()

    project = Path(args.project).resolve()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(project))
    print(f"ChainsXes-talkinghead 6-Tab Picker running at http://{args.host}:{args.port}/ (project={project})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
