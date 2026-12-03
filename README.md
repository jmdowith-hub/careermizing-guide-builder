# 커리어마이징 자료집 빌더

노션에 쓴 자료집을 **커리어마이징 자료집 페이지(`careermizing.com/guide/…`)용 HTML**로 바꿔주는 스킬이에요.
내용 파일(JSON) 하나만 채우면 디자인, 30초 테스트, 따라다니는 하단 CTA, 모바일 최적화, GA 측정 속성이 들어간 HTML과 zip이 만들어져요.

![자료집 모바일 화면](docs/images/overview.png)

---

## 작업 흐름

```mermaid
flowchart LR
  A["① 노션에 자료집 작성"] --> B["② Claude / Aside에<br>노션 내용 + 링크 입력"]
  B --> C["내용 JSON 채우기"]
  C --> D["build_guide.py 실행<br>HTML + zip 생성"]
  D --> E["③ 개발팀에 zip 전달"]
  E --> F["/guide/slug 배포"]
```

| 단계 | 누가 | 결과물 |
|---|---|---|
| ① 노션 자료집 작성 | 마케팅 | 노션 문서 + **링크 목록(이름 + 주소)** |
| ② 양식 적용 | Claude / Aside (이 스킬) | `자료집_<이름>.html`, `.zip`, 개발팀 요청 메시지 |
| ③ 배포 | 개발팀 | `https://www.careermizing.com/guide/<slug>` |

> 노션 글을 복사해서 붙여넣으면 링크 주소가 빠져요. 링크는 **"이름 + 주소" 목록으로 따로** 붙여주세요.

---

## 사용 방법

### 1) Claude에서 쓰기
1. 저장소에서 **Code → Download ZIP**으로 내려받아요.
2. 압축을 풀고 폴더 이름을 `careermizing-guide-builder`로 바꾼 뒤, 그 폴더를 다시 zip으로 압축해요.
3. Claude 설정의 **Skills** 메뉴에서 zip을 업로드해요. (메뉴 위치는 Claude 버전에 따라 다를 수 있어요.)
4. 대화창에 이렇게 입력해요.

```
자료집 만들어줘.
[노션 본문 붙여넣기]

링크
OK금융그룹
https://...
https://...  (두 번째 주소는 대체 링크)

slug: intern-jobs-2026-12
utm_campaign: 인턴_신입_공고20
utm_content: 직무별_공고_자료집
```

### 2) Aside에서 쓰기
이 폴더를 `~/.aside/u/0/skills/user/careermizing-guide-builder/`에 넣으면 돼요. "자료집 만들어줘"라고 하면 자동으로 이 스킬을 써요.
Aside는 브라우저로 모바일·PC 화면과 링크 열림까지 확인해줘요.

### 3) 직접 실행하기
Python 3만 있으면 돼요(추가 설치 없음).

```bash
cp assets/example-content.json my-guide.json   # 예시를 복사해서 내용 바꾸기
python3 scripts/build_guide.py my-guide.json --out 자료집_내이름.html --zip
```

```
✅ 자료집_내이름.html (51KB)
 - 주소: https://www.careermizing.com/guide/intern-jobs-2026-12
 - 테스트: 질문 2개, 유형 6개
 - 섹션 4개, 목록 링크 50개, FAQ 2개
 - CTA header: https://www.careermizing.com/experience?utm_source=meta&...
 - CTA bottom: https://www.careermizing.com/experience?utm_source=meta&...
 - CTA sticky: https://www.careermizing.com/cover-letter?utm_source=meta&...
 - zip: 자료집_내이름.zip
```

---

## 페이지 구성

| 영역 | 내용 |
|---|---|
| 상단 | 공식 로고, "무료로 시작하기"(경험정리) |
| 첫 화면 | 제목, 한 줄 소개, 📌 기준일 안내 |
| 30초 테스트 | 관심 분야 → **유형 결과 + 먼저 볼 링크 2개**, 신경 쓰이는 것 → **꼭 확인할 것** |
| 바로 가기 | 섹션으로 이동하는 버튼 |
| 가이드 (읽기 전용) | 목록(공고·사이트), 키워드 표, 기준, 예시 / 확인 리스트 / FAQ |
| 마무리 | 커리어마이징 CTA(경험정리), 안내 문구 |
| 하단 고정 바 | 공고 목록부터 나타나고 맨 아래에서 숨음, 닫기 가능 (자기소개서) |

| 모바일: 테스트 | 모바일: 결과 | 모바일: 목록 + 하단 바 |
|---|---|---|
| ![](docs/images/mobile-quiz.png) | ![](docs/images/mobile-result.png) | ![](docs/images/mobile-list.png) |

| PC: 첫 화면 | PC: 하단 바 |
|---|---|
| ![](docs/images/desktop.png) | ![](docs/images/desktop-sticky.png) |

완성 예시: [`examples/intern-jobs-2026-12.html`](examples/intern-jobs-2026-12.html) (내려받아 브라우저로 열어보세요)

---

## 내용 파일(JSON) 작성법

전체 예시는 [`assets/example-content.json`](assets/example-content.json)(12월 인턴·신입 채용공고 20개 편)이에요. 텍스트에는 `<b>`, `<br>`만 쓸 수 있어요.

| 항목 | 설명 |
|---|---|
| `slug` | 페이지 주소. 영문 소문자·숫자·하이픈 (`intern-jobs-2026-12`) |
| `title` / `description` | 제목(25자 이내) / 검색 결과용 한 문장 |
| `hero` | `tag`(상단 라벨), `intro`(소개), `notice`(📌 기준일 안내) |
| `quiz` | 테스트 질문·유형·확인할 것 (아래 참고) |
| `sections` | 가이드 본문 블록 목록 (아래 참고) |
| `checklist` | 마지막 확인 리스트 |
| `faq` | `q`, `a` 목록 |
| `end` | 마무리 문구와 버튼 |
| `disclaimer` | 맨 아래 안내 문구 |
| `cta` | UTM과 버튼별 연결 페이지 |

### 가이드 블록(`sections`) 종류

| type | 언제 | 주요 필드 |
|---|---|---|
| `list` | 링크가 달린 공고·사이트 목록 | `items[]`: `name`, `tag`, `desc`, `deadline`, `url`, `alt_url`, `button` / `open`, `summary` |
| `keywords` | 검색어·키워드 표 | `rows[]`: `label`, `groups[]`(`name`, `words`) |
| `criteria` | 비교 기준·순서 | `items[]`(`title`, `desc`), `note` |
| `example` | 예시 박스 | `label`, `lines[]` |
| `text` | 짧은 문단 | `paragraphs[]` |

모든 블록에 `nav`(바로 가기 버튼 이름)와 `warn`(주의 박스)을 넣을 수 있어요.

```json
{
  "type": "list",
  "nav": "문과 공고",
  "title": "문과 계열 추천 채용공고 10개",
  "summary": "문과 계열 공고 10개 · 마감 빠른 순",
  "open": true,
  "items": [
    { "name": "OK금융그룹", "tag": "채용형 인턴", "desc": "기업·개인금융, 경영관리",
      "deadline": "12/6(일)", "url": "https://...", "alt_url": "https://...", "button": "공고" }
  ]
}
```

### 30초 테스트(`quiz`)

- 질문 `key: "type"` → `types`(유형 결과), `key: "tip"` → `tips`(꼭 확인할 것). 검색어 추천이 필요하면 `key: "kw"` + `keywords`를 추가해요.
- 선택지의 `v` 값과 `types` / `tips`의 키 이름이 같아야 결과가 나와요.
- 유형마다 `links` 2개는 **본문 목록에 있는 항목**에서 골라요.

```json
"types": {
  "mkt": { "title": "📣 마케팅·광고형", "desc": "…",
           "links": [{ "name": "에코마케팅", "desc": "퍼포먼스 마케팅 · 인턴·신입 · 마감 12/10(목)", "url": "https://..." }] }
},
"tips": { "due": "이번 20개 공고는 12/5(토)부터 12/16(수) 사이에 마감돼요. …" }
```

### CTA와 UTM(`cta`)

```json
"cta": {
  "utm": { "source": "meta", "medium": "dm", "campaign": "인턴_신입_공고20", "content": "직무별_공고_자료집" },
  "header": { "text": "무료로 시작하기", "page": "experience" },
  "bottom": { "page": "experience" },
  "sticky": { "title": "📝 마감 전에 자소서 초안부터 준비하세요", "sub": "…", "button": "무료로 시작하기", "page": "cover-letter" }
}
```
`page` 대신 `url`을 쓰면 그 주소를 그대로 써요. 버튼 문구는 연결 페이지에 맞춰요(경험정리 ↔ 경험 정리, 자기소개서 ↔ 자소서 준비).

---

## 빌드가 막아주는 실수

아래 문제가 있으면 HTML을 만들지 않고 고칠 목록을 보여줘요.

- 빈칸 `[…]`이 남아 있음 (링크를 아직 못 받았으면 `--allow-placeholders`로 초안만 생성)
- 링크가 `https://`로 시작하지 않음
- 테스트 선택지에 연결된 결과가 없음
- 필수 항목 누락, slug 형식 오류
- 제목이 25자를 넘으면 경고

## 작성 규칙

- 아래 가이드는 **읽기 전용**이에요. 체크박스·입력칸·빈 비교표는 넣지 않아요.
- 이모지는 테스트 선택지, 유형 이름 앞 1개, 📌 안내, 📝 하단 바에만 써요.
- 회사명·직무·마감일은 노션 표기를 그대로 써요. 확인되지 않은 혜택·수치는 넣지 않아요.

## 측정 (GTM `data-track`)

| 이벤트 | 위치 |
|---|---|
| `guide_cta_click` | 커리어마이징 버튼 (`data-cta`: `header` / `bottom` / `sticky`) |
| `guide_site_open` | 공고·사이트·대체 링크 |
| `guide_quiz_answer` | 테스트 선택지 |
| `guide_sticky_close` | 하단 바 닫기 |

GTM에서 각 이벤트의 클릭 트리거를 만들어야 집계돼요.

## 개발팀 전달

zip과 함께 [`SKILL.md`](SKILL.md)의 **③ 개발팀 전달** 메시지를 채워서 보내요. 핵심은 이렇습니다.

- HTML 1개를 사이트 공통 헤더/푸터 없이 그대로 `/guide/<slug>`에 배포
- GTM(GTM-KCPF2NXN) 로드, sitemap.xml 추가

---

## 폴더 구조

```
careermizing-guide-builder/
├── SKILL.md                  # Claude/Aside가 읽는 작업 지침
├── scripts/build_guide.py    # 빌드 스크립트 (Python 표준 라이브러리만 사용)
├── assets/
│   ├── guide.css             # 디자인
│   ├── quiz.js               # 30초 테스트
│   ├── sticky.js             # 하단 고정 바
│   └── example-content.json  # 예시 내용 (12월 채용공고 20개)
├── examples/                 # 완성 예시 HTML
└── docs/images/              # README 이미지
```

디자인을 바꾸려면 `assets/guide.css`를 고치고, 예시로 다시 빌드해서 확인해요.
