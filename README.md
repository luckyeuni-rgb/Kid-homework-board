# 숙제 도장판 (아이패드 PWA)

한홀초 2학년 8반 딸램이 아이패드 사파리에서 **홈 화면에 추가**해 진짜 앱처럼 쓰는
`오늘의 숙제 & 알림장` 보드입니다. 백엔드 없이 정적 파일만으로 동작하고,
모든 체크·기록은 그 기기의 `localStorage`에 저장됩니다.

## 파일

| 파일 | 설명 |
| --- | --- |
| `index.html` | 앱 전체 (HTML + CSS + JS, 외부 라이브러리 없음) |
| `manifest.json` | PWA 매니페스트 (`start_url`·`scope` 모두 `./` 상대경로) |
| `sw.js` | 서비스 워커, 오프라인 캐시 |
| `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png` | 앱 아이콘 |
| `fonts/jua-*.woff2` | 제목용 주아체 (오프라인에서도 같은 모양) |
| `tools/make_icons.py` | 아이콘 다시 만들기 (`python3 tools/make_icons.py`) |
| `deploy.sh` | GitHub Pages 재배포 + 확인 |

## 로컬 확인

```bash
cd kid-board-pwa
python3 -m http.server 8765
# http://localhost:8765/  (사파리는 localhost에서도 서비스 워커 허용)
```

## 배포 (GitHub Pages)

저장소: `luckyeuni-rgb/kid-homework-board` (public, `main` 브랜치 루트)
주소: <https://luckyeuni-rgb.github.io/kid-homework-board/>

```bash
cd kid-board-pwa
./deploy.sh
```

`deploy.sh`는 커밋 → push → Pages 설정(없으면 생성) → 배포 URL이 HTTP 200이 될 때까지 확인합니다.

## 아이패드 설치

1. 사파리에서 위 주소를 연다.
2. 공유 버튼 → **홈 화면에 추가**.
3. 홈 화면의 `숙제 도장판` 아이콘으로 연다 (주소창 없는 전체 화면).

## 내용 고치기

- **학교 알림장**: `index.html`의 `SCHOOL` 객체를 고치고 `version` 숫자를 올린 뒤 재배포.
  (버전이 바뀌면 저장된 옛 알림장 대신 새 내용으로 바뀝니다. 아이가 고친 내용은 없으므로 안전.)
- **기본 숙제 / 기본 학원**: `DEFAULT_TASKS`, `DEFAULT_ACADS`.
  이미 앱을 한 번 연 기기에는 저장된 목록이 있으므로 기본값은 다시 심어지지 않습니다.
- **디자인/문구**: `index.html`.
- **배포 후 캐시**: `sw.js`의 `CACHE_VERSION`을 올리면 아이패드가 새 파일을 받습니다.
  (아이패드에서 바로 안 바뀌면 앱을 완전히 닫았다 다시 열면 됩니다.)

## 저장 키 (`localStorage`)

| 키 | 내용 |
| --- | --- |
| `kidboard.tasks.v1` | 숙제 목록 (기본 6종 + 추가/삭제 반영) |
| `kidboard.acads.v1` | 학원 목록 (기본 4종 + 추가/삭제 반영) |
| `kidboard.school.v1` | 학교 알림장 + `version` |
| `kidboard.done.<날짜>.<숙제id>` | 날짜별 숙제 도장 |
| `kidboard.acdone.<날짜>.<학원id>` | 날짜별 학원 다녀옴 |
| `kidboard.aclog.<날짜>.<학원id>` | 날짜별 학원 한 일 (`{d,id,n,t}` JSON) |
| `kidboard.celebrated.<날짜>` | 그날 축하 카드 띄운 표시 |
| `kidboard.installTipDismissed` | 홈 화면 추가 안내 닫음 |

## 알아 둘 점

- 체크는 **그 아이패드에만** 저장됩니다. 엄마 폰과 자동 동기화되지 않습니다.
- 사파리 설정에서 방문 기록/데이터를 지우면 체크도 함께 지워집니다.
- 외부 음원 링크는 새 탭(사파리)에서 열립니다.
