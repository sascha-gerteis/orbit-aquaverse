#!/usr/bin/env bash
set -u

ORBIT_PREVIEW_DIR="$(cd -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
cd -- "$ORBIT_PREVIEW_DIR" || exit 1

ORBIT_PREVIEW_PYTHON=""
for ORBIT_PREVIEW_CANDIDATE in python3 python; do
  if command -v "$ORBIT_PREVIEW_CANDIDATE" >/dev/null 2>&1 &&
     "$ORBIT_PREVIEW_CANDIDATE" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    ORBIT_PREVIEW_PYTHON="$ORBIT_PREVIEW_CANDIDATE"
    break
  fi
done

if [[ -z "$ORBIT_PREVIEW_PYTHON" ]]; then
  printf '%s\n' \
    'Python 3.8 or newer was not found.' \
    'Install Python 3 from https://www.python.org/downloads/ or use your existing distribution-provided Python 3.' \
    'Then reopen this launcher, or run this in the extracted package folder:' \
    '' \
    'python3 -m http.server 8000 --bind 127.0.0.1 --directory .' \
    '' \
    'No software has been installed and no files have been uploaded.'
  if [[ -t 0 ]]; then
    read -r -p 'Press Return to close this window. ' ORBIT_PREVIEW_CLOSE || true
  fi
  exit 1
fi

printf '%s\n' \
  'ORBIT Aquaverse 11 - local review' \
  '' \
  'Website:     http://127.0.0.1:8000/' \
  'Management:  http://127.0.0.1:8000/management.html' \
  'Team:        http://127.0.0.1:8000/team.html' \
  '' \
  'Open the website address in your browser after the server starts.' \
  'Keep this window open. Press Ctrl+C here to stop the preview.' \
  'This serves this computer only. It does not publish or use a Netlify update.' \
  ''

"$ORBIT_PREVIEW_PYTHON" -m http.server 8000 --bind 127.0.0.1 --directory .
ORBIT_PREVIEW_RESULT=$?
case "$ORBIT_PREVIEW_RESULT" in
  0|130) ;;
  *)
    printf '%s\n' \
      '' \
      'The preview stopped. If port 8000 was in use, stop the other preview' \
      'or follow the manual command in README.md with port 8001.'
    if [[ -t 0 ]]; then
      read -r -p 'Press Return to close this window. ' ORBIT_PREVIEW_CLOSE || true
    fi
    ;;
esac
exit "$ORBIT_PREVIEW_RESULT"
