#!/usr/bin/env python3
"""커리어마이징 자료집 HTML 빌더 (유형 테스트형 양식).

사용법:
  python3 build_guide.py content.json --out 자료집_이름.html [--zip]

content.json 형식은 ../assets/example-content.json 참고.
표준 라이브러리만 사용한다.
"""
import argparse, html, json, re, sys, zipfile
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SITE = "https://www.careermizing.com"
LOGO = SITE + "/header-logo.svg"
FONT = "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"
ALLOWED_TAGS = ("b", "strong", "br")
PLACEHOLDER = re.compile(r"\[[^\]\n]{1,40}\]")

errors, warnings = [], []


def safe(text):
    """텍스트를 이스케이프하고 <b>, <strong>, <br>만 살린다."""
    t = html.escape(str(text or ""), quote=False)
    for tag in ALLOWED_TAGS:
        t = re.sub(rf"&lt;(/?){tag}\s*/?&gt;", rf"<\1{tag}>", t)
    return t


def attr(url):
    return html.escape(url, quote=True)


def check_url(url, where):
    if not isinstance(url, str) or not re.match(r"^https?://", url):
        errors.append(f"링크 형식 오류 ({where}): {url!r}")


def cta_url(cfg, utm):
    if cfg.get("url"):
        return cfg["url"]
    page = cfg.get("page", "").strip("/")
    q = "&".join(f"utm_{k}={quote(str(utm.get(k, '')), safe='')}" for k in ("source", "medium", "campaign", "content"))
    return f"{SITE}/{page}?{q}"


def scan_placeholders(obj, path="content"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not k.startswith("_"):
                scan_placeholders(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            scan_placeholders(v, f"{path}[{i}]")
    elif isinstance(obj, str) and PLACEHOLDER.search(obj):
        errors.append(f"빈칸 남음 ({path}): {PLACEHOLDER.search(obj).group(0)}")


def validate(c):
    for key in ("slug", "title", "description", "hero", "quiz", "sections", "checklist", "faq", "end", "disclaimer", "cta"):
        if key not in c:
            errors.append(f"필수 항목 없음: {key}")
    if errors:
        return
    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", c["slug"]):
        errors.append(f"slug는 영문 소문자·숫자·하이픈만: {c['slug']}")
    if len(c["title"]) > 25:
        warnings.append(f"제목이 25자를 넘어요 ({len(c['title'])}자)")
    q = c["quiz"]
    keys = [x.get("key") for x in q.get("questions", [])]
    if "type" not in keys or "tip" not in keys:
        errors.append("테스트 질문에 key 'type'(유형)과 'tip'(확인할 것)이 모두 있어야 해요")
    for qq in q.get("questions", []):
        table = {"type": q.get("types", {}), "tip": q.get("tips", {}), "kw": q.get("keywords", {})}.get(qq.get("key"))
        for o in qq.get("options", []):
            if table is not None and o.get("v") not in table:
                errors.append(f"선택지 '{o.get('label')}'(v={o.get('v')})에 연결된 결과가 없어요 ({qq.get('key')})")
    for k, t in q.get("types", {}).items():
        if not t.get("links"):
            errors.append(f"유형 {k}에 추천 링크가 없어요")
        for i, l in enumerate(t.get("links", [])):
            check_url(l.get("url"), f"quiz.types.{k}.links[{i}]")
    for si, s in enumerate(c["sections"]):
        if s.get("type") not in ("list", "keywords", "criteria", "example", "text", "detail"):
            errors.append(f"sections[{si}] type 오류: {s.get('type')}")
        for ii, it in enumerate(s.get("items", []) if s.get("type") == "list" else []):
            check_url(it.get("url"), f"sections[{si}].items[{ii}].url")
            if it.get("alt_url"):
                check_url(it["alt_url"], f"sections[{si}].items[{ii}].alt_url")
        for li, l in enumerate(s.get("links", []) if s.get("type") == "detail" else []):
            check_url(l.get("url"), f"sections[{si}].links[{li}].url")
    for k in ("header", "bottom", "sticky"):
        check_url(cta_url(c["cta"].get(k, {}), c["cta"].get("utm", {})), f"cta.{k}")
    scan_placeholders(c)


def render_block(b):
    """detail 섹션의 블록 하나: h(소제목) → p → table → bullets → steps → example → note → faq 순서로 그린다."""
    out = ""
    if b.get("h"):
        out += f'<h3>{safe(b["h"])}</h3>'
    if b.get("p"):
        out += "".join(f'<p class="sd">{safe(x)}</p>' for x in ([b["p"]] if isinstance(b["p"], str) else b["p"]))
    if b.get("table"):
        head, rows = b["table"]["head"], b["table"]["rows"]
        cards = []
        for r in rows:
            kv = "".join(f'<div><small>{safe(head[i])}</small><span>{safe(v)}</span></div>' for i, v in enumerate(r[1:], 1))
            cards.append(f'<div class="tc"><b>{safe(r[0])}</b>{kv}</div>')
        out += '<div class="tcs">' + "".join(cards) + "</div>"
    if b.get("bullets"):
        out += '<ul class="bl">' + "".join(f"<li>{safe(x)}</li>" for x in b["bullets"]) + "</ul>"
    if b.get("steps"):
        out += '<ol class="qs st">' + "".join(f'<li><i>{i}</i><div><span>{safe(x)}</span></div></li>' for i, x in enumerate(b["steps"], 1)) + "</ol>"
    if b.get("example"):
        out += f'<div class="ex"><small>{safe(b.get("example_label", "예시"))}</small><br>{safe(b["example"])}</div>'
    if b.get("note"):
        out += f'<div class="note2">{safe(b["note"])}</div>'
    if b.get("faq"):
        out += "".join(f'<details class="fq"><summary>{safe(f["q"])}</summary><p>{safe(f["a"])}</p></details>' for f in b["faq"])
    return f'<div class="blk">{out}</div>'


def render_section(s, n):
    head = f'<section class="sec" id="s{n}"><div class="sh"><span class="no">{n}</span><h2>{safe(s["title"])}</h2></div>'
    if s.get("desc"):
        head += f'<p class="sd">{safe(s["desc"])}</p>'
    body = ""
    t = s["type"]
    if t == "list":
        rows = []
        for it in s["items"]:
            d = safe(it.get("desc", ""))
            if it.get("deadline"):
                d += (" · " if d else "") + f'<strong>마감 {safe(it["deadline"])}</strong>'
            if it.get("alt_url"):
                d += f'<br><a class="alt" href="{attr(it["alt_url"])}" target="_blank" rel="noopener" data-track="guide_site_open">대체 링크</a>'
            tag = f'<span class="tg">{safe(it["tag"])}</span>' if it.get("tag") else ""
            rows.append(f'<div class="site"><div><b>{safe(it["name"])}</b>{tag}<span class="d">{d}</span></div>'
                        f'<a href="{attr(it["url"])}" target="_blank" rel="noopener" data-track="guide_site_open">{safe(it.get("button", "열기"))} ↗</a></div>')
        op = " open" if s.get("open") else ""
        body = f'<details class="all"{op}><summary>{safe(s.get("summary") or s["title"])}</summary>\n' + "\n".join(rows) + "\n</details>"
    elif t == "keywords":
        rows = []
        for r in s["rows"]:
            g = "".join(f'<small>{safe(x["name"])}</small>' + "".join(f'<span class="tk">{safe(w)}</span>' for w in x["words"]) for x in r["groups"])
            rows.append(f'<tr><td>{safe(r["label"])}</td><td>{g}</td></tr>')
        body = "<table>" + "".join(rows) + "</table>"
    elif t == "criteria":
        body = '<ol class="qs">' + "".join(f'<li><i>{i}</i><div><b>{safe(x["title"])}</b><span>{safe(x.get("desc", ""))}</span></div></li>' for i, x in enumerate(s["items"], 1)) + "</ol>"
        if s.get("note"):
            body += f'<div class="note2">{safe(s["note"])}</div>'
    elif t == "example":
        body = f'<div class="ex"><small>{safe(s.get("label", "가상 예시"))}</small><br>' + "<br>".join(safe(x) for x in s["lines"]) + "</div>"
    elif t == "text":
        body = "".join(f'<p class="sd">{safe(x)}</p>' for x in s["paragraphs"])
    elif t == "detail":
        body = "".join(render_block(b) for b in s.get("blocks", []))
        if s.get("links"):
            body += '<div class="lk"><h3>' + safe(s.get("links_title", "공식 링크")) + '</h3>' + "".join(
                f'<div class="site"><div><b>{safe(l["name"])}</b>' + (f'<span class="d">{safe(l["desc"])}</span>' if l.get("desc") else "") +
                f'</div><a href="{attr(l["url"])}" target="_blank" rel="noopener" data-track="guide_site_open">{safe(l.get("button", "열기"))} ↗</a></div>'
                for l in s["links"]) + "</div>"
    warn = f'<div class="warn">{safe(s["warn"])}</div>' if s.get("warn") else ""
    return head + "\n" + body + warn + "</section>"


def build(c):
    css = (ASSETS / "guide.css").read_text(encoding="utf-8")
    quiz_js = (ASSETS / "quiz.js").read_text(encoding="utf-8")
    sticky_js = (ASSETS / "sticky.js").read_text(encoding="utf-8")
    utm = c["cta"].get("utm", {})
    u_head, u_bottom, u_sticky = (cta_url(c["cta"].get(k, {}), utm) for k in ("header", "bottom", "sticky"))
    canonical = f"{SITE}/guide/{c['slug']}"
    title, desc = c["title"], c["description"]
    q = c["quiz"]
    labels = q.get("resultLabels", ["① 먼저 볼 곳", "② 꼭 확인할 것"])
    quiz_cfg = {k: v for k, v in q.items() if k != "resultLabels"}
    has_kw = any(x.get("key") == "kw" for x in q["questions"])
    rb = f'<div class="rb"><h3>{safe(labels[0])}</h3><div id="rs"></div></div>'
    if has_kw:
        rb += f'<div class="rb"><h3>{safe(labels[1])}</h3><div id="rk"></div></div>'
    rb += f'<div class="rb"><h3>{safe(labels[-1])}</h3><div class="tip" id="rp"></div></div>'

    secs = [render_section(s, i) for i, s in enumerate(c["sections"], 1)]
    navs = [f'<a href="#s{i}">{safe(s["nav"])}</a>' for i, s in enumerate(c["sections"], 1) if s.get("nav")]
    ck = c["checklist"]
    if ck.get("nav"):
        navs.append(f'<a href="#chk">{safe(ck["nav"])}</a>')
    jump = f'<nav class="jump" aria-label="바로 가기"><span>{safe(c.get("jump_label", "테스트 없이 바로 보기"))}</span>' + "".join(navs) + "</nav>" if navs else ""
    hero = c["hero"]
    notice = f'\n<div class="warn hwarn">{safe(hero["notice"])}</div>' if hero.get("notice") else ""
    faq = "\n".join(f'<details class="fq"><summary>{safe(f["q"])}</summary><p>{safe(f["a"])}</p></details>' for f in c["faq"])
    end = c["end"]
    st = c["cta"]["sticky"]
    hd = c["cta"].get("header", {})
    # </script> 방지
    cfg_json = json.dumps(quiz_cfg, ensure_ascii=False, indent=2).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#ffffff">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<script>document.documentElement.className="js"</script>
<title>{html.escape(title)} | 커리어마이징 자료집</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{attr(title)}"><meta property="og:description" content="{attr(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="{FONT}">
<style>{css}</style></head>
<body>
<!-- 커리어마이징 자료집 · 유형 테스트형 양식 · 원본: {html.escape(c.get('source_note', ''))} -->
<script type="application/json" id="quiz-config">
{cfg_json}
</script>
<header class="top"><div class="top-in"><a class="logo" href="/" aria-label="커리어마이징 홈"><img src="{LOGO}" alt="커리어마이징" width="132" height="44"></a><a class="l" href="{attr(u_head)}" data-track="guide_cta_click" data-cta="header">{safe(hd.get('text', '무료로 시작하기'))}</a></div></header>
<main class="w">
<section class="hero"><span class="tag">{safe(hero['tag'])}</span><h1>{safe(title)}</h1><p>{safe(hero['intro'])}</p>{notice}</section>
<div class="quiz" id="quiz"></div>
<div class="res" id="res" aria-live="polite"><div class="rtop"><small>나의 유형</small><h2 id="rt"></h2><p id="rd"></p></div>
<div class="rbody">{rb}
<div class="ra"><a class="m" id="rnext" href="#s1"></a><button class="s" type="button" id="again">다시 하기</button></div></div></div>
{jump}

{chr(10).join(secs)}

<section class="sec" id="chk"><div class="sh"><span class="no">✓</span><h2>{safe(ck['title'])}</h2></div><ul class="cl">
{chr(10).join('<li>' + safe(x) + '</li>' for x in ck['items'])}
</ul></section>

<section class="sec" id="faq"><div class="sh"><span class="no">?</span><h2>자주 묻는 질문</h2></div>
{faq}
<div class="end"><small>{safe(end.get('label', 'CareerMizing'))}</small><h2>{safe(end['title'])}</h2><p>{safe(end['text'])}</p><a href="{attr(u_bottom)}" data-track="guide_cta_click" data-cta="bottom">{safe(end.get('button', '커리어마이징 무료로 시작하기'))}</a></div>
<p class="disc">{safe(c['disclaimer'])}<br>© Careermizing · careermizing.com</p></section>
</main>
<div class="stk" id="stk" aria-hidden="true"><div class="stk-in"><span class="orb"></span><div class="stk-tx"><b>{safe(st['title'])}</b><span>{safe(st.get('sub', ''))}</span></div><a class="stk-btn" href="{attr(u_sticky)}" data-track="guide_cta_click" data-cta="sticky" tabindex="-1">{safe(st.get('button', '무료로 시작하기'))}</a><button class="stk-x" type="button" aria-label="닫기" data-track="guide_sticky_close" tabindex="-1">×</button></div></div>
<script>{sticky_js}</script>
<div class="toast" id="toast" role="status"></div>
<script>{quiz_js}</script>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content")
    ap.add_argument("--out", required=True)
    ap.add_argument("--zip", action="store_true", help="같은 이름의 .zip도 만든다")
    ap.add_argument("--allow-placeholders", action="store_true", help="빈칸([..])이 남아도 초안으로 출력")
    a = ap.parse_args()
    c = json.loads(Path(a.content).read_text(encoding="utf-8"))
    validate(c)
    if a.allow_placeholders:
        moved = [e for e in errors if e.startswith("빈칸")]
        for e in moved:
            errors.remove(e)
            warnings.append(e)
    if errors:
        print("❌ 빌드 중단")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    out = Path(a.out)
    page = build(c)
    out.write_text(page, encoding="utf-8")
    q = c["quiz"]
    lists = [s for s in c["sections"] if s["type"] == "list"]
    n_links = sum(1 + bool(it.get("alt_url")) for s in lists for it in s["items"]) + sum(len(s.get("links", [])) for s in c["sections"] if s["type"] == "detail")
    print(f"✅ {out} ({len(page.encode('utf-8')) // 1024}KB)")
    print(f" - 주소: {SITE}/guide/{c['slug']}")
    print(f" - 테스트: 질문 {len(q['questions'])}개, 유형 {len(q['types'])}개")
    print(f" - 섹션 {len(c['sections'])}개, 목록 링크 {n_links}개, FAQ {len(c['faq'])}개")
    utm = c["cta"].get("utm", {})
    for k in ("header", "bottom", "sticky"):
        print(f" - CTA {k}: {cta_url(c['cta'].get(k, {}), utm)}")
    for w in warnings:
        print(" ⚠️", w)
    if a.zip:
        zp = out.with_suffix(".zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(out, arcname=out.name)
        print(f" - zip: {zp}")


if __name__ == "__main__":
    main()
