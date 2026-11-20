"""세 단계를 한 화면에서 눌러 보는 로컬 웹 화면.

    pip install python-pptx
    python3 example/web.py          # http://127.0.0.1:8000

- 기준 보기: design-tone.md 맨 아래 JSON(직접 작성한 Step 1 결과 예시)의 값을 보여 준다.
- 덱 만들기: build_example.py를 그대로 실행하고, 그 출력의 규칙 검사 결과를 보여 준다.
  LibreOffice(Impress)와 pdftoppm이 있으면 render.py로 PNG를 새로 만들고,
  없으면 저장소에 있는 렌더 이미지를 보여 주면서 그렇다고 알린다.
- PPTX 받기: output/deck.pptx를 python-pptx로 다시 열어 텍스트 상자·차트·노트 수를 센다.
"""
import argparse
import json
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

import render

HERE = Path(__file__).resolve().parent
PAGE = HERE / "web.html"
DECK = HERE / "output" / "deck.pptx"
REF_PNG = HERE / "reference" / "reference.png"
LOCK = threading.Lock()
STYLE_NAMES = {"number": "수치", "title": "제목", "subtitle": "소제목", "body": "본문", "small": "캡션"}
COLOR_NAMES = {"text": "글자", "sub": "보조", "accent": "포인트"}


def tokens():
    md = (HERE / "design-tone.md").read_text("utf-8")
    return json.loads(re.search(r"```json\n(.*?)\n```", md, re.S).group(1))


def rules():
    """design-tone.md의 토큰을 화면용 다섯 줄로 줄인다."""
    t = tokens()
    m, g, st = t["margin_cm"], t["grid"], t["styles"]
    bold = "·".join(STYLE_NAMES.get(k, k) for k, v in st.items() if v["bold"])
    return [
        {"key": "크기", "text": " · ".join(f"{STYLE_NAMES.get(k, k)} {v['size_pt']}" for k, v in st.items()) + " pt"},
        {"key": "여백", "text": f"좌우 {m['left']:g} · 위 {m['top']:g} · 아래 {m['bottom']:g} cm"
                              if m["left"] == m["right"] else
                              f"왼 {m['left']:g} · 오른 {m['right']:g} · 위 {m['top']:g} · 아래 {m['bottom']:g} cm"},
        {"key": "그리드", "text": f"{g['columns']}단 · 단 사이 {g['gutter_cm']:g} cm"},
        {"key": "색", "colors": [{"name": n, "hex": "#" + t["color"][k]} for k, n in COLOR_NAMES.items()]},
        {"key": "강조", "text": f"포인트 색은 슬라이드당 {t['accent_per_slide']}곳 · 굵게는 {bold}만"},
    ]


def url(path):
    """캐시를 피하려고 수정 시각을 붙인 /files/ 주소"""
    return f"/files/{path.relative_to(HERE).as_posix()}?v={path.stat().st_mtime_ns}"


def slide_pngs():
    return sorted((HERE / "output").glob("slide-*.png"), key=lambda p: int(p.stem.split("-")[1]))


def deck_counts():
    prs = Presentation(DECK)
    boxes = charts = notes = 0
    for s in prs.slides:
        for sh in s.shapes:
            boxes += sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX
            charts += sh.has_chart
        notes += s.has_notes_slide and bool(s.notes_slide.notes_text_frame.text.strip())
    return {"slides": len(prs.slides), "text_boxes": boxes, "charts": charts, "notes": notes,
            "kb": round(DECK.stat().st_size / 1024), "url": url(DECK)}


def build():
    """build_example.py를 실행하고 deck 줄의 검사 결과를 읽는다."""
    start = time.time()
    p = subprocess.run([sys.executable, str(HERE / "build_example.py")], cwd=HERE,
                       capture_output=True, text=True, timeout=300)
    out = p.stdout + p.stderr
    found = re.search(r"^output/deck\.pptx: (\d+)장 · 글자 크기 \[([\d, ]*)\]pt · 쪽별 포인트 색 \[([\d, ]*)\]곳", out, re.M)
    summary = None
    if found:
        summary = {"slides": int(found[1]),
                   "sizes": [int(x) for x in found[2].split(",") if x.strip()],
                   "accents": [int(x) for x in found[3].split(",") if x.strip()]}
    res = {"ok": p.returncode == 0, "output": out.strip(), "summary": summary, "seconds": round(time.time() - start, 1)}
    if DECK.exists():
        res["deck"] = deck_counts()
    return res


def render_or_fallback():
    start = time.time()
    try:
        render.render()
        res = {"rendered": True}
    except render.RenderError as e:
        res = {"rendered": False, "reason": str(e)}
    res["seconds"] = round(time.time() - start, 1)
    res["reference"] = url(REF_PNG)
    res["slides"] = [url(p) for p in slide_pngs()]
    return res


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def json(self, data):
        self.send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        if path == "/api/state":
            return self.json({"rules": rules(), "reference": url(REF_PNG),
                              "render_tools_missing": render.missing_tools()})
        if path.startswith("/files/"):
            f = (HERE / path[len("/files/"):]).resolve()
            types = {".png": "image/png",
                     ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation"}
            if f.is_relative_to(HERE) and f.suffix in types and f.is_file():
                return self.send(200, f.read_bytes(), types[f.suffix])
        self.send(404, b"not found", "text/plain")

    def do_POST(self):
        actions = {"/api/build": build, "/api/render": render_or_fallback}
        if self.path not in actions:
            return self.send(404, b"not found", "text/plain")
        with LOCK:
            self.json(actions[self.path]())

    def log_message(self, fmt, *args):
        sys.stderr.write(f"{self.command} {self.path.split('?')[0]} {args[1] if len(args) > 1 else ''}\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    server = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"http://{a.host}:{a.port}  (Ctrl+C로 종료)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
