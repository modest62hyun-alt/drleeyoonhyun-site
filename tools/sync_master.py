"""경력 마스터표(.md) → data/career.json → build.py 순서로 홈페이지 경력을 맞춘다.

사용 (저장소 루트에서):
    python3 tools/sync_master.py 마스터표.md [--name 이윤현_경력_마스터표_20261219.md]

- 마스터표는 구글 드라이브 ★기준 자료 > 마켓팅 폴더의 '이윤현_경력_마스터표_YYYYMMDD.md'
  (이름에 '이전'이 붙은 파일은 옛 판이라 쓰지 않는다). 원장 프로필(마켓팅 스튜디오)에서 고친다.
- 드라이브 커넥터가 돌려주는 글(\\# 같은 역슬래시, 줄 끝 공백 두 칸)도 그대로 넣어도 된다.
- career.json의 channels는 마스터표에 없으므로 손대지 않는다.
- 바뀐 것이 없으면 "변경 없음"을 출력하고 끝난다(종료 코드 0).
"""
import json, re, sys, pathlib, subprocess

root = pathlib.Path(__file__).resolve().parent.parent
LANGS = {"한국어": "ko", "English": "en", "日本語": "ja", "繁體中文": "zh_tw", "简体中文": "zh_cn", "ภาษาไทย": "th"}


def clean(text):
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\\([#\-`*_|\[\]()>!+.])", r"\1", text)   # 드라이브 이스케이프 풀기
    return "\n".join(l.rstrip() for l in text.split("\n"))


def sections(text, level):
    """'## ' 또는 '### ' 제목으로 나눈 (제목, 본문) 목록."""
    mark = "#" * level + " "
    out, cur, buf = [], None, []
    for line in text.split("\n"):
        if line.startswith(mark):
            if cur is not None:
                out.append((cur, "\n".join(buf)))
            cur, buf = line[len(mark):].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out.append((cur, "\n".join(buf)))
    return out


def lang_of(title):
    for k, v in LANGS.items():
        if title.startswith(k):
            return v
    return None


def parse(md):
    md = clean(md)
    top = sections(md, 2)
    short_sec = next(b for t, b in top if t.startswith("1."))
    full_sec = next(b for t, b in top if t.startswith("2."))
    out = {}
    for t, b in sections(short_sec, 3):
        lg = lang_of(t)
        m = re.search(r"```\n(.*?)\n```", b, re.S)
        if lg and m:
            out.setdefault(lg, {})["short"] = [l.strip() for l in m.group(1).split("\n") if l.strip()]
    for t, b in sections(full_sec, 3):
        lg = lang_of(t)
        if not lg:
            continue
        lines = [l.strip() for l in b.split("\n") if l.strip() and l.strip() != "---"]
        headline = lines[0]
        groups, name = [], None
        for l in lines[1:]:
            if l.startswith("- "):
                groups[-1][1].append(l[2:].strip())
            else:
                groups.append((l, []))
        d = out.setdefault(lg, {})
        d["headline"] = headline
        d["full"] = groups[0][1]
        d["education_title"] = groups[1][0] if len(groups) > 1 else ""
        d["education_list"] = groups[1][1] if len(groups) > 1 else []
    ko = out["ko"]
    ko["education"] = f'{ko["education_title"]}: ' + ", ".join(ko["education_list"])
    for need in ("headline", "full", "short"):
        if not ko.get(need):
            raise SystemExit(f"마스터표 한국어 '{need}'를 찾지 못함. 형식을 확인하세요.")
    m = re.search(r"최종 수정:\s*(\S+)", md)
    return out, (m.group(1) if m else "")


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    src = pathlib.Path(args[0])
    name = args[args.index("--name") + 1] if "--name" in args else src.name
    langs, updated = parse(src.read_text(encoding="utf-8"))
    path = root / "data/career.json"
    c = json.loads(path.read_text(encoding="utf-8"))
    ko = langs["ko"]
    new = dict(c)
    new["_설명"] = (f"경력 마스터표({name}, 최종 수정 {updated})에서 tools/sync_master.py로 만든 파일. "
                   "직접 고치지 말고 마켓팅 스튜디오 '원장 프로필'에서 마스터표를 고친다.")
    new["source"] = {"file": name, "updated": updated}
    new["ko"] = {"headline": ko["headline"], "full": ko["full"], "education": ko["education"], "short": ko["short"]}
    new["langs"] = {k: {x: v[x] for x in ("headline", "full", "education_title", "education_list", "short") if x in v}
                    for k, v in langs.items()}
    if {k: v for k, v in new.items() if k != "_설명"} == {k: v for k, v in c.items() if k != "_설명"}:
        print("변경 없음")
        return
    path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(root / "tools/build.py")], check=True)
    print("반영:", name)


if __name__ == "__main__":
    main()
