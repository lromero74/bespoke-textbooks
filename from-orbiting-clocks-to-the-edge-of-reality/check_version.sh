#!/bin/sh
# Usage: check_version.sh [--release]
# Release check: the version in VERSION must be what the built PDF says, and the git tag
# v<VERSION> (once created) must point at HEAD. The front matter takes the number from
# VERSION at build time ({{VERSION}}), so it cannot drift from the file.
cd "$(dirname "$0")" || exit 1
V=$(cat VERSION)
fail=0
echo "$V" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || { echo "VERSION '$V' is not MAJOR.MINOR.PATCH"; fail=1; }
[ "$(grep -o '{{VERSION}}' source/text/000-front.html | wc -l | tr -d ' ')" -ge 3 ] || { echo "front matter no longer uses {{VERSION}} in title, cover and About page"; fail=1; }
pdftotext -l 3 From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf - | grep -q "Version $V" || { echo "PDF lacks 'Version $V' (rebuild: make pdf)"; fail=1; }
if git rev-parse -q --verify "refs/tags/v$V" >/dev/null; then
  if [ "$(git rev-parse "v$V^{commit}")" != "$(git rev-parse HEAD)" ]; then
    n=$(git rev-list --count "v$V..HEAD")
    if [ "$1" = "--release" ]; then echo "tag v$V is not at HEAD"; fail=1
    else echo "note: HEAD is $n commit(s) after v$V (unreleased changes): bump VERSION before the next release"; fi
  fi
else echo "note: tag v$V not created yet"; fi
[ $fail = 0 ] && echo "version $V in sync"
exit $fail
