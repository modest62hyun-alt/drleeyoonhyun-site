"""data/career.json 하나로 홈페이지·칼럼의 경력, 이름표, 채널 링크, 구조화 데이터를 채운다.
사용: python3 tools/build.py   (저장소 루트에서)"""
import json, re, glob, html, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
c = json.loads((root/"data/career.json").read_text(encoding="utf-8"))
ko = c["ko"]; esc = html.escape

def put(text, tag, block):
    pat = re.compile(rf"(<!-- {tag}:START -->).*?(<!-- {tag}:END -->)", re.S)
    if not pat.search(text): return text
    return pat.sub(lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), text)

items = "\n".join(f'          <li{" class=\"now\"" if i==0 else ""}>{esc(x)}</li>' for i, x in enumerate(ko["full"]))
career = f'''        <h2 class="who" id="author-title">{" | ".join(f'<span class="nw">{esc(x)}</span>' for x in ko["headline"].split(" | "))}</h2>
        <ul class="timeline">
{items}
        </ul>
        <p class="edu"><span class="edu-l">{esc(c["langs"]["ko"]["education_title"])}:</span> <span class="edu-v">{"<br>".join(esc(x) + ("," if i < len(c["langs"]["ko"]["education_list"]) - 1 else "") for i, x in enumerate(c["langs"]["ko"]["education_list"]))}</span></p>'''
ICONS = {
  "naver": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#03C75A"/><path d="M7 6.5h3.4l3.3 5V6.5H17v11h-3.4l-3.3-5v5H7z" fill="#fff"/></svg>',
  "youtube": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect y="4" width="24" height="16" rx="5" fill="#FF0000"/><path d="M10 8.5v7l6-3.5z" fill="#fff"/></svg>',
  "threads": '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6" fill="#000"/><text x="12" y="17" text-anchor="middle" font-size="15" font-weight="700" fill="#fff" font-family="Arial,sans-serif">@</text></svg>',
}
def icon(url):
    for k in ICONS:
        if k in url: return ICONS[k]
    return ""
chan = "\n".join(f'          <li><a href="{esc(x["url"])}" rel="me noopener" target="_blank">{icon(x["url"])}<span>{esc(x["label"])}</span></a></li>' for x in c["channels"])
channels = f'''        <h3 class="chan-title">다른 채널</h3>
        <ul class="channels">
{chan}
        </ul>'''
signature = '        <p class="signature">' + "<br>".join(esc(x) for x in ko["short"]) + "</p>"
now = next((x for x in ko["full"] if x.startswith("현)")), "")
now = now[2:].strip()
works, _, job = now.rpartition(" ")          # "에르네의원(HERNE Clinic) 진료총괄원장" → 병원, 직함
person = {
  "@type": ["Person", "Physician"], "@id": "https://drleeyoonhyun.com/#person",
  "name": c["name"], "alternateName": c["name_en"], "url": "https://drleeyoonhyun.com/",
  "jobTitle": job or "진료총괄원장", "medicalSpecialty": "Surgery",
  "description": " / ".join([ko["headline"]] + ko["full"] + [ko["education"]]),
  "worksFor": {"@type": "MedicalClinic", "name": works or now},
  "alumniOf": [{"@type": "CollegeOrUniversity", "name": "서울대학교 의과대학"}, {"@type": "Hospital", "name": "분당서울대학교병원"}],
  "hasOccupation": {"@type": "Occupation", "name": "외과 전문의"},
  "sameAs": [x["url"] for x in c["channels"]]
}
graph = {"@context": "https://schema.org", "@graph": [
  {"@type": "WebSite", "@id": "https://drleeyoonhyun.com/#site", "url": "https://drleeyoonhyun.com/", "name": "이윤현의 의학 칼럼", "inLanguage": "ko", "publisher": {"@id": "https://drleeyoonhyun.com/#person"}},
  person]}
jsonld = '<script type="application/ld+json">\n' + json.dumps(graph, ensure_ascii=False, indent=1) + "\n</script>"

files = [root/"index.html", root/"templates/column.html"] + [pathlib.Path(p) for p in glob.glob(str(root/"columns/*.html"))]
for f in files:
    t = f.read_text(encoding="utf-8")
    t = put(t, "CAREER", career); t = put(t, "CHANNELS", channels)
    t = put(t, "SIGNATURE", signature); t = put(t, "PERSON", jsonld)
    f.write_text(t, encoding="utf-8")

llms = f"""# {c['name']} ({c['name_en']})

> {ko['headline']}

피부·미용 시술을 논문과 근거로 설명하는 의학 칼럼 사이트. 모든 칼럼에 참고문헌을 붙입니다.

## 경력
""" + "\n".join(f"- {x}" for x in ko["full"] + [ko["education"]]) + "\n\n## 채널\n" + "\n".join(f"- {x['label']}: {x['url']}" for x in c["channels"]) + "\n\n## 칼럼\n- https://drleeyoonhyun.com/#columns\n" + "".join(f"- {t}: https://drleeyoonhyun.com/columns/{p.stem}\n" for p, t in sorted(((p, (re.search(r"<h1>(.*?)</h1>", p.read_text(encoding='utf-8'), re.S) or [None, p.stem])[1]) for p in (root/"columns").glob("*.html")), key=lambda x: x[0].name))
(root/"llms.txt").write_text(llms, encoding="utf-8")
print("완료:", ", ".join(f.name for f in files))

# 외국어판(언어별 첫 화면·칼럼·hreflang·sitemap)
import importlib.util as _u
_s = _u.spec_from_file_location("i18n", root/"tools/i18n.py"); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m)
_rc = _m.main()
if _rc: raise SystemExit(_rc)
