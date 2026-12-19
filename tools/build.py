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
career = f'''        <h2 class="who" id="author-title">{esc(ko["headline"])}</h2>
        <ul class="timeline">
{items}
        </ul>
        <p class="edu">{esc(ko["education"])}</p>'''
chan = "\n".join(f'          <li><a href="{esc(x["url"])}" rel="me noopener" target="_blank">{esc(x["label"])}</a></li>' for x in c["channels"])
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
""" + "\n".join(f"- {x}" for x in ko["full"] + [ko["education"]]) + "\n\n## 채널\n" + "\n".join(f"- {x['label']}: {x['url']}" for x in c["channels"]) + "\n\n## 칼럼\n- https://drleeyoonhyun.com/#columns\n" + "".join(f"- {t}: https://drleeyoonhyun.com/columns/{p.name}\n" for p, t in sorted(((p, (re.search(r"<h1>(.*?)</h1>", p.read_text(encoding='utf-8'), re.S) or [None, p.stem])[1]) for p in (root/"columns").glob("*.html")), key=lambda x: x[0].name))
(root/"llms.txt").write_text(llms, encoding="utf-8")
print("완료:", ", ".join(f.name for f in files))
