#!/bin/sh
# docs/demo.gif 다시 만들기
#
# 1) 다른 터미널에서 웹 화면을 띄운다:  python3 example/web.py
#    LibreOffice(Impress)와 pdftoppm이 있으면 "덱 만들기"에서 렌더링까지 새로 한다.
# 2) PLAYWRIGHT_NODE_MODULES=<playwright 1.65가 든 node_modules> scripts/demo/record.sh [url]
#
# 필요: docker, Pillow가 설치된 python3 (PYTHON으로 바꿀 수 있음)
# 선택: PRETENDARD_DIR=<Pretendard .ttf 폴더>, FRAMES=<프레임을 남길 폴더>
set -e
URL=${1:-http://127.0.0.1:8000}
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
FRAMES=${FRAMES:-$(mktemp -d)}
mkdir -p "$FRAMES"
: "${PLAYWRIGHT_NODE_MODULES:?playwright 1.65가 든 node_modules 경로를 지정하세요}"

set -- -v "$ROOT/scripts/demo:/demo:ro" -v "$FRAMES:/frames" -v "$PLAYWRIGHT_NODE_MODULES:/nm:ro"
[ -n "$PRETENDARD_DIR" ] && set -- "$@" -v "$PRETENDARD_DIR:/usr/share/fonts/truetype/pretendard:ro"
[ -d /usr/share/fonts/truetype/dejavu ] && set -- "$@" -v /usr/share/fonts/truetype/dejavu:/usr/share/fonts/truetype/dejavu:ro

docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -e NODE_PATH=/nm "$@" \
  mcr.microsoft.com/playwright:v1.65.0-noble node /demo/record.cjs "$URL" /frames
${PYTHON:-python3} "$ROOT/scripts/demo/make_gif.py" "$FRAMES" "$ROOT/docs/demo.gif"
