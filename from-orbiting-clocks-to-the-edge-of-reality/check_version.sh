#!/bin/sh
# Verifies the book's version is identical in VERSION, the HTML source, the
# built PDF, and (if present) the git tag. Run before tagging and in CI.
cd "$(dirname "$0")" || exit 1
V=$(cat VERSION)
fail=0
grep -q "<title>.*Version $V</title>" source/text/000-front.html || { echo "HTML title lacks Version $V"; fail=1; }
grep -q "Version $V</div>" source/text/000-front.html || { echo "HTML cover lacks Version $V"; fail=1; }
grep -q "<b>Version $V</b>" source/text/000-front.html || { echo "HTML About page lacks Version $V"; fail=1; }
pdftotext -l 3 From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf - | grep -q "Version $V" || { echo "PDF lacks Version $V"; fail=1; }
if git rev-parse -q --verify "refs/tags/v$V" >/dev/null; then
  [ "$(git rev-parse "v$V^{commit}")" = "$(git rev-parse HEAD)" ] || { echo "tag v$V is not at HEAD"; fail=1; }
else echo "note: tag v$V not created yet"; fi
[ $fail = 0 ] && echo "version $V in sync"
exit $fail
