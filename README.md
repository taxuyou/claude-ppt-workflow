# Claude Code로 PPT 찍어내는 법 (Design Tone → Deck → PPTX)

참고 PPT의 **디자인톤을 추출**해서, 내 영역의 슬라이드를 디자인하고, 최종적으로 **`.pptx` 파일로 내보내는** 3단계 워크플로우입니다.

![예제 출력 슬라이드 1/3: 사내 도서 추천 서비스 개선안 현황 — 핵심 지표 19%, 원인 요약, 월별 클릭률 막대 차트](example/output/slide-1.png)

<sub>예제 덱(<code>example/output/deck.pptx</code>) 1/3장 실제 렌더 결과(1280×720, 가상 데이터). 전체 3장은 <a href="example/output/"><code>example/output/</code></a>에 있습니다.</sub>

```
[참고 PPT] --(/design)--> [디자인톤/디자인 시스템] --(슬라이드 생성)--> [아티팩트 Deck] --(pptx skill)--> [발표용 .pptx]
```

## 사전 준비

| 항목 | 설명 |
|---|---|
| Claude 계정 | 유료 플랜 (Design / 아티팩트 사용 가능해야 함) |
| Claude Code | 터미널에서 실행하는 CLI |
| pptx 스킬 | Anthropic 공식 문서 스킬 (아래 설치법) |

pptx 스킬은 Claude Code에서 아래 명령으로 설치합니다.

```
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills
```

> 출처: [anthropics/skills](https://github.com/anthropics/skills) — `skills/pptx`가 Claude의 문서 생성 기능 뒤에 실제로 쓰이는 스킬입니다.

## 3단계 워크플로우

### Step 1. `/design`으로 디자인톤 추출

Claude Code(또는 Claude)에서 `/design`을 호출한 뒤, **레퍼런스 PPT 파일을 첨부**하고 디자인톤 추출을 명령합니다.

> `/design` 실행 → 참고.pptx 첨부 → "이 파일의 디자인톤(색 palette, 타이포, 여백, 레이아웃 규칙)을 추출해줘"

결과로 색상 팔레트·폰트 위계·레이아웃 규칙이 정리된 **디자인 시스템(아티팩트)** 이 나옵니다.

프롬프트 템플릿: [`prompts/step1-design-tone.md`](prompts/step1-design-tone.md)

### Step 2. 해당 디자인톤으로 내 영역 PPT 생성

추출된 디자인톤을 그대로 유지하면서, **본인 업무 영역의 슬라이드**를 만들어달라고 합니다.

> "앞에서 추출한 디자인톤으로 ○○ 영역 실적/계획 발표 자료를 만들어줘. 슬라이드 구성: 표지 / 요약 / 본론 N장 / 마무리"

슬라이드별 문구·차트 종류·이미지 배치까지 지시할수록 결과가 좋아집니다.

프롬프트 템플릿: [`prompts/step2-deck-generate.md`](prompts/step2-deck-generate.md)

### Step 3. pptx 스킬로 파일 출력

Claude Code에서 **pptx 스킬을 사용**해 확정된 디자인을 실제 `.pptx` 파일로 뽑아달라고 합니다.

> "pptx 스킬 사용해서 지금 디자인 그대로 .pptx 파일로 생성해줘"

PowerPoint에서 열어서 폰트·차트만 최종 마감하면 끝.

프롬프트 템플릿: [`prompts/step3-pptx-export.md`](prompts/step3-pptx-export.md)

## 예제

[`example/`](example/)에 세 단계의 결과물을 하나씩 넣어 두었습니다. 참고 슬라이드와 덱의 주제("사내 도서 추천 서비스 개선안")·수치는 모두 예제용으로 만든 가상의 내용입니다.

| 단계 | 파일 | 내용 |
|---|---|---|
| 참고 PPT | [`example/reference/`](example/reference/) | 예제용으로 만든 1장짜리 참고 슬라이드(.pptx)와 렌더 이미지 |
| Step 1 결과 | [`example/design-tone.md`](example/design-tone.md) | 글자 크기·여백·그리드·색·강조 규칙 |
| Step 2–3 결과 | [`example/output/`](example/output/) | 규칙대로 만든 3장짜리 `deck.pptx`(텍스트 상자·차트 객체·발표자 노트)와 렌더 이미지 |

- `design-tone.md`는 Step 1 프롬프트가 요구하는 형식에 맞춰 직접 작성한 결과 예시입니다. 도구가 자동으로 추출한 결과가 아닙니다.
- 실제 워크플로우에서는 Claude가 아티팩트 덱을 만든 뒤 pptx 스킬로 내보냅니다. 이 예제는 누구나 같은 결과를 다시 만들 수 있도록 `build_example.py`(python-pptx)가 규칙 파일을 읽어 `.pptx`를 직접 만듭니다.
- 글꼴은 Pretendard로 지정만 되어 있고 파일에 포함하지 않았습니다. 설치되지 않은 PC에서는 다른 글꼴로 보입니다.

다시 만들기:

```
pip install python-pptx
python example/build_example.py
```

`design-tone.md` 맨 아래 JSON 값(글자 크기, 여백 등)을 바꾸고 다시 실행하면 참고 슬라이드와 덱이 함께 바뀝니다. 실행이 끝나면 두 파일을 다시 열어 여백·12단 그리드·글자 크기·색·강조 횟수가 규칙 안에 있는지 검사합니다.
PNG는 Pretendard를 설치한 환경에서 [`example/render.py`](example/render.py)로 렌더링했습니다(LibreOffice로 pdf 변환 → `pdftoppm -png`). 이때 LibreOffice가 한글과 숫자·영문 사이에 자동으로 넣는 간격은 꺼 둡니다.

### 웹 화면으로 보기

이 예제를 한 화면에서 눌러 보는 로컬 웹 화면도 함께 들어 있습니다. 표준 라이브러리 `http.server`와 HTML 한 장으로 되어 있습니다.

```
pip install python-pptx
python3 example/web.py      # 브라우저에서 http://127.0.0.1:8000
```

- **기준 보기**: `design-tone.md`(직접 작성한 Step 1 결과 예시)의 값을 보여 줍니다. 참고 슬라이드에서 기준을 자동으로 뽑는 기능은 아닙니다.
- **덱 만들기**: `build_example.py`를 실제로 실행하고 그 규칙 검사 결과를 보여 줍니다. LibreOffice(Impress)와 `pdftoppm`이 있으면 `render.py`로 슬라이드 이미지를 새로 만들고, 없으면 저장소에 있는 렌더 이미지를 보여 준다고 화면에 적습니다.
- **PPTX 받기**: 만든 `deck.pptx`를 내려받습니다. 텍스트 상자·차트·발표자 노트 수는 python-pptx로 파일을 다시 열어 센 값입니다.

## 팁

- **레퍼런스는 1장이면 충분**: 회사 양식, 좋아하는 피칭덱 등 "톤"이 명확한 파일을 고르세요.
- **디자인톤 파일은 저장해두기**: 다음에도 같은 톤을 쓰려면 추출 결과를 md/스크린샷으로 보관했다가 붙여넣으세요. (`design-tone/` 폴더 활용)
- **한 번에 한 단계**: 한 프롬프트로 추출+생성+출력을 한 번에 시키면 품질이 떨어집니다. 단계마다 결과 확인 후 진행.
- **PPTX는 마감 용도**: 스킬로 나온 pptx는 요소 위치가 어긋날 수 있으니 최종 정렬/검수는 PowerPoint에서.

## 라이선스

개인 사용 freely. 참고 링크:
- [anthropics/skills](https://github.com/anthropics/skills)
- [Claude Skills 문서](https://support.claude.com/en/articles/12512180-using-skills-in-claude)
