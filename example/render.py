"""참고 슬라이드와 덱을 PNG로 렌더링한다. LibreOffice(Impress)와 pdftoppm이 있어야 한다.

    python example/render.py

만드는 파일: reference/reference.png, output/slide-1.png ~ slide-N.png (1280×720)
순서: pptx → odp → (한글·영문 사이 자동 간격 끄기) → pdf → png
LibreOffice는 pptx를 열 때 '아시아 문자와 다른 문자 사이 간격'을 켜서 '2~4시'를 '2~4 시'처럼 띄운다.
PowerPoint는 이 간격을 넣지 않으므로 odp에서 끄고 pdf로 내보낸다.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = Path(tempfile.gettempdir()) / "claude-ppt-workflow-lo"  # 두 번째 실행부터 빨라지도록 유지


class RenderError(Exception):
    pass


def missing_tools():
    return [t for t in ("soffice", "pdftoppm") if shutil.which(t) is None]


def soffice(fmt, outdir, files):
    cmd = ["soffice", f"-env:UserInstallation={PROFILE.as_uri()}", "--headless",
           "--convert-to", fmt, "--outdir", str(outdir), *map(str, files)]
    subprocess.run(cmd, check=True, capture_output=True, timeout=180)


def autospace_off(odp):
    tmp = odp.with_suffix(".tmp")
    with zipfile.ZipFile(odp) as zin, zipfile.ZipFile(tmp, "w") as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if it.filename.endswith(".xml"):
                s = data.decode("utf-8")
                s = re.sub(r'style:text-autospace="[^"]*"', 'style:text-autospace="none"', s)
                s = re.sub(r'(<style:default-style style:family="(?:graphic|paragraph)">(?:(?!</style:default-style>).)*?'
                           r'<style:paragraph-properties)(?![^>]*text-autospace)',
                           r'\1 style:text-autospace="none"', s, flags=re.S)
                if it.filename.startswith("Object"):  # 차트 글자
                    s = re.sub(r'(<style:style style:name="ch\d+" style:family="chart"[^>]*>(?:(?!</style:style>).)*?)'
                               r'(<style:text-properties)',
                               r'\1<style:paragraph-properties style:text-autospace="none"/>\2', s, flags=re.S)
                data = s.encode("utf-8")
            kind = zipfile.ZIP_STORED if it.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(it, data, compress_type=kind)
    os.replace(tmp, odp)


def render():
    """reference.pptx·deck.pptx를 렌더링해 PNG 경로 목록(참고 1장 + 덱 N장)을 돌려준다."""
    if missing_tools():
        raise RenderError(f"{', '.join(missing_tools())} 없음")
    ref, deck = HERE / "reference" / "reference.pptx", HERE / "output" / "deck.pptx"
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        try:
            soffice("odp", work, [ref, deck])
            odps = [work / "reference.odp", work / "deck.odp"]
            if not all(p.exists() for p in odps):
                raise RenderError("LibreOffice가 pptx를 열지 못함 (Impress 설치 필요)")
            for p in odps:
                autospace_off(p)
            soffice("pdf", work, odps)
            pdf_ref, pdf_deck = work / "reference.pdf", work / "deck.pdf"
            if not (pdf_ref.exists() and pdf_deck.exists()):
                raise RenderError("pdf 변환 실패")
            size = ["-png", "-scale-to-x", "1280", "-scale-to-y", "720"]
            subprocess.run(["pdftoppm", *size, "-singlefile", pdf_ref, work / "reference"], check=True, timeout=60)
            subprocess.run(["pdftoppm", *size, pdf_deck, work / "slide"], check=True, timeout=60)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            raise RenderError(f"렌더링 명령 실패: {e}") from e
        slides = sorted(work.glob("slide-*.png"), key=lambda p: int(p.stem.split("-")[1]))
        for old in (HERE / "output").glob("slide-*.png"):
            old.unlink()
        out = [shutil.move(work / "reference.png", HERE / "reference" / "reference.png")]
        out += [shutil.move(p, HERE / "output" / p.name) for p in slides]
    return [Path(p) for p in out]


if __name__ == "__main__":
    try:
        for p in render():
            print(p.relative_to(HERE))
    except RenderError as e:
        sys.exit(f"렌더링하지 못했습니다: {e}")
