# 매일계산

생활·근로 계산기 정적 사이트. GitHub Pages(main 브랜치 /docs)로 배포.

- 생성기: `python3 tools/build_site.py docs`
- 계산기 페이지: `tools/build_site.py` 안에 정의
- 가이드 글: `posts/*.html` (머리말 title/desc/date, `---` 아래 본문)
- 도메인 연결 후: `SITE_URL=https://도메인/ python3 tools/build_site.py docs`, docs/CNAME 추가

Claude(AI) 도움으로 제작.
