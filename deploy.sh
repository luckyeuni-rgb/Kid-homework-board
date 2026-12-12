#!/usr/bin/env bash
# 숙제 도장판을 GitHub Pages에 배포하고 실제 주소가 200인지 확인한다.
#   ./deploy.sh            (커밋 메시지는 자동)
#   ./deploy.sh "메시지"
set -euo pipefail

OWNER="luckyeuni-rgb"
REPO="kid-homework-board"
BRANCH="main"
MSG="${1:-숙제 도장판 업데이트 $(date '+%Y-%m-%d %H:%M')}"

cd "$(dirname "$0")"

gh auth setup-git >/dev/null 2>&1 || true

if [ ! -d .git ]; then
  git init -q -b "$BRANCH"
fi
git add -A
if ! git diff --cached --quiet; then
  git -c user.name="$OWNER" -c user.email="${OWNER}@users.noreply.github.com" commit -q -m "$MSG"
fi

if ! gh repo view "${OWNER}/${REPO}" >/dev/null 2>&1; then
  gh repo create "${OWNER}/${REPO}" --public \
    --description "딸램 숙제 도장판 · 오늘의 숙제 & 알림장 (아이패드 홈 화면 앱)"
fi

# 실제 저장소 이름(대소문자)으로 Pages 주소를 만든다.
REAL_NAME=$(gh api "repos/${OWNER}/${REPO}" --jq '.name' 2>/dev/null || echo "$REPO")
URL="https://${OWNER}.github.io/${REAL_NAME}/"

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/${OWNER}/${REPO}.git"
fi
git push -u origin "$BRANCH"

# GitHub Pages 켜기 (이미 켜져 있으면 409 — 무시)
if ! gh api "repos/${OWNER}/${REPO}/pages" >/dev/null 2>&1; then
  gh api -X POST "repos/${OWNER}/${REPO}/pages" \
    --input - <<'JSON' >/dev/null || true
{"source": {"branch": "main", "path": "/"}}
JSON
fi

echo "배포 확인 중: $URL"
for i in $(seq 1 40); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL" || true)
  if [ "$code" = "200" ]; then
    echo "✅ HTTP 200 — $URL"
    exit 0
  fi
  sleep 10
done

echo "⚠️ 아직 200이 아닙니다. GitHub Actions/Pages 상태를 확인하세요:"
gh api "repos/${OWNER}/${REPO}/pages" --jq '.status, .html_url' || true
exit 1
