# Claude Code로 PPT 찍어내는 법 (Design Tone → Deck → PPTX)

참고 PPT의 **디자인톤을 추출**해서, 내 영역의 슬라이드를 디자인하고, 최종적으로 **`.pptx` 파일로 내보내는** 3단계 워크플로우입니다.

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

## 팁

- **레퍼런스는 1장이면 충분**: 회사 양식, 좋아하는 피칭덱 등 "톤"이 명확한 파일을 고르세요.
- **디자인톤 파일은 저장해두기**: 다음에도 같은 톤을 쓰려면 추출 결과를 md/스크린샷으로 보관했다가 붙여넣으세요. (`design-tone/` 폴더 활용)
- **한 번에 한 단계**: 한 프롬프트로 추출+생성+출력을 한 번에 시키면 품질이 떨어집니다. 단계마다 결과 확인 후 진행.
- **PPTX는 마감 용도**: 스킬로 나온 pptx는 요소 위치가 어긋날 수 있으니 최종 정렬/검수는 PowerPoint에서.

## 라이선스

개인 사용 freely. 참고 링크:
- [anthropics/skills](https://github.com/anthropics/skills)
- [Claude Skills 문서](https://support.claude.com/en/articles/12512180-using-skills-in-claude)
