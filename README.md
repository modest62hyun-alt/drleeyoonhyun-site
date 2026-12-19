# drleeyoonhyun.com

이윤현 진료총괄원장 개인 페이지 + 의학 칼럼. Cloudflare Pages로 배포 (빌드 없음, 루트 폴더 그대로).

## 칼럼 올리는 법
1. `templates/column.html`을 복사해 `columns/YYYY-MM-DD-주제.html`로 저장하고 {{ }} 칸을 채운다. `noindex` 줄은 지운다.
2. `index.html`의 COLUMNS:START~END 사이를 `<ol class="toc">` 목록으로 바꾸고 새 글을 맨 위에 넣는다.
3. `sitemap.xml`에 주소 한 줄 추가.

## 경력 바꾸는 법 (원본은 경력 마스터표 하나)
경력의 원본은 구글 드라이브 ★기준 자료 > 마켓팅의 `이윤현_경력_마스터표_YYYYMMDD.md`이고, 고치는 곳은 마켓팅 스튜디오의 '원장 프로필'이다.
`data/career.json`은 마스터표에서 만들어지는 파일이라 직접 고치지 않는다.

1. 마스터표를 받아 `python3 tools/sync_master.py 마스터표.md --name 파일이름.md`
2. 스크립트가 career.json을 고치고 `tools/build.py`를 돌려 홈페이지 저자 칸, 칼럼 이름표, 구조화 데이터, llms.txt를 한꺼번에 바꾼다.
3. 바뀐 것이 있으면 커밋·푸시 → Cloudflare Pages가 배포.

매일 예약 작업이 이 과정을 자동으로 돌린다. HTML의 `<!-- 이름:START/END -->` 사이는 직접 고치지 않는다.

## 채널 바꾸는 법
채널 주소는 마스터표에 없으므로 `data/career.json`의 `channels`만 직접 고치고 `python3 tools/build.py`를 돌린다.
