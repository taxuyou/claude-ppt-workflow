# Step 3 — pptx 스킬로 PPTX 출력

## 사전 설치 (1회)
Claude Code에서:
```
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills
```

## 프롬프트

```
pptx 스킬 사용해서, 확정된 지금 디자인 그대로 .pptx 파일로 생성해줘.

조건:
- 슬라이드 크기: 16:9
- 디자인 시스템 색상/폰트 위계 유지 (HEX 그대로)
- 차트 플레이스홀더는 실제 차트 객체로 변환 (값 없으면 예시 데이터 + 주석)
- 슬라이드별 발표자 노트는 speaker notes에 기록
- 파일명: [영역]_[기간]_v1.pptx
```

## 출력 후 마감 (PowerPoint)
- [ ] 폰트 깨짐 확인 (사내 폰트 없으면 대체 폰트 지정)
- [ ] 차트 값 실제 데이터로 교체
- [ ] 요소 정렬·마스터 슬라이드 적용
- [ ] 최종 파일명 규칙 확인

## 트러블슈팅
| 증상 | 대응 |
|---|---|
| 스킬이 인식 안 됨 | `/plugin` 에서 document-skills 설치 여부 확인 |
| 색상이 근사치로 바뀜 | "HEX 코드 [색] 그대로 재적용해줘" 재지시 |
| 글자 초과/겹침 | 해당 슬라이드만 "텍스트 박스 자동 맞춤으로 다시" |
