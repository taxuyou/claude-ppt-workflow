"""design-tone.md 맨 아래 JSON 규칙을 읽어 참고 슬라이드와 3장짜리 예제 덱을 만든다.

    pip install python-pptx
    python build_example.py

만드는 파일: reference/reference.pptx (1장), output/deck.pptx (3장, 발표자 노트 포함)
글자는 모두 편집 가능한 텍스트 상자, 차트는 PowerPoint 차트 객체로 들어간다.
마지막에 두 파일을 다시 열어 여백·12단 그리드·글자 크기·색·강조 횟수가 규칙 안에 있는지 검사한다.
"""
import datetime
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

HERE = Path(__file__).resolve().parent
RULES = re.search(r"```json\n(.*?)\n```", (HERE / "design-tone.md").read_text("utf-8"), re.S)
T = json.loads(RULES.group(1))
M, G, Y, C, S, B = T["margin_cm"], T["grid"], T["y_cm"], T["color"], T["styles"], T["bullet"]
W, H = T["slide_cm"]
COL = (W - M["left"] - M["right"] - G["gutter_cm"] * (G["columns"] - 1)) / G["columns"]
rgb = RGBColor.from_string


# ---------- 규칙을 도형으로 옮기는 함수 ----------

def cols(first, span):
    """그리드의 first번째 단부터 span개 단 → (left, width)"""
    left = M["left"] + (first - 1) * (COL + G["gutter_cm"])
    return Cm(left), Cm(span * COL + (span - 1) * G["gutter_cm"])


def typeface(rpr):
    """라틴(a:latin) 외에 한글(a:ea)·기타(a:cs) 글꼴도 지정한다."""
    rpr.set("lang", "ko-KR")
    prev = rpr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        old = rpr.find(qn(tag))
        if old is not None:
            rpr.remove(old)
        el = rpr.makeelement(qn(tag), {"typeface": T["font"]})
        prev.addnext(el)
        prev = el


def text(slide, span, top, height, paras, style, align=None, accent=False, bullets=False):
    st = S[style]
    left, width = cols(*span)
    tf = slide.shapes.add_textbox(left, Cm(top), width, Cm(height)).text_frame
    tf.word_wrap, tf.auto_size = True, MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate([paras] if isinstance(paras, str) else paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = T["line_spacing"]
        if align:
            p.alignment = align
        if bullets:
            p.space_after = Pt(B["space_after_pt"])
            ppr = p._p.get_or_add_pPr()
            ppr.set("marL", str(Cm(B["indent_cm"])))
            ppr.set("indent", str(-Cm(B["indent_cm"])))
            clr = ppr.makeelement(qn("a:buClr"), {})
            clr.append(clr.makeelement(qn("a:srgbClr"), {"val": C["sub"]}))
            ppr.append(clr)
            ppr.append(ppr.makeelement(qn("a:buChar"), {"char": B["char"]}))
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold = Pt(st["size_pt"]), st["bold"]
        r.font.color.rgb = rgb(C["accent"] if accent else C[st["color"]])
        r.font.name = T["font"]
        typeface(r._r.get_or_add_rPr())


def rule(slide, span, y):
    left, width = cols(*span)
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, left, Cm(y), left + width, Cm(y))
    ln.line.color.rgb, ln.line.width = rgb(C["line"]), Pt(0.75)
    ln._element.remove(ln._element.find(qn("p:style")))  # 테마 스타일(그림자)을 떼어 낸다


def chart_font(font, color):
    font.size, font.name = Pt(S["small"]["size_pt"]), T["font"]
    font.color.rgb = rgb(C[color])
    typeface(font._rPr)


def bars(slide, span, top, height, cats, vals, hi):
    """세로 막대: 범례·세로축·격자 없음, 값 라벨만. hi번째 막대만 포인트 색."""
    data = CategoryChartData(number_format='0"%"')
    data.categories = cats
    data.add_series("값", vals)
    left, width = cols(*span)
    ch = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, left, Cm(top), width, Cm(height), data).chart
    ch.has_legend, ch.has_title = False, False
    chart_font(ch.font, "sub")
    plot = ch.plots[0]
    plot.gap_width, plot.vary_by_categories = 60, False
    ser = plot.series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = rgb(C["bar"])
    point = ser.points[hi].format.fill
    point.solid()
    point.fore_color.rgb = rgb(C["accent"])
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = '0"%"', False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    chart_font(dl.font, "sub")
    va = ch.value_axis
    va.visible, va.has_major_gridlines = False, False
    va.minimum_scale, va.maximum_scale = 0, round(max(vals) * 1.2)
    ca = ch.category_axis
    ca.has_major_gridlines, ca.major_tick_mark = False, XL_TICK_MARK.NONE
    ca.format.line.color.rgb = rgb(C["line"])
    chart_font(ca.tick_labels.font, "sub")


def new_deck(title):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Cm(W), Cm(H)
    cp = prs.core_properties
    cp.title, cp.author, cp.last_modified_by = title, "claude-ppt-workflow example", "build_example.py"
    cp.created = cp.modified = datetime.datetime(2026, 11, 20)
    cp.revision = 1
    return prs


def page(prs, label, title, foot, num, notes=None):
    """모든 슬라이드에 공통인 틀: 라벨 → 제목 → 구분선, 꼬리말(주석 · 쪽 번호)"""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # 빈 레이아웃
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(C["background"])
    foot_h = H - M["bottom"] - Y["footer"]
    text(s, (1, 12), Y["label"], 0.6, label, "small")
    text(s, (1, 12), Y["title"], 1.3, title, "title")
    rule(s, (1, 12), Y["rule"])
    text(s, (1, 9), Y["footer"], foot_h, foot, "small")
    text(s, (10, 3), Y["footer"], foot_h, num, "small", align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def number_with_chart(s, number, caption, subtitle, points, chart_caption, cats, vals, hi):
    """왼쪽 5단: 핵심 수치 + 불릿 3개 / 오른쪽 6단: 막대 차트"""
    y = Y["body"]
    text(s, (1, 5), y, 2.1, number, "number")
    text(s, (1, 5), y + 2.3, 0.6, caption, "small")
    text(s, (1, 5), y + 3.6, 0.9, subtitle, "subtitle")
    text(s, (1, 5), y + 4.8, 6.0, points, "body", bullets=True)
    text(s, (7, 6), y, 0.6, chart_caption, "small")
    bars(s, (7, 6), y + 0.8, 11.4, cats, vals, hi)


# ---------- 내용 (모두 가상의 예시) ----------

def build_reference(path):
    prs = new_deck("참고 슬라이드 (가상의 예시)")
    s = page(prs, "회의실 운영 점검 · 현황", "오후 2~4시에 회의실 예약이 몰립니다",
             "가상의 회사 · 예시 데이터로 만든 참고 슬라이드", "1")
    number_with_chart(
        s, "62%", "평일 예약 가운데 오후 2~4시 비중", "확인한 점",
        ["오전 예약의 절반 이상은 쓰이지 않고 끝납니다",
         "4인실 예약의 70%는 두 명 이하가 씁니다",
         "같은 팀의 반복 예약이 전체의 3분의 1입니다"],
        "시간대별 예약 비중 (%, 평일 4주)",
        ["10시 전", "10~12시", "12~14시", "14~16시", "16시 후"], [4, 14, 12, 62, 8], 3)
    prs.save(path)


def build_deck(path):
    prs = new_deck("사내 도서 추천 서비스 개선안 (예시)")
    name = "사내 도서 추천 서비스 개선안"
    foot = "예시 데이터 · 가상의 사내 서비스"

    s = page(prs, f"{name} · 현황", "추천 목록을 눌러 본 사람은 다섯 명 중 한 명입니다", foot, "1 / 3",
             "지난달 방문자 가운데 추천 목록을 누른 사람은 19%였고, 5월부터 조금씩 줄었습니다.\n"
             "추천이 신간 위주로 고정되어 있고 개인의 대출 이력이 반영되지 않는 점이 원인으로 보입니다.\n"
             "수치는 예제용 가상 데이터입니다.")
    number_with_chart(
        s, "19%", "지난달 추천 목록 클릭률 (방문자 대비)", "원인으로 보이는 점",
        ["추천이 신간 위주라 매달 거의 같습니다",
         "읽은 책과 관심 분야가 반영되지 않습니다",
         "대출 중인 책도 추천되어 바로 빌릴 수 없습니다"],
        "월별 추천 목록 클릭률 (%)",
        ["5월", "6월", "7월", "8월", "9월", "10월"], [24, 23, 22, 21, 20, 19], 5)

    s = page(prs, f"{name} · 개선안", "추천 기준을 세 가지로 바꿉니다", foot, "2 / 3",
             "추천 기준을 읽은 책, 동료 서평, 대출 가능 여부 세 가지로 바꿉니다.\n"
             "세 가지 모두 지금 있는 대출 기록과 서평 데이터로 만들 수 있습니다.\n"
             "목표 30%는 시범 운영에서 확인할 기준값입니다.")
    ideas = [("01", "읽은 책 기준 추천", "최근 대출한 책과 같은 분야의 책을 먼저 보여 줍니다."),
             ("02", "동료 서평 함께 보기", "같은 층 동료가 남긴 한 줄 서평을 추천 옆에 붙입니다."),
             ("03", "빌릴 수 있는 책만", "대출 중인 책은 빼고, 바로 빌릴 수 있는 책부터 보여 줍니다.")]
    y = Y["body"]
    for i, (no, head, body) in enumerate(ideas):
        span = (1 + 4 * i, 4)
        text(s, span, y, 0.6, no, "small")
        text(s, span, y + 0.7, 0.9, head, "subtitle")
        text(s, span, y + 1.8, 2.4, body, "body")
    rule(s, (1, 12), y + 4.6)
    text(s, (1, 12), y + 5.2, 0.6, "목표", "small")
    text(s, (1, 5), y + 5.9, 2.1, "30%", "number")
    text(s, (1, 8), y + 8.2, 0.6, "다음 분기 시범 운영의 추천 목록 클릭률 (지금 19%)", "small")

    s = page(prs, f"{name} · 실행 계획", "한 층에서 시범 운영한 뒤 2월에 확대를 정합니다", foot, "3 / 3",
             "12월에 한 층에서 먼저 적용하고, 1월에 동료 서평과 의견 수집을 더합니다.\n"
             "2월에 클릭률과 의견을 보고 전 층 확대 여부를 정합니다.")
    heads = [((1, 2), "시기"), ((3, 6), "할 일"), ((9, 4), "확인할 것")]
    rows = [("12월", "읽은 책 기준 추천과 대출 가능 필터를 한 층에 먼저 적용합니다.", "추천 목록 클릭률"),
            ("1월", "동료 서평 함께 보기를 더하고 사용자 의견을 모읍니다.", "서평 수, 사용자 의견"),
            ("2월", "결과를 보고 전 층 확대 여부를 정합니다.", "클릭률 30% 달성 여부")]
    for span, head in heads:
        text(s, span, y, 0.6, head, "small")
    rule(s, (1, 12), y + 0.9)
    for i, (when, todo, check) in enumerate(rows):
        top = y + 1.5 + i * 2.4
        text(s, (1, 2), top, 0.9, when, "subtitle", accent=(when == "2월"))  # 결정 시점 한 곳만 강조
        text(s, (3, 6), top, 1.6, todo, "body")
        text(s, (9, 4), top, 1.6, check, "body")
        if i < len(rows) - 1:
            rule(s, (1, 12), top + 1.6)
    prs.save(path)


# ---------- 다시 열어서 규칙 검사 ----------

def check(path):
    prs = Presentation(path)
    cm = lambda v: v / 360000
    step, tol = COL + G["gutter_cm"], 0.01
    on_grid = lambda x: min(x % step, step - x % step) < tol
    allowed = {(st["size_pt"], st["bold"]) for st in S.values()}
    palette = set(C.values())
    errors, sizes, accents = [], set(), []
    if abs(cm(prs.slide_width) - W) > tol or abs(cm(prs.slide_height) - H) > tol:
        errors.append("슬라이드 크기가 규칙과 다름")
    for n, slide in enumerate(prs.slides, 1):
        accent_boxes = bullets = 0
        for sh in slide.shapes:
            l, t, w, h = (cm(v) for v in (sh.left, sh.top, sh.width, sh.height))
            where = f"{n}쪽 '{sh.text_frame.text[:12] if sh.has_text_frame else sh.name}'"
            if l < M["left"] - tol or l + w > W - M["right"] + tol or t < M["top"] - tol or t + h > H - M["bottom"] + tol:
                errors.append(f"{where}: 여백 밖")
            if not (on_grid(l - M["left"]) and on_grid(l + w - M["left"] + G["gutter_cm"])):
                errors.append(f"{where}: 그리드 단 경계에 맞지 않음")
            if not sh.has_text_frame:
                continue
            accent = False
            for p in sh.text_frame.paragraphs:
                bullets += p._p.find(f"{qn('a:pPr')}/{qn('a:buChar')}") is not None
                for r in p.runs:
                    f, ea = r.font, r._r.rPr.find(qn("a:ea"))
                    color = str(f.color.rgb)
                    sizes.add(f.size.pt)
                    accent |= color == C["accent"]
                    if (f.size.pt, bool(f.bold)) not in allowed or color not in palette:
                        errors.append(f"{where}: 규칙에 없는 글자 스타일 {f.size.pt}pt {color}")
                    if f.name != T["font"] or ea is None or ea.get("typeface") != T["font"]:
                        errors.append(f"{where}: 글꼴이 {T['font']}가 아님")
            accent_boxes += accent
        accents.append(accent_boxes)
        if accent_boxes > T["accent_per_slide"]:
            errors.append(f"{n}쪽: 포인트 색이 {accent_boxes}곳")
        if bullets > B["max_per_slide"]:
            errors.append(f"{n}쪽: 불릿 {bullets}개")
    rel = path.relative_to(HERE)
    print(f"{rel}: {len(prs.slides)}장 · 글자 크기 {sorted(int(s) for s in sizes)}pt · 쪽별 포인트 색 {accents}곳 · "
          + ("여백/그리드/글꼴/색 규칙 통과" if not errors else "규칙 위반"))
    for e in errors:
        print("  -", e)
    return not errors


if __name__ == "__main__":
    ref, deck = HERE / "reference" / "reference.pptx", HERE / "output" / "deck.pptx"
    ref.parent.mkdir(exist_ok=True)
    deck.parent.mkdir(exist_ok=True)
    build_reference(ref)
    build_deck(deck)
    sys.exit(0 if check(ref) & check(deck) else 1)
