---
name: "careermizing-guide-builder"
description: "커리어마이징 자료집(가이드) 배포용 HTML 제작. 노션에 작성한 자료집 내용을 유형 테스트형 자료집 양식(30초 테스트 + 읽기 전용 가이드 + 따라다니는 하단 CTA)으로 변환해 HTML과 zip을 만들고 개발팀 전달 메시지까지 준비한다. '자료집 만들어줘', '노션 자료집 HTML로', '자료집 양식 적용', '/guide 배포용' 같은 요청에 사용."
---

# 커리어마이징 자료집 빌더

작업 순서: **① 노션 자료집 작성(사용자) → ② 노션 내용을 양식에 적용해 산출물 완성(이 스킬) → ③ 개발팀 전달·배포**

디자인·스크립트는 `assets/`에 고정돼 있다. 편마다 바뀌는 건 내용 JSON 하나뿐이다. HTML을 직접 손으로 고치지 말고 JSON을 채운 뒤 `scripts/build_guide.py`로 만든다.

## ② 산출물 만들기

### 1. 입력 받기
- 노션 본문(붙여넣기 또는 노션 URL). 노션 텍스트를 붙여넣으면 링크 주소가 빠지므로, **링크는 "이름 + 주소" 목록으로 따로** 받는다.
- 비어 있으면 사용자에게 한 번에 묻는다:
  - 페이지 주소 slug: 영문 소문자·숫자·하이픈 (예: `intern-jobs-2026-12`)
  - UTM: `utm_campaign`, `utm_content` (source=meta, medium=dm이 기본)
  - CTA 랜딩: 기본값은 상단·하단 = `experience`, 따라다니는 바 = `cover-letter`
- 노션 URL만 받았는데 노션 세션이 없으면(`No token_v2 cookie`), 본문과 링크를 붙여달라고 요청한다.

### 2. 내용 JSON 채우기
`assets/example-content.json`(12월 인턴·신입 채용공고 20개 편)을 복사해 `<slug>.json`으로 만들고 값을 바꾼다. 노션 → JSON 대응:

| 노션 | JSON |
|---|---|
| 제목 | `title` (25자 이내), `description`(검색용 한 문장) |
| 상단 안내·기준일 | `hero.intro`, `hero.notice`("📌 YYYY년 M월 D일 게시물 기준…"), `disclaimer` |
| 링크 달린 표·목록(공고, 사이트) | `sections[]` type `list` · items: `name`, `tag`, `desc`, `deadline`, `url`, `alt_url`, `button` |
| 검색어·키워드 표 | type `keywords` · rows: `label`, groups[`name`, `words`] |
| 비교 기준·순서 | type `criteria` · items(`title`, `desc`) + `note` |
| 예시 | type `example` · `label`, `lines` |
| 제도·정책 설명(금액·대상표·신청 절차·제도별 FAQ) | type `detail` · `blocks[]`(각 블록: `h` 소제목, `p`, `table{head,rows}` → 모바일 카드, `bullets`, `steps`, `example`, `note`, `faq`) + `links[]`(`name`,`desc`,`url`) + `warn` |
| 주의·마지막 확인 | `checklist.items` |
| Q&A | `faq` (노션에 없으면 노션 안내 문구를 질문형으로 바꾼 1~2개만) |
| 마무리 문구 | `end` |

`detail` 예시는 취업 지원 제도 4가지 편(`job-support-programs-2026`) 구성 참고: 한눈에 보기(표) → 제도별 섹션 1개씩 → 체크리스트.
섹션마다 `nav`를 넣으면 상단 "바로 가기" 버튼이 생긴다. 공고 목록은 `open: true`, 보조 목록(추천 사이트 등)은 `false`.

### 3. 테스트(quiz) 설계
- 질문은 기본 2개: `key: "type"`(관심 분야 → 유형) + `key: "tip"`(신경 쓰이는 것 → 꼭 확인할 것). 검색어 추천이 필요할 때만 `key: "kw"` 질문과 `keywords`를 추가한다.
- 유형은 4~6개, 노션 목록 항목에서 나눈다. 각 유형의 `links` 2개는 **노션 목록에 있는 항목과 주소만** 쓴다.
- 유형 `desc`와 `tips`는 노션 내용에서 확인되는 사실만 쓴다(개수·날짜는 직접 세어서).
- `resultLabels`: `["① 먼저 볼 ○○ 2개", "② 꼭 확인할 것"]`

### 4. 작성 규칙
- 아래 가이드는 **읽기 전용**: 체크박스·입력칸·O/X·빈 비교표를 넣지 않는다. 노션의 빈 비교표는 criteria의 `note`("메모장에 적을 항목: …")로 바꾼다.
- 결과 공유 버튼은 넣지 않는다(양식에서 제거됨).
- 이모지는 테스트 선택지, 유형 이름 앞 1개, 상단 📌 안내, 하단 바 📝에만 쓴다.
- CTA 문구는 랜딩과 맞춘다: `experience` → 경험 정리, `cover-letter` → 자기소개서 준비.
- 확인되지 않은 혜택·수치(예: 크레딧 지급, 합격률)는 넣지 않는다.
- 회사명·직무·마감일·형태는 노션 표기를 그대로 쓴다.

### 5. 빌드
```bash
python3 <skill>/scripts/build_guide.py <slug>.json --out 자료집_<이름>.html --zip
```
- 빈칸 `[..]`, 잘못된 링크, 결과가 연결 안 된 선택지가 있으면 빌드가 멈춘다. 오류 목록을 고친 뒤 다시 돌린다. 링크를 아직 못 받았을 때만 `--allow-placeholders`로 초안을 만든다.
- 출력된 CTA 3개 주소를 사용자에게 보여준다.

### 6. 확인
브라우저에서 390px·1440px로 연다(`openTab('about:blank')` 후 `page.goto('file://…')`).
- 가로 넘침 없음, 390px 첫 화면에 Q1 선택지가 다 보임
- 유형별로 테스트를 끝까지 눌러 결과(유형명, 링크 2개, 확인할 것)가 나옴
- 스크롤하면 하단 바가 공고 목록부터 나타나고 맨 아래 CTA 근처에서 숨음
- 링크는 `fetch`로 상태 확인, 403은 봇 차단일 수 있어 브라우저로 직접 열어 확인
- CTA는 GA 오염을 막기 위해 실제로 클릭하지 않는다

결과로 HTML·zip 경로, 확인 결과, 모바일 스크린샷을 전달한다.

## ③ 개발팀 전달
zip과 함께 아래 메시지를 초안으로 준다(채워서).

```
[자료집 배포 요청] <제목>
- 파일: 자료집_<이름>.zip (HTML 1개, 단독 실행)
- 배포 주소: https://www.careermizing.com/guide/<slug>
- 외부 리소스: Pretendard 폰트(cdn.jsdelivr.net), 로고(/header-logo.svg)
- 파일 내용은 수정 없이 그대로 올려주세요. GTM(GTM-KCPF2NXN)이 이 경로에도 로드되어야 합니다.
- 측정 속성(data-track): guide_cta_click(data-cta: header / bottom / sticky), guide_site_open, guide_quiz_answer, guide_sticky_close
- 요청: sitemap.xml에 주소 추가, 배포 후 URL 공유
```
