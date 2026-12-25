#!/bin/bash
# The phone page of my.sayace.app: the files come from the commit on GitHub, and count only when they are the very ones
# the release was made of. Anything else stops the build, and what is live stays.
set -euo pipefail
mkdir -p public
for file in $(cut -c67- sums.txt); do
  curl -fsSL --retry 8 --retry-delay 3 --retry-all-errors "https://raw.githubusercontent.com/farisqdq/sayace/@COMMIT@/portal/$file" -o "$file"
done
sha256sum -c sums.txt
sha256sum -c <<'SUMS'   # the two that run on the server come with the deployment itself
@API@
SUMS
node -e "require('fs').copyFileSync(require.resolve('jsqr'),'public/jsqr.js')"
