#!/usr/bin/env bash
# Is anything on main that the last promotion did not put there?
#
# A promotion takes main in with `git merge -s ours`, which drops everything
# main has and dev does not, without a word. So before one, either:
#
#   * main's files are exactly the files of the last merged promote/* pull
#     request, or
#   * dev has taken every file that differs since that promotion: dev's copy
#     equals main's now, or a commit on dev after the promotion put main's
#     version there (dev may have changed it again). A deletion counts the same.
#
# Only promote/* counts -- a pull request that went straight to main
# (Dependabot's security updates do) would match itself and hide the problem.
# For the same reason the proof is only ever dev: never a promotion branch, a
# merge commit of a pull request, or main's own history, which hold main already.
#
# Anything it cannot find out is a failure, never a pass. Needs git, gh, and jq,
# run in a full clone whose `origin` is this repository.
set -euo pipefail

fail() {
  echo "::error::check_release: $*"
  exit 1
}

# Fetched now, not read from origin/main: a stale copy would pass.
git fetch --quiet --no-tags origin refs/heads/main \
  || fail "could not fetch main from origin, so nothing was compared."
main=$(git rev-parse --verify --quiet 'FETCH_HEAD^{commit}') \
  || fail "fetched main but cannot read its commit."

prs=$(gh pr list --state merged --base main --limit 1000 \
  --json number,headRefName,headRefOid,mergedAt,isCrossRepository) \
  || fail "could not list the merged pull requests into main."

# The newest by merge time. A fork can name its branch promote/*, so those
# from another repository do not count.
last=$(jq -r '
  map(select((.headRefName | startswith("promote/")) and (.isCrossRepository | not)))
  | sort_by(.mergedAt) | last
  | if . == null then "" else "\(.number) \(.headRefOid) \(.headRefName)" end
' <<<"$prs") || fail "could not read the pull request list."
[ -n "$last" ] || fail "found no merged promote/* pull request into main to compare with."
read -r number head branch <<<"$last"

# A squash merge leaves the branch's commits off main, and the branch may be
# deleted. GitHub keeps them under refs/pull/<number>/head.
if ! git cat-file -e "${head}^{commit}" 2>/dev/null; then
  git fetch --quiet --no-tags origin "refs/pull/${number}/head" \
    || fail "could not fetch the commits of pull request #${number} (${branch})."
fi
git cat-file -e "${head}^{commit}" 2>/dev/null \
  || fail "commit ${head}, the head of pull request #${number} (${branch}), is missing."

promoted_tree=$(git rev-parse --verify --quiet "${head}^{tree}") \
  || fail "cannot read the files of ${head}."
main_tree=$(git rev-parse --verify --quiet "${main}^{tree}") \
  || fail "cannot read the files of main at ${main}."

if [ "$promoted_tree" = "$main_tree" ]; then
  echo "OK: main at ${main} has exactly the files of #${number} (${branch}, ${head})."
  exit 0
fi

# They differ. Now dev has to show it took every difference.
[ "$(git rev-parse --is-shallow-repository)" = false ] \
  || fail "main differs from #${number}, and this clone is shallow, so dev's history cannot be read."
git fetch --quiet --no-tags origin refs/heads/dev \
  || fail "main differs from #${number}, and dev could not be fetched from origin."
dev=$(git rev-parse --verify --quiet 'FETCH_HEAD^{commit}') \
  || fail "fetched dev but cannot read its commit."

# dev's own line of commits since the promotion. --first-parent: what dev held,
# not what a branch merged into it held on the way. Never main's commits.
since=$(git rev-list --first-parent "$dev" "^$head" "^$main") \
  || fail "cannot list the commits on dev since #${number}."

# The mode and object of a path at a commit; empty when it is not there.
entry() {
  git --literal-pathspecs ls-tree --full-tree "$1" -- "$2" | cut -f1
}

took() {
  local path=$1 want now commit before
  want=$(entry "$main" "$path") || fail "cannot read ${path} on main."
  now=$(entry "$dev" "$path") || fail "cannot read ${path} on dev."
  [ "$now" = "$want" ] && return 0
  for commit in $since; do
    now=$(entry "$commit" "$path") || fail "cannot read ${path} at ${commit}."
    [ "$now" = "$want" ] || continue
    before=$(entry "${commit}^1" "$path") || fail "cannot read ${path} before ${commit}."
    [ "$before" = "$want" ] || return 0
  done
  return 1
}

changes=$(mktemp) || fail "could not make a temporary file."
trap 'rm -f "$changes"' EXIT
git diff-tree -r --no-renames --name-status -z "$head" "$main" >"$changes" \
  || fail "cannot list the files that differ."

taken=""
missing=""
while IFS= read -r -d '' status && IFS= read -r -d '' path; do
  if took "$path"; then
    taken+="${status}"$'\t'"${path}"$'\n'
  else
    missing+="${status}"$'\t'"${path}"$'\n'
  fi
done <"$changes"

if [ -n "$missing" ]; then
  echo "Files dev has not taken, changed on main since #${number} (${branch}) (A = added, D = deleted, M = changed):"
  printf '%s' "$missing"
  fail "main at ${main} holds changes dev at ${dev} has not taken. A promotion would drop them. Stop, and see AGENTS.md, 'Promoting dev to main'."
fi
[ -n "$taken" ] || fail "main and #${number} differ, but no file could be named."

echo "OK: main at ${main} differs from #${number} (${branch}), and dev at ${dev} has taken every difference:"
printf '%s' "$taken"
