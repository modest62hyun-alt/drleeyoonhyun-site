"""외국어판 생성기. build.py 끝에서 자동 실행된다.

- 경력·이름표: data/career.json 의 langs (경력 마스터표 그대로)
- 칼럼 번역: data/i18n/<칼럼주소>.json  {"한국어 원문": {"en": ..., "ja": ..., ...}}
- 만드는 것: /en/ /ja/ /zh-tw/ /zh-cn/ /th/ 의 첫 화면과 칼럼, 언어 바꾸기 메뉴, hreflang, sitemap
- 검사(하나라도 걸리면 그 언어 칼럼은 만들지 않음):
  1) 번역이 빠진 한국어 문장  2) 문장마다 숫자가 원문과 같은지  3) 용어집(data/glossary.json) 용어가 지켜졌는지
"""
import json, re, html, pathlib, collections, sys

root = pathlib.Path(__file__).resolve().parent.parent
esc = html.escape
SITE = "https://drleeyoonhyun.com"
C = json.loads((root / "data/career.json").read_text(encoding="utf-8"))
M = C["langs"]
GLOSS = json.loads((root / "data/glossary.json").read_text(encoding="utf-8"))

# key: career.json 키, dir: 주소 폴더, html: lang 속성, hl: hreflang
LANGS = {
 "ko":    dict(dir="",       html="ko",      hl="ko",      menu="한국어"),
 "en":    dict(dir="en",     html="en",      hl="en",      menu="English"),
 "ja":    dict(dir="ja",     html="ja",      hl="ja",      menu="日本語"),
 "zh_tw": dict(dir="zh-tw",  html="zh-Hant", hl="zh-Hant", menu="繁體中文"),
 "zh_cn": dict(dir="zh-cn",  html="zh-Hans", hl="zh-Hans", menu="简体中文"),
 "th":    dict(dir="th",     html="th",      hl="th",      menu="ไทย"),
}
FOREIGN = ["en", "ja", "zh_tw", "zh_cn", "th"]

UI = {
 "en": dict(site="LEE YOONHYUN, MD — Medical Columns", h1="LEE YOONHYUN, MD<br>Medical Columns",
            pledge="I explain skin and aesthetic treatments with research papers, not advertising.",
            pledge2="Every column comes with references.", toc="Columns", note="Newest first.",
            empty="The first column is coming soon.", refs="{n} references", chan="Other channels",
            nav=("Columns", "Author"), menu="Main menu", lang="Language",
            foot="Articles on this site are general medical information and do not replace individual medical care. © 2026 LEE YOONHYUN",
            desc="Medical columns by LEE YOONHYUN, MD, a board-certified general surgeon, explaining skin and aesthetic treatments with research evidence. Every column includes references.",
            edu_sep=("; ", ": "), font="Noto+Serif", fam='"Noto Serif"',
            art=dict(epi="Epidermis", der="Dermis", fat="Subcutaneous fat", smas="SMAS", mus="Muscle")),
 "ja": dict(site="李允賢医師の医学コラム", h1="李允賢医師の<br>医学コラム",
            pledge="肌と美容施術を、広告ではなく論文で説明します。", pledge2="すべてのコラムに参考文献を付けています。",
            toc="コラム一覧", note="新しい記事が上にあります。", empty="最初のコラムを準備中です。", refs="参考文献 {n}件",
            chan="その他のチャンネル", nav=("コラム", "著者"), menu="メインメニュー", lang="言語",
            foot="このサイトの記事は一般的な医学情報であり、個別の診療に代わるものではありません。© 2026 LEE YOONHYUN",
            desc="外科専門医・李允賢（イ・ユンヒョン）医師が、肌と美容施術を論文の根拠で解説する医学コラム。すべての記事に参考文献を付けています。",
            edu_sep=("、", "："), font="Noto+Serif+JP", fam='"Noto Serif JP"',
            art=dict(epi="表皮", der="真皮", fat="皮下脂肪", smas="SMAS（筋膜）", mus="筋肉")),
 "zh_tw": dict(site="李允賢醫師醫學專欄", h1="李允賢醫師<br>醫學專欄",
            pledge="用論文而不是廣告，說明皮膚與醫美療程。", pledge2="每篇專欄都附上參考文獻。",
            toc="專欄目錄", note="最新文章在最上方。", empty="第一篇專欄即將發布。", refs="參考文獻 {n}篇",
            chan="其他頻道", nav=("專欄", "作者"), menu="主選單", lang="語言",
            foot="本站文章為一般醫學資訊，不能取代個別診療。© 2026 LEE YOONHYUN",
            desc="外科專科醫師李允賢以論文證據解說皮膚與醫美療程的醫學專欄，每篇文章皆附參考文獻。",
            edu_sep=("、", "："), font="Noto+Serif+TC", fam='"Noto Serif TC"',
            art=dict(epi="表皮", der="真皮", fat="皮下脂肪", smas="SMAS筋膜", mus="肌肉")),
 "zh_cn": dict(site="李允贤医生医学专栏", h1="李允贤医生<br>医学专栏",
            pledge="用论文而不是广告，讲解皮肤与医美项目。", pledge2="每篇专栏都附有参考文献。",
            toc="专栏目录", note="最新文章在最上方。", empty="第一篇专栏即将发布。", refs="参考文献 {n}篇",
            chan="其他频道", nav=("专栏", "作者"), menu="主菜单", lang="语言",
            foot="本站文章为一般医学信息，不能替代个体化诊疗。© 2026 LEE YOONHYUN",
            desc="外科专科医生李允贤以论文证据讲解皮肤与医美项目的医学专栏，每篇文章均附参考文献。",
            edu_sep=("、", "："), font="Noto+Serif+SC", fam='"Noto Serif SC"',
            art=dict(epi="表皮", der="真皮", fat="皮下脂肪", smas="SMAS筋膜", mus="肌肉")),
 "th": dict(site="บทความทางการแพทย์ โดย นพ.อี ยุนฮยอน", h1="บทความทางการแพทย์<br>โดย นพ.อี ยุนฮยอน",
            pledge="อธิบายเรื่องผิวและหัตถการความงามด้วยงานวิจัย ไม่ใช่โฆษณา", pledge2="ทุกบทความมีเอกสารอ้างอิงกำกับ",
            toc="บทความทั้งหมด", note="บทความล่าสุดอยู่ด้านบน", empty="บทความแรกกำลังจะมา", refs="เอกสารอ้างอิง {n} รายการ",
            chan="ช่องทางอื่น", nav=("บทความ", "ผู้เขียน"), menu="เมนูหลัก", lang="ภาษา",
            foot="บทความในเว็บไซต์นี้เป็นข้อมูลทางการแพทย์ทั่วไป และไม่สามารถใช้แทนการตรวจรักษาเฉพาะบุคคลได้ © 2026 LEE YOONHYUN",
            desc="บทความทางการแพทย์โดย นพ.อี ยุนฮยอน แพทย์ผู้เชี่ยวชาญด้านศัลยศาสตร์ทั่วไป อธิบายเรื่องผิวและหัตถการความงามด้วยหลักฐานจากงานวิจัย ทุกบทความมีเอกสารอ้างอิง",
            edu_sep=(", ", ": "), font="Noto+Serif+Thai", fam='"Noto Serif Thai"',
            art=dict(epi="หนังกำพร้า", der="หนังแท้", fat="ไขมันใต้ผิวหนัง", smas="SMAS", mus="กล้ามเนื้อ")),
}
ABOUT = {
 "ko": dict(title="저자 소개", intro="외과 전문의 이윤현 진료총괄원장의 소개 페이지입니다. 이 사이트의 칼럼은 모두 직접 쓰고, 논문과 전문가 합의를 근거로 참고문헌을 붙입니다.", career="경력", chan="채널", back="칼럼 목록으로"),
 "en": dict(title="About the author", intro="This page introduces LEE YOONHYUN, MD, a board-certified general surgeon. Every column on this site is written by him and cites research papers and expert consensus.", career="Career", chan="Channels", back="Back to columns"),
 "ja": dict(title="著者紹介", intro="外科専門医・李允賢（イ・ユンヒョン）医師の紹介ページです。このサイトのコラムはすべて本人が執筆し、論文や専門家コンセンサスを根拠に参考文献を付けています。", career="経歴", chan="チャンネル", back="コラム一覧へ"),
 "zh_tw": dict(title="作者介紹", intro="這是外科專科醫師李允賢的介紹頁。本站專欄皆由本人撰寫，並以論文與專家共識為依據附上參考文獻。", career="經歷", chan="頻道", back="回到專欄目錄"),
 "zh_cn": dict(title="作者介绍", intro="这是外科专科医生李允贤的介绍页。本站专栏均由本人撰写，并以论文与专家共识为依据附上参考文献。", career="经历", chan="频道", back="返回专栏目录"),
 "th": dict(title="เกี่ยวกับผู้เขียน", intro="หน้านี้แนะนำ นพ.อี ยุนฮยอน แพทย์ผู้เชี่ยวชาญด้านศัลยศาสตร์ทั่วไป บทความทุกเรื่องในเว็บไซต์นี้เขียนโดยตัวแพทย์เอง และมีเอกสารอ้างอิงจากงานวิจัยและฉันทามติของผู้เชี่ยวชาญ", career="ประวัติการทำงาน", chan="ช่องทาง", back="กลับไปที่บทความ"),
}
KO_ART = dict(epi="표피", der="진피", fat="피하지방", smas="근막(SMAS)", mus="근육")
CHAN = {  # 채널 이름(언어별). 순서: 그 나라 계정을 먼저
 "blog":  {"en": "Naver Blog (Korean)", "ja": "NAVERブログ（韓国語）", "zh_tw": "NAVER部落格（韓文）", "zh_cn": "NAVER博客（韩文）", "th": "บล็อก NAVER (ภาษาเกาหลี)"},
 "yt":    {k: "YouTube · Dr. Lee's Skin Blueprint" for k in FOREIGN},
 "th_kr": {"en": "Threads Korea", "ja": "Threads 韓国", "zh_tw": "Threads 韓國", "zh_cn": "Threads 韩国", "th": "Threads เกาหลี"},
 "th_jp": {"en": "Threads Japan", "ja": "Threads 日本", "zh_tw": "Threads 日本", "zh_cn": "Threads 日本", "th": "Threads ญี่ปุ่น"},
 "th_tw": {"en": "Threads Taiwan", "ja": "Threads 台湾", "zh_tw": "Threads 台灣", "zh_cn": "Threads 台湾", "th": "Threads ไต้หวัน"},
}
DATE = {
 "en": lambda y, m, d: f"{['January','February','March','April','May','June','July','August','September','October','November','December'][m-1]} {d}, {y}",
 "ja": lambda y, m, d: f"{y}年{m}月{d}日", "zh_tw": lambda y, m, d: f"{y}年{m}月{d}日", "zh_cn": lambda y, m, d: f"{y}年{m}月{d}日",
 "th": lambda y, m, d: f"{d} {['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม'][m-1]} {y}",
}

# ---------- 공통 조각 ----------
FLAGS = {
 "kr": '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#fff" stroke="#ccc" stroke-width=".5"/><circle cx="15" cy="10" r="5" fill="#CD2E3A"/><path d="M10 10a5 5 0 0 0 10 0a2.5 2.5 0 0 0-5 0a2.5 2.5 0 0 1-5 0z" fill="#0047A0"/><g stroke="#000" stroke-width="1.1"><path d="M4.5 4l2.6-2M5.3 5l2.6-2M6.1 6l2.6-2"/><path d="M21.3 14l2.6 2M22.1 13l2.6 2M22.9 12l2.6 2"/><path d="M21.3 6l2.6-2M22.1 7l2.6-2M22.9 8l2.6-2"/><path d="M4.5 16l2.6 2M5.3 15l2.6 2M6.1 14l2.6 2"/></g></svg>',
 "jp": '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#fff" stroke="#ccc" stroke-width=".5"/><circle cx="15" cy="10" r="6" fill="#BC002D"/></svg>',
 "tw": '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#FE0000"/><rect width="15" height="10" fill="#000095"/><circle cx="7.5" cy="5" r="3" fill="#fff"/><circle cx="7.5" cy="5" r="1.9" fill="#000095"/><circle cx="7.5" cy="5" r="1.6" fill="#fff"/></svg>',
}
ICONS = {
 "naver": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#03C75A"/><path d="M7 6.5h3.4l3.3 5V6.5H17v11h-3.4l-3.3-5v5H7z" fill="#fff"/></svg>',
 "youtube": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect y="4" width="24" height="16" rx="5" fill="#FF0000"/><path d="M10 8.5v7l6-3.5z" fill="#fff"/></svg>',
 "threads": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6" fill="#000"/><text x="12" y="17" text-anchor="middle" font-size="15" font-weight="700" fill="#fff" font-family="Arial,sans-serif">@</text></svg>',
}

def chan_kind(url):
    if "naver" in url: return "blog"
    if "youtube" in url: return "yt"
    if url.endswith(".jp"): return "th_jp"
    if url.endswith(".tw"): return "th_tw"
    return "th_kr"

FLAG_OF = {"th_kr": "kr", "th_jp": "jp", "th_tw": "tw"}

def channel_item(url, label, kind):
    ico = ICONS["naver" if kind == "blog" else "youtube" if kind == "yt" else "threads"]
    flag = FLAGS[FLAG_OF[kind]] if kind in FLAG_OF else ""
    return f'          <li><a href="{esc(url)}" rel="me noopener" target="_blank">{ico}<span>{esc(label)}</span>{flag}</a></li>'

def channels_block(lang):
    items = []
    for x in C["channels"]:
        k = chan_kind(x["url"])
        items.append((k, x["url"], x["label"] if lang == "ko" else CHAN[k][lang]))
    first = {"ja": "th_jp", "zh_tw": "th_tw", "zh_cn": "th_tw"}.get(lang)
    if first:
        items.sort(key=lambda t: 0 if t[0] == first else 1)
    title = "다른 채널" if lang == "ko" else UI[lang]["chan"]
    body = "\n".join(channel_item(u, l, k) for k, u, l in items)
    return f'        <h3 class="chan-title">{esc(title)}</h3>\n        <ul class="channels">\n{body}\n        </ul>'

def hero_art(lang):
    a = KO_ART if lang == "ko" else UI[lang]["art"]
    return f'''<svg class="hero-art" viewBox="0 0 520 400" role="img" aria-label="{esc(a['epi'])}, {esc(a['der'])}, {esc(a['fat'])}, {esc(a['smas'])}, {esc(a['mus'])}">
  <defs>
    <clipPath id="skin"><rect x="0" y="40" width="360" height="350" rx="10"/></clipPath>
    <linearGradient id="g532" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2FB36B" stop-opacity=".85"/><stop offset="1" stop-color="#2FB36B" stop-opacity="0"/></linearGradient>
    <linearGradient id="g1064" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7B4FB8" stop-opacity=".7"/><stop offset="1" stop-color="#7B4FB8" stop-opacity="0"/></linearGradient>
  </defs>
  <g clip-path="url(#skin)">
    <path d="M0 52 C70 40 140 60 200 48 S320 40 360 52 V84 H0Z" fill="#EBD2C3"/>
    <rect x="0" y="84" width="360" height="104" fill="#DDB7A6"/>
    <g fill="none" stroke="#B5473F" stroke-width="2.2" opacity=".75"><path d="M0 120 C60 108 110 134 170 118 S290 110 360 124"/><path d="M0 160 C80 150 150 172 230 156 S320 150 360 160" stroke-width="4"/></g>
    <rect x="0" y="188" width="360" height="110" fill="#F0E2BE"/>
    <g fill="#F7EDCF" stroke="#D9C38F" stroke-width="1">
      <circle cx="30" cy="214" r="22"/><circle cx="82" cy="228" r="26"/><circle cx="138" cy="212" r="21"/><circle cx="190" cy="232" r="27"/><circle cx="246" cy="214" r="22"/><circle cx="300" cy="230" r="25"/><circle cx="350" cy="212" r="18"/>
      <circle cx="52" cy="272" r="24"/><circle cx="112" cy="278" r="22"/><circle cx="168" cy="270" r="23"/><circle cx="224" cy="282" r="25"/><circle cx="282" cy="272" r="22"/><circle cx="336" cy="282" r="23"/>
    </g>
    <path d="M0 298 C90 290 170 306 250 296 S330 292 360 298 V322 H0Z" fill="#B98B7A"/>
    <rect x="0" y="320" width="360" height="72" fill="#9A6760"/>
    <g stroke="#B88078" stroke-width="1" opacity=".6"><path d="M0 338 H360M0 354 H360M0 370 H360"/></g>
  </g>
  <path d="M96 0 L118 0 L132 168 L82 168Z" fill="url(#g532)"/>
  <path d="M232 0 L256 0 L284 330 L204 330Z" fill="url(#g1064)"/>
  <text x="107" y="28" text-anchor="middle" font-size="13" font-weight="700" fill="#1E7A47">532nm</text>
  <text x="244" y="28" text-anchor="middle" font-size="13" font-weight="700" fill="#5A3590">1064nm</text>
  <g font-size="13" fill="currentColor">
    <path d="M368 66 H384" stroke="currentColor" opacity=".4"/><text x="390" y="70">{esc(a['epi'])}</text>
    <path d="M368 136 H384" stroke="currentColor" opacity=".4"/><text x="390" y="140">{esc(a['der'])}</text>
    <path d="M368 244 H384" stroke="currentColor" opacity=".4"/><text x="390" y="248">{esc(a['fat'])}</text>
    <path d="M368 309 H384" stroke="currentColor" opacity=".4"/><text x="390" y="313">{esc(a['smas'])}</text>
    <path d="M368 356 H384" stroke="currentColor" opacity=".4"/><text x="390" y="360">{esc(a['mus'])}</text>
  </g>
</svg>'''

OG_LOCALE = {"ko": "ko_KR", "en": "en_US", "ja": "ja_JP", "zh_tw": "zh_TW", "zh_cn": "zh_CN", "th": "th_TH"}
def meta_block(lang):
    img = f"{SITE}/og/{LANGS[lang]['dir'] or 'ko'}.png"
    return "\n".join([
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<meta name="theme-color" content="#2F6F62">',
        '<meta name="naver-site-verification" content="4e3e4c0a41c2ec2848859f3b9d1c8031e99f07fd">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
        f'<meta property="og:locale" content="{OG_LOCALE[lang]}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:image" content="{img}">'])

def put(text, tag, block):
    pat = re.compile(rf"(<!-- {tag}:START -->).*?(<!-- {tag}:END -->)", re.S)
    return pat.sub(lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), text) if pat.search(text) else text

def url_of(lang, path):  # path: "" (첫 화면) 또는 "columns/slug"
    d = LANGS[lang]["dir"]
    return f"{SITE}/" + "/".join(p for p in [d, path] if p) + ("/" if not path and d else "")

def hreflang(path, langs):
    out = [f'<link rel="alternate" hreflang="{LANGS[l]["hl"]}" href="{url_of(l, path)}">' for l in langs]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{url_of("en" if "en" in langs else "ko", path)}">')
    return "\n".join(out)

def switcher(cur, path, langs):
    a = []
    for l in langs:
        href = url_of(l, "").replace(SITE, "") or "/"   # 언어 메뉴는 그 언어의 첫 화면으로
        cls = ' aria-current="true"' if l == cur else ""
        a.append(f'<a href="{href}" hreflang="{LANGS[l]["hl"]}" lang="{LANGS[l]["html"]}"{cls}>{LANGS[l]["menu"]}</a>')
    label = "언어" if cur == "ko" else UI[cur]["lang"]
    globe = ('<svg class="globe" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6">'
             '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9s1.2-6.4 3.8-9z"/></svg>')
    return f'<nav class="langs" aria-label="{esc(label)}">{globe}' + "".join(a) + "</nav>"

def split_head(h):
    return [p.strip() for p in re.split(r"\s*[|｜]\s*", h) if p.strip()]

def career_block(lang):
    m = M[lang]
    parts = split_head(m["headline"])
    sep = " | " if lang in ("en", "th") else "｜"
    who = sep.join(f'<span class="nw">{esc(p)}</span>' for p in parts)
    items = "\n".join(f'          <li{" class=\"now\"" if i == 0 else ""}>{esc(x)}</li>' for i, x in enumerate(m["full"]))
    j, colon = UI[lang]["edu_sep"]
    el = m["education_list"]; js = j.strip()
    edu_v = "<br>".join(esc(x) + (js if i < len(el) - 1 else "") for i, x in enumerate(el))
    return f'''        <h2 class="who" id="author-title">{who}</h2>
        <ul class="timeline">
{items}
        </ul>
        <p class="edu"><span class="edu-l">{esc(m["education_title"] + colon.strip())}</span> <span class="edu-v">{edu_v}</span></p>'''

def signature(lang):
    return '        <p class="signature">' + "<br>".join(esc(x) for x in M[lang]["short"]) + "</p>"

def byline_name(lang):
    parts = split_head(M[lang]["headline"])
    return parts[0] if lang in ("ja", "th") else " ".join(parts[:2]) if lang == "en" else parts[0] + " " + parts[1]

NAME = {"en": "LEE YOONHYUN", "ja": "李允賢（イ・ユンヒョン）", "zh_tw": "李允賢", "zh_cn": "李允贤", "th": "อี ยุนฮยอน"}
CLINIC = {"en": "HERNE Clinic", "ja": "HERNEクリニック", "zh_tw": "HERNE診所", "zh_cn": "HERNE诊所", "th": "คลินิก HERNE"}

def person_ld(lang):
    m = M[lang]
    base = url_of(lang, "")
    p = {"@type": ["Person", "Physician"], "@id": f"{SITE}/#person", "name": NAME[lang], "alternateName": [C["name_en"], C["name"]],
         "url": base, "jobTitle": split_head(m["headline"])[1 if lang != "en" else 1], "medicalSpecialty": "Surgery",
         "description": " / ".join(m["full"] + m["education_list"]),
         "worksFor": {"@type": "MedicalClinic", "name": CLINIC[lang]},
         "alumniOf": [{"@type": "EducationalOrganization", "name": e} for e in m["education_list"]],
         "sameAs": [x["url"] for x in C["channels"]]}
    g = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": f"{base}#site", "url": base, "name": UI[lang]["site"], "inLanguage": LANGS[lang]["html"], "publisher": {"@id": f"{SITE}/#person"}}, p]}
    return '<script type="application/ld+json">\n' + json.dumps(g, ensure_ascii=False, indent=1) + "\n</script>"

def font_link(lang):
    f = UI[lang]
    return (f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f["font"]}:wght@400;600;700&display=swap">\n'
            f'<style>:root{{--serif:{f["fam"]},Georgia,serif}}body{{word-break:normal;line-break:strict}}'
            + ('.hero h1{font-size:clamp(34px,5.4vw,64px);line-height:1.15}' if lang in ("th", "en") else '')
            + '</style>')

# ---------- 번역 검사 ----------
NUM = re.compile(r"\d+(?:\.\d+)?")
MONTHS = {m: i for names in (
    "January February March April May June July August September October November December",
    "มกราคม กุมภาพันธ์ มีนาคม เมษายน พฤษภาคม มิถุนายน กรกฎาคม สิงหาคม กันยายน ตุลาคม พฤศจิกายน ธันวาคม",
) for i, m in enumerate(names.split(), 1)}
MONTH = re.compile("|".join(MONTHS))   # 영어·태국어는 '6월'을 달 이름으로 쓰므로 숫자로 바꿔 비교
def nums(s):
    s = re.sub(r"1차|3차(?= 병원)", "", s)
    s = MONTH.sub(lambda m: f" {MONTHS[m.group(0)]} ", s)
    return collections.Counter(NUM.findall(s))

def check(ko, tr, lang, problems):
    if nums(ko) != nums(tr):
        problems.append(f"[숫자] {lang}: {ko[:40]}… 원문 {sorted(nums(ko).elements())} / 번역 {sorted(nums(tr).elements())}")
    ko_g = re.sub(r"주사(?=용수|기|제|액|바늘)", "", ko)   # '주사(酒皶)'와 주사용수·주사기 같은 '주사(注射)'를 구분
    for term, want in GLOSS.items():
        if term == "주사" and re.search(r"inject|注射|注入|ฉีด", tr, re.I):   # 번역이 '놓는 주사'로 옮긴 문장
            continue
        if term in ko_g and want[lang].lower().replace(" ", "") not in tr.lower().replace(" ", ""):
            problems.append(f"[용어] {lang}: '{term}' → '{want[lang]}' 이(가) 없음: {tr[:50]}…")

# ---------- 칼럼 ----------
def translate_column(src, lang, table, problems):
    h = src.read_text(encoding="utf-8")
    slug = src.stem
    h = re.sub(r"<!-- (PERSON|SIGNATURE|HREFLANG|LANGS):START -->.*?<!-- \1:END -->", lambda m: f"<!-- {m.group(1)}:START -->\n<!-- {m.group(1)}:END -->", h, flags=re.S)
    missing = []
    def tr(s):
        if not re.search(r"[가-힣]", s): return s
        if s in table and lang in table[s]:
            check(s, table[s][lang], lang, problems); return table[s][lang]
        missing.append(s); return s
    sub_text = lambda m: ">" + tr(m.group(1)) + "<"
    # 날짜·이름은 원문 대신 마스터표·형식으로
    md = re.search(r'<time datetime="(\d{4})-(\d{2})-(\d{2})">[^<]*</time>', h)
    if md:
        y, mo, d = map(int, md.groups())
        h = h.replace(md.group(0), f'<time datetime="{md.group(1)}-{md.group(2)}-{md.group(3)}">{DATE[lang](y, mo, d)}</time>')
    h = re.sub(r'(<div class="byline">\s*<span>)[^<]*(</span>)', lambda m: m.group(1) + esc(byline_name(lang)) + m.group(2), h)
    h = re.sub(r'("name": )"이윤현"', lambda m: m.group(1) + json.dumps(NAME[lang], ensure_ascii=False), h)
    # 본문
    head, body = h.split("</head>", 1)
    body = re.sub(r">([^<>]*[가-힣][^<>]*)<", sub_text, body)
    body = re.sub(r'(aria-label=")([^"]*[가-힣][^"]*)(")', lambda m: m.group(1) + esc(tr(m.group(2))) + m.group(3), body)
    head = re.sub(r"<title>([^<]*)</title>", lambda m: "<title>" + esc(tr(m.group(1))) + "</title>", head)
    head = re.sub(r'(content=")([^"]*[가-힣][^"]*)(")', lambda m: m.group(1) + esc(tr(m.group(2))) + m.group(3), head)
    head = re.sub(r'("(?:headline|description|name|keywords|jobTitle)": )"([^"]*[가-힣][^"]*)"', lambda m: m.group(1) + json.dumps(tr(m.group(2)), ensure_ascii=False), head)
    if lang in ("ja", "zh_tw", "zh_cn"):
        body = re.sub(r"</sup>\.", "</sup>。", body)
    elif lang == "th":
        body = re.sub(r"</sup>\.", "</sup>", body)
    h = head + "</head>" + body
    if missing:
        problems += [f"[빠짐] {lang}: {s[:50]}" for s in dict.fromkeys(missing)]
    # 주소·언어
    path = f"columns/{slug}"
    h = h.replace('<html lang="ko">', f'<html lang="{LANGS[lang]["html"]}">')
    h = h.replace(f'{SITE}/columns/{slug}', url_of(lang, path))
    h = h.replace('"inLanguage": "ko"', f'"inLanguage": "{LANGS[lang]["html"]}"')
    pre = "/" + LANGS[lang]["dir"]
    h = h.replace('<a class="brand" href="/">', f'<a class="brand" href="{pre}/">')
    h = h.replace('href="/#columns"', f'href="{pre}/#columns"').replace('href="/#author"', f'href="{pre}/#author"')
    h = h.replace("</head>", font_link(lang) + "\n</head>", 1)
    h = put(h, "SIGNATURE", signature(lang))
    h = put(h, "PERSON", person_ld(lang))
    return h

# ---------- 첫 화면 ----------
def make_home(ko_index, lang, cols):
    u = UI[lang]
    h = ko_index
    h = re.sub(r"<!-- (PERSON|HREFLANG|LANGS|CAREER|CHANNELS|COLUMNS|HERO):START -->.*?<!-- \1:END -->", lambda m: f"<!-- {m.group(1)}:START -->\n<!-- {m.group(1)}:END -->", h, flags=re.S)
    h = h.replace('<html lang="ko">', f'<html lang="{LANGS[lang]["html"]}">')
    h = re.sub(r"<title>.*?</title>", f"<title>{esc(u['site'])}</title>", h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(u["desc"])}">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(u["site"])}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(u["pledge"])}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url_of(lang, "")}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url_of(lang, "")}">', h)
    h = re.sub(r'<link rel="alternate" hreflang="ko" href="[^"]*">\n?', "", h)
    pre = "/" + LANGS[lang]["dir"]
    h = h.replace('<a class="brand" href="/">', f'<a class="brand" href="{pre}/">')
    h = re.sub(r'<nav aria-label="[^"]*"><a href="#columns">[^<]*</a><a href="(?:#author|/about)">[^<]*</a></nav>',
               f'<nav aria-label="{esc(u["menu"])}"><a href="#columns">{esc(u["nav"][0])}</a><a href="{pre}/about">{esc(u["nav"][1])}</a></nav>', h)
    h = re.sub(r"<h1>.*?</h1>", f"<h1>{u['h1']}</h1>", h, flags=re.S)
    h = re.sub(r'<p class="pledge">.*?</p>', f'<p class="pledge">{esc(u["pledge"])} <strong>{esc(u["pledge2"])}</strong></p>', h, flags=re.S)
    h = re.sub(r'(<h2 class="section-title" id="columns-title">)[^<]*', lambda m: m.group(1) + esc(u["toc"]), h)
    h = re.sub(r'(<p class="section-note">)[^<]*', lambda m: m.group(1) + esc(u["note"]), h)
    h = re.sub(r'(<footer>\s*<div class="wrap">)[^<]*', lambda m: m.group(1) + esc(u["foot"]), h)
    if cols:
        lis = "\n".join(f'        <li><a href="{pre}/columns/{c["slug"]}"><time datetime="{c["date"]}">{c["date"].replace("-", ".")}</time><div><h3>{esc(c["title"])}</h3><p>{esc(c["desc"])}</p><span class="refs">{esc(u["refs"].format(n=c["refs"]))}</span></div></a></li>' for c in cols)
        toc = f'      <ol class="toc">\n{lis}\n      </ol>'
    else:
        toc = f'      <p class="toc-empty">{esc(u["empty"])}</p>'
    h = put(h, "COLUMNS", toc)
    h = put(h, "CAREER", career_block(lang))
    h = put(h, "CHANNELS", channels_block(lang))
    h = put(h, "HERO", hero_art(lang))
    h = put(h, "PERSON", person_ld(lang))
    h = h.replace("</head>", font_link(lang) + "\n</head>", 1)
    return h

def make_about(lang):
    a = ABOUT[lang]; m = M[lang]
    title_site = "이윤현의 의학 칼럼" if lang == "ko" else UI[lang]["site"]
    pre = "/" + LANGS[lang]["dir"] if lang != "ko" else ""
    parts = split_head(m["headline"])
    j, colon = (", ", ": ") if lang == "ko" else UI[lang]["edu_sep"]
    items = "\n".join(f'      <li{" class=\"now\"" if i == 0 else ""}>{esc(x)}</li>' for i, x in enumerate(m["full"]))
    edu = "\n".join(f"      <li>{esc(x)}</li>" for x in m["education_list"])
    nav = ("칼럼", "저자") if lang == "ko" else UI[lang]["nav"]
    foot = "이 사이트의 글은 일반적인 의학 정보이며 개인 진료를 대신하지 않습니다. © 2026 LEE YOONHYUN" if lang == "ko" else UI[lang]["foot"]
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": url_of(lang, "about"), "inLanguage": LANGS[lang]["html"],
          "name": f'{a["title"]} | {title_site}', "mainEntity": {"@id": f"{SITE}/#person"}}
    css = (root / "style.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="{LANGS[lang]['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(a['title'])} | {esc(title_site)}</title>
<meta name="description" content="{esc(a['intro'])}">
<link rel="canonical" href="{url_of(lang, 'about')}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{esc(a['title'])} | {esc(title_site)}">
<meta property="og:description" content="{esc(a['intro'])}">
<meta property="og:url" content="{url_of(lang, 'about')}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css">
<style>
{css}
.about{{max-width:720px;margin:0 auto;padding:56px 0 80px}}
.about h1{{font-family:var(--serif);font-size:clamp(30px,5vw,44px);line-height:1.3;margin:0 0 8px}}
.about .who{{font-size:20px;font-weight:600;margin:0 0 24px}}
.about .intro{{font-size:18px;color:var(--soft);margin:0 0 40px}}
.about h2{{font-size:18px;margin:40px 0 14px;padding-top:16px;border-top:2px solid var(--ink)}}
.about .plain{{list-style:none;padding:0;margin:0}}
.about .plain li{{padding:8px 0;border-bottom:1px solid var(--rule)}}
.about .back{{display:inline-block;margin-top:40px;color:var(--scrub)}}
</style>
{font_link(lang) if lang != "ko" else '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;700&display=swap">'}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<!-- PERSON:START -->
{person_ld(lang) if lang != "ko" else ""}
<!-- PERSON:END -->
</head>
<body>
<div class="wrap">
  <header class="masthead">
    <a class="brand" href="{pre}/">LEE YOONHYUN</a>
    <nav aria-label="menu"><a href="{pre}/#columns">{esc(nav[0])}</a><a href="{pre}/about" aria-current="page">{esc(nav[1])}</a></nav>
  </header>
  <main class="about">
    <h1>{esc(a['title'])}</h1>
    <p class="who">{esc(' | '.join(parts))}</p>
    <p class="intro">{esc(a['intro'])}</p>
    <h2>{esc(a['career'])}</h2>
    <ul class="timeline">
{items}
    </ul>
    <h2>{esc(m['education_title'])}</h2>
    <ul class="plain">
{edu}
    </ul>
    <div class="author">
<!-- CHANNELS:START -->
<!-- CHANNELS:END -->
    </div>
    <a class="back" href="{pre}/#columns">{esc(a['back'])}</a>
  </main>
</div>
<footer><div class="wrap">{esc(foot)}</div></footer>
</body>
</html>
"""

def meta_of(page):
    t = re.search(r"<h1>(.*?)</h1>", page, re.S).group(1)
    d = re.search(r'<meta name="description" content="([^"]*)"', page).group(1)
    n = len(re.findall(r'<li id="ref\d+"', page))
    dt = re.search(r'<time datetime="([\d-]+)"', page).group(1)
    return dict(title=html.unescape(t), desc=html.unescape(d), refs=n, date=dt)

def main():
    problems_all = {}
    ko_index = (root / "index.html").read_text(encoding="utf-8")
    columns = sorted((root / "columns").glob("*.html"))
    done = collections.defaultdict(list)   # slug -> [lang...]
    made = collections.defaultdict(list)   # lang -> [col meta]
    for src in columns:
        tf = root / "data/i18n" / f"{src.stem}.json"
        if not tf.exists():
            continue
        table = json.loads(tf.read_text(encoding="utf-8"))
        for lang in FOREIGN:
            problems = []
            out = translate_column(src, lang, table, problems)
            dest = root / LANGS[lang]["dir"] / "columns" / src.name
            if problems:
                problems_all[f"{lang}/{src.stem}"] = problems
                if dest.exists(): dest.unlink()
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(out, encoding="utf-8")
            done[src.stem].append(lang)
            made[lang].append(dict(slug=src.stem, **meta_of(out)))
    # 첫 화면
    for lang in FOREIGN:
        cols = sorted(made[lang], key=lambda c: c["date"], reverse=True)
        (root / LANGS[lang]["dir"]).mkdir(exist_ok=True)
        (root / LANGS[lang]["dir"] / "index.html").write_text(make_home(ko_index, lang, cols), encoding="utf-8")
    # 저자 소개
    all_langs = ["ko"] + FOREIGN
    for lang in all_langs:
        d = root / LANGS[lang]["dir"] if lang != "ko" else root
        (d / "about.html").write_text(make_about(lang), encoding="utf-8")
    # hreflang·언어 메뉴 (한국어 포함 모든 페이지)
    pages = [("", l) for l in all_langs] + [("about", l) for l in all_langs]
    for slug, ls in done.items():
        pages += [(f"columns/{slug}", l) for l in ["ko"] + ls]
    for path, lang in pages:
        langs = all_langs if not path.startswith("columns/") else ["ko"] + done[path.split("/")[1]]
        f = root / LANGS[lang]["dir"] / (path + ".html" if path else "index.html") if lang != "ko" else root / (path + ".html" if path else "index.html")
        t = f.read_text(encoding="utf-8")
        if "<!-- HREFLANG:START -->" not in t:
            t = t.replace("</head>", "<!-- HREFLANG:START -->\n<!-- HREFLANG:END -->\n</head>", 1)
        if "<!-- LANGS:START -->" not in t:
            t = t.replace("</header>", "<!-- LANGS:START -->\n<!-- LANGS:END -->\n  </header>", 1)
        if "<!-- META:START -->" not in t:
            t = t.replace("</head>", "<!-- META:START -->\n<!-- META:END -->\n</head>", 1)
        t = put(t, "META", meta_block(lang))
        pre = "/" + LANGS[lang]["dir"] if lang != "ko" else ""
        t = re.sub(r'href="(?:(?:/[a-z-]+)?/?#author|/about)"', f'href="{pre}/about"', t)
        if path == "about":
            t = put(t, "CHANNELS", channels_block(lang))
        t = put(t, "HREFLANG", hreflang(path, langs))
        t = put(t, "LANGS", "    " + switcher(lang, path, langs))
        if lang == "ko" and not path:
            t = put(t, "HERO", hero_art("ko"))
            t = put(t, "CHANNELS", channels_block("ko"))
        f.write_text(t, encoding="utf-8")
    # 번역이 아직 없는 한국어 칼럼에도 아이콘·미리보기·언어 메뉴(한국어만)
    for p in sorted((root / "columns").glob("*.html")):
        if p.stem in done: continue
        t = p.read_text(encoding="utf-8")
        for tag, where in (("META", "</head>"), ("LANGS", "</header>")):
            if f"<!-- {tag}:START -->" not in t:
                t = t.replace(where, f"<!-- {tag}:START -->\n<!-- {tag}:END -->\n{'  ' if where == '</header>' else ''}{where}", 1)
        t = put(t, "META", meta_block("ko"))
        t = re.sub(r'href="/?#author"', 'href="/about"', t)
        p.write_text(t, encoding="utf-8")
    # sitemap
    urls = [url_of(l, p) for p, l in pages]
    for p in sorted((root / "columns").glob("*.html")):
        u = url_of("ko", f"columns/{p.stem}")
        if u not in urls: urls.append(u)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{u}</loc></url>\n" for u in dict.fromkeys(urls)) + "</urlset>\n"
    (root / "sitemap.xml").write_text(sm, encoding="utf-8")
    # llms.txt 에 언어판 추가
    lt = (root / "llms.txt").read_text(encoding="utf-8").split("\n## Other languages")[0].rstrip() + "\n\n## Other languages\n"
    for l in FOREIGN:
        lt += f"- {LANGS[l]['menu']}: {url_of(l, '')}\n"
        for c in made[l]:
            lt += f"  - {c['title']}: {url_of(l, 'columns/' + c['slug'])}\n"
    (root / "llms.txt").write_text(lt, encoding="utf-8")
    # 보고
    print("외국어판:", {s: ls for s, ls in done.items()})
    if problems_all:
        print("검사에 걸려 올리지 않은 것:")
        for k, v in problems_all.items():
            print(" ", k); [print("    ", x) for x in v[:15]]
        return 1
    print("검사 통과: 숫자·용어·빠진 문장 이상 없음")
    return 0

if __name__ == "__main__":
    sys.exit(main())
