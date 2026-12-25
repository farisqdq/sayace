#!/bin/bash
# Builds public/ScreenAnswer.exe: a single Windows exe that carries a portable
# Python, the app's libraries and the app, and unpacks them on first run.
set -euo pipefail
cd "$(dirname "$0")"
SITE="https://screen-answer-updates.vercel.app"
PY_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20250106/cpython-3.12.8+20250106-x86_64-pc-windows-msvc-install_only_stripped.tar.gz"
GO_URL="https://go.dev/dl/go1.24.7.linux-amd64.tar.gz"

# With update.patch present, the app code and page are the live ones plus that patch.
if [ -f update.patch ]; then
  curl -fsSL "$SITE/screen_answer.txt" -o screen_answer.txt
  curl -fsSL "$SITE/" -o index.html
  git apply -p1 --unidiff-zero update.patch
fi
sha256sum -c sums.txt

rm -rf work public && mkdir -p work/rt/app work/wheels public/src/packer public/src/stub

if ! command -v go >/dev/null; then
  curl -fsSL "$GO_URL" | tar -xz -C work
  export PATH="$PWD/work/go/bin:$PATH" GOCACHE="$PWD/work/gocache" GOPATH="$PWD/work/gopath"
fi
export GOFLAGS=-mod=mod GOTOOLCHAIN=local
GO_SUM="3fa0e2d7890112b0c3ffd955d284707f300a1958ee7b518b7c3bb1c4115ff6de"  # of the gofmt output, so spacing differences do not matter
[ "$(for f in packer/main.go stub/main.go stub/brand.go; do gofmt "$f"; done | sha256sum | cut -c1-64)" = "$GO_SUM" ] \
  || { echo "Go sources do not match their checksum"; exit 1; }

cp screen_answer.txt work/rt/app/screen_answer.pyw
cp launcher.pyw work/rt/app/launcher.pyw

curl -fsSL "$PY_URL" | tar -xz -C work/rt
( cd work/rt/python && rm -rf include libs Scripts share Lib/test Lib/idlelib Lib/ensurepip \
    Lib/turtledemo Lib/lib2to3 Lib/pydoc_data Lib/site-packages/pip* tcl/tk8.6/demos )
while IFS=- read -r name version tag rest; do
  echo "https://files.pythonhosted.org/packages/$tag/${name:0:1}/$name/$name-$version-$tag-$rest"
done < wheels.txt | ( cd work/wheels && xargs -n 1 -P 6 curl -fsSLO )

go run packer/main.go work/rt work/wheels stub/runtime.zip stub/version.txt
( cd stub && GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui -s -w" -o ../public/ScreenAnswer.exe . )

# Publish the page, the app code, and the build sources (so a later build can fetch them).
cp screen_answer.txt index.html public/
cp build.sh launcher.pyw wheels.txt public/src/
cp packer/main.go public/src/packer/main.go.txt
cp stub/main.go public/src/stub/main.go.txt
cp stub/brand.go public/src/stub/brand.go.txt
cp stub/go.mod public/src/stub/go.mod.txt
ls -la public
