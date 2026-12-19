# drleeyoonhyun.com

이윤현 진료총괄원장 개인 페이지 + 의학 칼럼. Cloudflare Pages로 배포 (빌드 없음, 루트 폴더 그대로).

## 칼럼 올리는 법
1. `templates/column.html`을 복사해 `columns/YYYY-MM-DD-주제.html`로 저장하고 {{ }} 칸을 채운다. `noindex` 줄은 지운다.
2. `index.html`의 COLUMNS:START~END 사이를 `<ol class="toc">` 목록으로 바꾸고 새 글을 맨 위에 넣는다.
3. `sitemap.xml`에 주소 한 줄 추가.

## 경력·채널 바꾸는 법
경력과 채널 주소는 `data/career.json` 한 곳에만 있다(경력 마스터표 그대로). 고친 뒤 `python3 tools/build.py`를 돌리면
홈페이지 저자 칸, 칼럼 이름표, 구조화 데이터(sameAs), llms.txt가 한꺼번에 바뀐다. HTML의 `<!-- 이름:START/END -->` 사이는 직접 고치지 않는다.
