#!/bin/bash
# usage: publish.sh (maintainer only): refresh work/public, the copy of this project without any game files, from the last commit. Uncommitted edits are left out.
# It doesn't commit or push there. Look at the result first: git -C work/public status
set -e; cd "$(dirname "$0")/../.."; P=work/public
git diff --cached --quiet || { echo "Commit the staged changes first." >&2; exit 1; }
python3 tools/setup/make_recipe.py > work/logs/recipe.log
[ -z "$(git status --porcelain tools/setup/recipe.xz)" ] || { echo "recipe.xz was out of date and is now rebuilt. Commit it and run this again." >&2; exit 1; }
mkdir -p $P
# Remove only what git tracks there, so a game set up and built in it stays.
[ -d $P/.git ] && (cd $P && git ls-files -z | xargs -0 rm -f)
OWN=$(python3 -c 'import sys; sys.path.insert(0,"tools/setup"); import make_recipe as m; print("\n".join("port/"+f for f in m.tracked() if m.own(f)))')
{ git ls-files | grep -vE '^(port|reference)/'; echo "$OWN"; } | git checkout-index -f --prefix="$PWD/$P/" --stdin
printf '\n# Game files, made by tools/setup/setup.py from your own copy. Never commit them.\n# The files of this project in port/ are tracked anyway; add a new one with git add -f.\n/port/\n' >> $P/.gitignore
[ -d $P/.git ] || git init -q -b main $P
cd $P; git add -A; git add -f port; echo "$(git ls-files | wc -l) files, $(git ls-files port | wc -l) of them in port/"
