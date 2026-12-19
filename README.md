# drleeyoonhyun.com

이윤현 진료총괄원장 개인 페이지 + 의학 칼럼. Cloudflare Pages로 배포 (빌드 없음, 루트 폴더 그대로).

## 칼럼 올리는 법
1. `templates/column.html`을 복사해 `columns/YYYY-MM-DD-주제.html`로 저장하고 {{ }} 칸을 채운다. `noindex` 줄은 지운다.
2. `index.html`의 COLUMNS:START~END 사이를 `<ol class="toc">` 목록으로 바꾸고 새 글을 맨 위에 넣는다.
3. `sitemap.xml`에 주소 한 줄 추가.

경력 표기는 '이윤현 경력 마스터표' 그대로.
