# 로컬 검증

`check.py`는 Playwright(Chromium)로 이 페이지를 실제로 열어 5개 탭 전환, 루틴 체크 저장/새로고침 유지,
화장대 추가·수정·삭제, 검색, 다크 모드, 외부 리소스 0건을 확인합니다.

    python3 work/beauty-atelier/test/check.py

이 환경의 Chromium은 `libnspr4` 등이 없어 그대로는 실행되지 않습니다.
`/workspace/.aptwork/jslibs`에 필요한 .deb를 풀어 둔 라이브러리가 있으니:

    export LD_LIBRARY_PATH=/workspace/.aptwork/jslibs/usr/lib/x86_64-linux-gnu:/workspace/.aptwork/jslibs/lib/x86_64-linux-gnu

없으면 `apt-get download`로 libnspr4, libnss3, libatk1.0-0t64, libatk-bridge2.0-0t64, libdbus-1-3,
libxcomposite1, libxdamage1, libxfixes3, libxrandr2, libxrender1, libxi6, libxtst6, libxkbcommon0,
libasound2t64, libatspi2.0-0t64, libpangocairo-1.0-0, libpango-1.0-0, libcairo2, libcups2t64, libgbm1를
받아 `dpkg-deb -x`로 풀면 됩니다.
