# 디자인 시스템 — 예제 참고 슬라이드

> 이 파일은 [Step 1 프롬프트](../prompts/step1-design-tone.md)가 요구하는 형식(1~5 항목 + 재사용용 md)에 맞춘 **결과 예시**입니다.
> 도구가 자동으로 뽑아낸 결과가 아니라, 예제용으로 만든 가상의 참고 슬라이드(`reference/reference.pptx`)의 기준을 직접 적은 것입니다.
> 맨 아래 JSON 블록은 `build_example.py`가 읽는 값입니다. 숫자를 바꾸고 다시 실행하면 참고 슬라이드와 덱이 함께 바뀝니다.

## 1. Color Palette

| 역할 | HEX | 쓰는 곳 |
|---|---|---|
| 텍스트 | `#33291F` | 제목, 소제목, 본문 |
| 보조 텍스트 | `#75664F` | 라벨, 캡션, 꼬리말, 차트 값, 불릿 기호 |
| 포인트 | `#1A1410` | 슬라이드마다 한 곳 (강조 규칙 참고) |
| 구분선 | `#DDD2BF` | 제목 아래 선, 표의 행 구분 |
| 차트 기본 막대 | `#D8CCB7` | 강조하지 않는 막대 |
| 배경 | `#FBF8F1` | 전체 |

## 2. Typography

- 글꼴은 Pretendard 한 가지, 굵기는 Regular와 Bold 두 가지만 쓴다.
- 크기 위계: 핵심 수치 44pt Bold / 제목 28pt Bold / 소제목 18pt Bold / 본문 16pt Regular / 라벨·캡션·꼬리말 12pt Regular
- 제목 : 본문 = 28 : 16 (1.75배). 줄 간격 1.3.

## 3. Layout Rules (16:9, 33.87 × 19.05 cm)

- 여백: 좌우 1.6 cm, 위 1.4 cm, 아래 1.2 cm. 모든 요소는 이 안쪽에 둔다.
- 그리드: 12단, 단 사이 0.4 cm (한 단 약 2.19 cm). 요소의 왼쪽·오른쪽 끝은 단 경계에 맞춘다.
- 세로 위치: 라벨 1.4 cm → 제목 2.1 cm → 구분선 3.7 cm → 본문 시작 4.4 cm → 꼬리말 17.35 cm
- 제목: 왼쪽 정렬, 한 줄, 결론을 문장으로 쓴다. 제목 위 라벨에 자료 이름과 장 이름을 적는다.
- 불릿: `•` (보조 텍스트색), 내어쓰기 0.5 cm, 슬라이드당 3개 이하.
- 꼬리말: 왼쪽에 출처·주석, 오른쪽에 쪽 번호.

## 4. Graphic Style

- 차트: 세로 막대. 범례·세로축·격자선 없이 값 라벨만 표시한다.
- 막대는 `#D8CCB7`, 핵심 수치에 해당하는 막대 하나만 `#1A1410`.
- 아이콘·그림자·둥근 모서리·사진은 쓰지 않는다.

## 5. Tone & Mood

- 미니멀한 업무 보고용. 미색 종이 배경에 글자와 숫자로 말한다.

## 강조 규칙

- 포인트 색은 슬라이드마다 **한 곳**에만 쓴다 (핵심 수치 하나, 또는 결정 시점 하나). 차트가 있으면 그 수치에 해당하는 막대도 같은 색으로 칠한다.
- Bold는 핵심 수치·제목·소제목에만 쓴다. 본문 문장 안의 단어는 굵게 하거나 색을 바꾸지 않는다.

## 토큰 (build_example.py가 읽는 값)

```json
{
  "font": "Pretendard",
  "slide_cm": [33.867, 19.05],
  "margin_cm": {"left": 1.6, "right": 1.6, "top": 1.4, "bottom": 1.2},
  "grid": {"columns": 12, "gutter_cm": 0.4},
  "y_cm": {"label": 1.4, "title": 2.1, "rule": 3.7, "body": 4.4, "footer": 17.35},
  "line_spacing": 1.3,
  "bullet": {"char": "•", "indent_cm": 0.5, "space_after_pt": 8, "max_per_slide": 3},
  "color": {"text": "33291F", "sub": "75664F", "accent": "1A1410", "line": "DDD2BF", "bar": "D8CCB7", "background": "FBF8F1"},
  "styles": {
    "number":   {"size_pt": 44, "bold": true,  "color": "accent"},
    "title":    {"size_pt": 28, "bold": true,  "color": "text"},
    "subtitle": {"size_pt": 18, "bold": true,  "color": "text"},
    "body":     {"size_pt": 16, "bold": false, "color": "text"},
    "small":    {"size_pt": 12, "bold": false, "color": "sub"}
  },
  "accent_per_slide": 1
}
```
