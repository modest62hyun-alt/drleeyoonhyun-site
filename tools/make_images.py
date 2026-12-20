"""탭 아이콘과 링크 미리보기 그림(og/*.png)을 만든다. 경력·디자인이 바뀌었을 때만 다시 돌린다.
사용: python3 tools/make_images.py  (playwright 필요)"""
import pathlib, importlib.util, html
root = pathlib.Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("i18n", root / "tools/i18n.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
from playwright.sync_api import sync_playwright

FAV = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#2F6F62"/>
<path d="M16 46 C24 44 40 48 48 46" stroke="#E9D3C6" stroke-width="3" fill="none" stroke-linecap="round"/>
<text x="32" y="38" text-anchor="middle" font-family="Georgia,serif" font-size="30" font-weight="700" fill="#fff">L</text></svg>'''
(root / "favicon.svg").write_text(FAV, encoding="utf-8")

FONT = {"ko": "Noto Serif CJK KR", "en": "Noto Serif CJK KR", "ja": "Noto Serif CJK JP", "zh_tw": "Noto Serif CJK TC", "zh_cn": "Noto Serif CJK SC", "th": "Loma"}
SANS = {"ko": "Noto Sans CJK KR", "en": "Noto Sans CJK KR", "ja": "Noto Sans CJK JP", "zh_tw": "Noto Sans CJK TC", "zh_cn": "Noto Sans CJK SC", "th": "Loma"}

def og_html(lang):
    if lang == "ko":
        h1 = "이윤현의<br>의학 칼럼"; sub = "피부와 미용 시술을 광고가 아닌 논문으로 설명합니다."
    else:
        h1 = m.UI[lang]["h1"]; sub = m.UI[lang]["pledge"]
    who = " | ".join(m.split_head(m.M[lang]["headline"]))
    big = 64 if lang in ("th", "en") else 84
    return f'''<html><body style="margin:0;width:1200px;height:630px;background:#F7F9F9;color:#132326;font-family:'{SANS[lang]}';display:grid;grid-template-columns:640px 1fr;align-items:center;box-sizing:border-box;padding:0 60px;overflow:hidden">
<div><div style="font-family:Georgia,serif;letter-spacing:.2em;font-size:20px;font-weight:700;margin-bottom:36px">LEE YOONHYUN</div>
<div style="font-family:'{FONT[lang]}';font-weight:700;font-size:{big}px;line-height:1.15;letter-spacing:-.01em">{h1}</div>
<div style="font-size:24px;color:#4E6369;margin-top:28px;line-height:1.5">{html.escape(sub)}</div>
<div style="font-size:20px;color:#2F6F62;font-weight:700;margin-top:28px;border-top:3px solid #2F6F62;padding-top:14px">{html.escape(who)}</div></div>
<div style="color:#4E6369;font-family:'{SANS[lang]}'">{m.hero_art(lang)}</div></body></html>'''

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    for lang in ["ko"] + m.FOREIGN:
        pg.set_content(og_html(lang)); pg.wait_for_timeout(200)
        pg.screenshot(path=str(root / "og" / f"{m.LANGS[lang]['dir'] or 'ko'}.png"))
    for size, name in [(180, "apple-touch-icon.png"), (32, "favicon-32.png")]:
        q = b.new_page(viewport={"width": size, "height": size})
        q.set_content(f'<html><body style="margin:0">{FAV.replace("<svg ", f"<svg width={size} height={size} ")}</body></html>')
        q.screenshot(path=str(root / name), omit_background=True)
    b.close()
print("완료: favicon, og/*.png")
