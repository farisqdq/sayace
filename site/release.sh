#!/bin/bash
# What a deployment runs to publish one commit of the repository: the app's code and the web page. The exe, the
# installer and their sources stay the ones that are live. If the files do not match sums.txt, nothing changes.
set -euo pipefail
cd "$(dirname "$0")"
SITE="https://screen-answer-updates.vercel.app"
RAW="https://raw.githubusercontent.com/farisqdq/sayace/@COMMIT@"
mkdir -p public/src/packer public/src/stub public/src/setup
curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$SITE/screen_answer.txt" -o public/screen_answer.txt
curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$SITE/" -o public/index.html
if curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$RAW/screen_answer.pyw" -o screen_answer.txt && curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$RAW/site/index.html" -o index.html \
    && sha256sum -c sums.txt; then
  cp screen_answer.txt index.html public/
  echo "UPDATE PUBLISHED"
else
  echo "UPDATE NOT PUBLISHED: the live files stay as they are"
fi
for f in ScreenAnswer.exe AceSetup.exe; do
  curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$SITE/$f" -o "public/$f"
  [ "$(stat -c %s "public/$f")" -gt 30000000 ]
done
for f in build.sh launcher.pyw wheels.txt packer/main.go.txt stub/main.go.txt stub/brand.go.txt stub/go.mod.txt setup/main.go.txt setup/go.mod.txt; do
  curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "$SITE/src/$f" -o "public/src/$f"
done
sha256sum public/ScreenAnswer.exe | cut -c1-64 > public/exe.sha256
ls -la public public/src
